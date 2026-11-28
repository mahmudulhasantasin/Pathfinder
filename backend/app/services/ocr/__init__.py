from app.core.config import get_settings
from app.services.ocr.base import BaseOCRProvider
from app.services.ocr.gemini_vision import GeminiVisionOCRProvider
from app.services.ocr.local_hybrid import LocalHybridOCRProvider
from app.services.ocr.mock_ocr import MockOCRProvider


def get_ocr_provider(provider_override: str | None = None) -> BaseOCRProvider:
    settings = get_settings()
    choice = (provider_override or settings.OCR_PROVIDER or "local_hybrid").strip().lower()

    if choice == "mock_ocr":
        return MockOCRProvider()
    if choice == "gemini_vision":
        if settings.GEMINI_API_KEY:
            return GeminiVisionOCRProvider()
        return LocalHybridOCRProvider()
    return LocalHybridOCRProvider()
