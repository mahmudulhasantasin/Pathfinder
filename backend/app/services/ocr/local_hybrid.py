from io import BytesIO
import os
from pathlib import Path
import subprocess
import tempfile
from typing import List

from PIL import Image, ImageStat
from pypdf import PdfReader

from app.services.ocr.base import BaseOCRProvider, OCRPageResult, OCRResult


def _try_windows_winrt_ocr(image_path: Path) -> str:
    """Attempt local Windows.Media.Ocr via PowerShell when running on Windows."""
    if os.name != "nt":
        return ""

    ps_script = r"""
param([string]$ImgPath)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}
[Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Media.Ocr, ContentType=WindowsRuntime] | Out-Null

$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($ImgPath)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) { exit 0 }
$result = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
Write-Output $result.Text
"""
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script, "-ImgPath", str(image_path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except Exception:
        return ""
    return ""


class LocalHybridOCRProvider(BaseOCRProvider):
    """
    Local-first OCR provider:
    - Digital PDFs: pypdf page text extraction.
    - Images (JPG/PNG): Pillow image quality validation + local Windows WinRT OCR if available.
    If an image or scanned PDF contains little or no readable text, marks is_readable=False or
    low confidence so the student can review/edit manually or retry with clearer scan / Gemini Vision.
    """

    name = "local_hybrid"

    def extract_text(self, file_bytes: bytes, mime_type: str, filename: str) -> OCRResult:
        if mime_type == "application/pdf":
            return self._extract_pdf(file_bytes)
        if mime_type in {"image/jpeg", "image/png"}:
            return self._extract_image(file_bytes, mime_type)
        raise ValueError(f"Unsupported mime type for OCR: {mime_type}")

    def _extract_pdf(self, file_bytes: bytes) -> OCRResult:
        reader = PdfReader(BytesIO(file_bytes))
        pages: List[OCRPageResult] = []
        all_text_parts: List[str] = []

        for idx, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            conf = 0.92 if len(text) >= 40 else (0.55 if len(text) > 0 else 0.1)
            pages.append(OCRPageResult(page_number=idx, text=text, confidence=conf))
            if text:
                all_text_parts.append(text)

        full_text = "\n\n".join(all_text_parts).strip()
        if not full_text:
            return OCRResult(
                provider=self.name,
                full_text="",
                pages=pages,
                average_confidence=0.1,
                is_readable=False,
                quality_warning=(
                    "This PDF appears to be a scanned image without embedded selectable text. "
                    "Enable Gemini Vision OCR (GEMINI_API_KEY) or upload a clearer image / enter details manually."
                ),
                metadata={"page_count": len(reader.pages), "pdf_text_embedded": False},
            )

        avg_conf = round(sum(p.confidence for p in pages) / max(len(pages), 1), 2)
        return OCRResult(
            provider=self.name,
            full_text=full_text,
            pages=pages,
            average_confidence=avg_conf,
            is_readable=True,
            quality_warning=(
                "Partial text extracted from PDF; please verify all fields." if avg_conf < 0.75 else None
            ),
            metadata={"page_count": len(reader.pages), "pdf_text_embedded": True},
        )

    def _extract_image(self, file_bytes: bytes, mime_type: str) -> OCRResult:
        img = Image.open(BytesIO(file_bytes))
        img.verify()
        img = Image.open(BytesIO(file_bytes)).convert("L")
        width, height = img.size
        stat = ImageStat.Stat(img)
        stddev = stat.stddev[0] if stat.stddev else 0.0

        if width < 250 or height < 250 or stddev < 8.0:
            return OCRResult(
                provider=self.name,
                full_text="",
                pages=[OCRPageResult(page_number=1, text="", confidence=0.1)],
                average_confidence=0.1,
                is_readable=False,
                quality_warning=(
                    "The uploaded image resolution or contrast is too low for reliable reading. "
                    "Please upload a clearer photo or enter your academic record manually."
                ),
                metadata={"width": width, "height": height, "contrast_std": round(stddev, 2)},
            )

        suffix = ".png" if mime_type == "image/png" else ".jpg"
        tmp_path: Path | None = None
        extracted_text = ""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(file_bytes)
                tmp_path = Path(tmp.name)
            extracted_text = _try_windows_winrt_ocr(tmp_path)
        finally:
            if tmp_path and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

        if extracted_text and len(extracted_text.strip()) >= 15:
            return OCRResult(
                provider=self.name,
                full_text=extracted_text.strip(),
                pages=[OCRPageResult(page_number=1, text=extracted_text.strip(), confidence=0.76)],
                average_confidence=0.76,
                is_readable=True,
                quality_warning="Extracted via local image OCR. Please carefully review and confirm every field.",
                metadata={"width": width, "height": height, "engine": "windows_winrt_ocr"},
            )

        return OCRResult(
            provider=self.name,
            full_text="",
            pages=[OCRPageResult(page_number=1, text="", confidence=0.15)],
            average_confidence=0.15,
            is_readable=False,
            quality_warning=(
                "Local image OCR could not read clear text from this image. "
                "You can enter the document details in the review form on the right, or configure GEMINI_API_KEY with OCR_PROVIDER=gemini_vision."
            ),
            metadata={"width": width, "height": height, "engine": "none_matched"},
        )
