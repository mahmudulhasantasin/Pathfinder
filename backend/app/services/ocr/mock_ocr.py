from app.services.ocr.base import BaseOCRProvider, OCRPageResult, OCRResult


class MockOCRProvider(BaseOCRProvider):
    """Deterministic OCR provider for automated testing."""

    name = "mock_ocr"

    def extract_text(self, file_bytes: bytes, mime_type: str, filename: str) -> OCRResult:
        lower = filename.lower()
        if "blurry" in lower or "unreadable" in lower:
            return OCRResult(
                provider=self.name,
                full_text="",
                pages=[OCRPageResult(page_number=1, text="", confidence=0.12)],
                average_confidence=0.12,
                is_readable=False,
                quality_warning="The uploaded document is too blurry to read. Please upload a clearer copy.",
                metadata={"mock": True},
            )

        if "hsc" in lower:
            sample = (
                "BOARD OF INTERMEDIATE AND SECONDARY EDUCATION, DHAKA\n"
                "HIGHER SECONDARY CERTIFICATE (HSC) EXAMINATION - 2024\n"
                "Name of Student: Tasin Rahman\n"
                "Institution: Notre Dame College, Dhaka\n"
                "Group: Science\n"
                "GPA: 5.00 (Out of 5.00)\n"
                "Subjects:\n"
                "Physics: A+ (92)\n"
                "Chemistry: A+ (89)\n"
                "Higher Mathematics: A+ (95)\n"
                "ICT: A+ (90)\n"
                "English: A (76)\n"
            )
            return OCRResult(
                provider=self.name,
                full_text=sample,
                pages=[OCRPageResult(page_number=1, text=sample, confidence=0.93)],
                average_confidence=0.93,
                is_readable=True,
                metadata={"mock": True},
            )

        sample = (
            "UNIVERSITY OF DHAKA\n"
            "OFFICIAL ACADEMIC TRANSCRIPT\n"
            "Student Name: Tasin Rahman\n"
            "Degree: Bachelor of Science (B.Sc.) in Computer Science and Engineering\n"
            "Major: Computer Science\n"
            "Passing Year: 2025\n"
            "CGPA: 3.68 out of 4.00\n"
            "Data Structures: A\n"
            "Algorithms: A+\n"
            "Database Systems: A-\n"
        )
        return OCRResult(
            provider=self.name,
            full_text=sample,
            pages=[OCRPageResult(page_number=1, text=sample, confidence=0.91)],
            average_confidence=0.91,
            is_readable=True,
            metadata={"mock": True},
        )
