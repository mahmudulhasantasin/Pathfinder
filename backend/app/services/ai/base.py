from abc import ABC, abstractmethod
from typing import Any, Dict, List


class AIConfigurationError(RuntimeError):
    """Raised when Gemini API key or AI provider is not configured."""


class AIProviderError(RuntimeError):
    """Raised when AI provider fails or returns invalid structured output."""


class BaseAIService(ABC):
    """Provider-independent AI service interface."""

    provider_name: str = "base"

    @abstractmethod
    def generate_career_recommendations(
        self,
        context: Dict[str, Any],
        refinement_notes: str | None = None,
        focus_pathway_types: List[str] | None = None,
    ) -> List[Dict[str, Any]]:
        """Return validated list of career recommendation dicts."""

    @abstractmethod
    def generate_skill_gap_analysis(
        self,
        context: Dict[str, Any],
        career_title: str,
        career_catalog_entry: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        """Return validated skill-gap analysis dict."""

    @abstractmethod
    def generate_roadmap(
        self,
        context: Dict[str, Any],
        career_title: str,
        weekly_hours: int | None = None,
        budget_context: str | None = None,
        learning_style: str | None = None,
    ) -> Dict[str, Any]:
        """Return validated roadmap with stages & milestones."""

    @abstractmethod
    def regenerate_roadmap_section(
        self,
        context: Dict[str, Any],
        career_title: str,
        stage: str,
        adjustment_notes: str | None = None,
    ) -> List[Dict[str, Any]]:
        """Regenerate milestones for a selected stage."""

    @abstractmethod
    def chat_copilot(
        self,
        context: Dict[str, Any],
        history: List[Dict[str, str]],
        user_message: str,
    ) -> Dict[str, Any]:
        """Return Career Copilot reply + optional structured suggestions."""
