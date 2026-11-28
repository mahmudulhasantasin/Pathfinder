from app.core.config import get_settings
from app.services.ai.base import BaseAIService
from app.services.ai.gemini_service import GeminiAIService
from app.services.ai.mock_ai import MockAIService


def get_ai_service() -> BaseAIService:
    settings = get_settings()
    if settings.AI_PROVIDER.strip().lower() == "mock":
        return MockAIService()
    return GeminiAIService()
