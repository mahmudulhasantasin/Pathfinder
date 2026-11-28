from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class OCRPageResult:
    page_number: int
    text: str
    confidence: float


@dataclass
class OCRResult:
    provider: str
    full_text: str
    pages: List[OCRPageResult] = field(default_factory=list)
    average_confidence: float = 0.0
    is_readable: bool = True
    quality_warning: str | None = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseOCRProvider(ABC):
    """Provider-independent OCR interface."""

    name: str = "base"

    @abstractmethod
    def extract_text(self, file_bytes: bytes, mime_type: str, filename: str) -> OCRResult:
        """Extract raw text and confidence signals from document bytes."""
