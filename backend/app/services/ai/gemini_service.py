import json
import time
from typing import Any, Dict, List

from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError

from app.core.config import get_settings
from app.services.ai.base import AIConfigurationError, AIProviderError, BaseAIService
from app.services.ai.prompts import (
    build_copilot_prompt,
    build_recommendations_prompt,
    build_roadmap_prompt,
    build_roadmap_section_prompt,
    build_skill_gap_prompt,
)


class _RecommendationItem(BaseModel):
    career_title: str
    career_slug: str | None = None
    career_category: str = "General"
    pathway_type: str = "technical"
    why_suitable: str
    relevant_qualifications: List[str] = Field(default_factory=list)
    relevant_strengths: List[str] = Field(default_factory=list)
    required_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    recommended_next_steps: List[str] = Field(default_factory=list)
    alternative_paths: List[str] = Field(default_factory=list)
    evidence_level: str = "moderate"
    limitations_and_requirements: List[str] = Field(default_factory=list)
    follow_up_questions: List[str] = Field(default_factory=list)


class _RecommendationsEnvelope(BaseModel):
    recommendations: List[_RecommendationItem] = Field(min_length=1)


class _SkillGapEnvelope(BaseModel):
    methodology_explanation: str
    existing_relevant_skills: List[Dict[str, Any]] = Field(default_factory=list)
    skills_to_improve: List[Dict[str, Any]] = Field(default_factory=list)
    missing_skills: List[Dict[str, Any]] = Field(default_factory=list)
    learning_priorities: List[str] = Field(default_factory=list)
    suggested_projects: List[Dict[str, Any]] = Field(default_factory=list)
    limitations_note: str = "AI-assisted comparison for guidance only."


class _MilestoneItem(BaseModel):
    order_index: int = 1
    stage: str
    title: str
    explanation: str
    why_it_matters: str
    required_skills: List[str] = Field(default_factory=list)
    recommended_activities: List[str] = Field(default_factory=list)
    suggested_resources: List[Dict[str, Any]] = Field(default_factory=list)
    estimated_effort: str | None = None
    prerequisites: List[str] = Field(default_factory=list)
    completion_criteria: str


class _RoadmapEnvelope(BaseModel):
    summary: str
    disclaimer: str = "Guidance only; does not guarantee admission or employment."
    milestones: List[_MilestoneItem] = Field(min_length=1)


class _RoadmapSectionEnvelope(BaseModel):
    milestones: List[_MilestoneItem] = Field(min_length=1)


class _CopilotEnvelope(BaseModel):
    reply: str
    referenced_facts: List[str] = Field(default_factory=list)
    suggested_next_actions: List[str] = Field(default_factory=list)
    suggested_target_career: str | None = None


class GeminiAIService(BaseAIService):
    provider_name = "gemini"

    def __init__(self) -> None:
        self.settings = get_settings()
        self.last_usage: Dict[str, Any] = {}

    def _call_json(self, prompt: str, schema_cls: type[BaseModel], temperature: float = 0.2) -> BaseModel:
        if not self.settings.GEMINI_API_KEY:
            raise AIConfigurationError(
                "Gemini API key is not configured. Please set GEMINI_API_KEY in backend/.env to run AI analysis."
            )

        client = genai.Client(
            api_key=self.settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(api_version="v1beta"),
        )
        last_err: Exception | None = None
        retries = max(0, self.settings.AI_MAX_RETRIES)

        json_model = self.settings.GEMINI_JSON_MODEL or self.settings.GEMINI_MODEL
        for attempt in range(retries + 1):
            start = time.monotonic()
            try:
                resp = client.models.generate_content(
                    model=json_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                        response_mime_type="application/json",
                    ),
                )
                latency_ms = int((time.monotonic() - start) * 1000)
                usage_meta = getattr(resp, "usage_metadata", None)
                self.last_usage = {
                    "model_name": json_model,
                    "prompt_tokens": getattr(usage_meta, "prompt_token_count", None),
                    "output_tokens": getattr(usage_meta, "candidates_token_count", None),
                    "latency_ms": latency_ms,
                }
                raw_text = (resp.text or "").strip()
                if raw_text.startswith("```"):
                    raw_text = raw_text.strip("`")
                    if raw_text.lower().startswith("json"):
                        raw_text = raw_text[4:].strip()
                data = json.loads(raw_text)
                return schema_cls.model_validate(data)
            except (json.JSONDecodeError, ValidationError, Exception) as exc:
                last_err = exc
                if attempt < retries:
                    time.sleep(0.6 * (attempt + 1))

        raise AIProviderError(
            f"AI service could not produce a valid structured response after retries. ({type(last_err).__name__})"
        )

    def generate_career_recommendations(
        self,
        context: Dict[str, Any],
        refinement_notes: str | None = None,
        focus_pathway_types: List[str] | None = None,
    ) -> List[Dict[str, Any]]:
        prompt = build_recommendations_prompt(context, refinement_notes, focus_pathway_types)
        parsed: _RecommendationsEnvelope = self._call_json(prompt, _RecommendationsEnvelope)  # type: ignore
        return [item.model_dump() for item in parsed.recommendations]

    def generate_skill_gap_analysis(
        self,
        context: Dict[str, Any],
        career_title: str,
        career_catalog_entry: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        prompt = build_skill_gap_prompt(context, career_title, career_catalog_entry)
        parsed: _SkillGapEnvelope = self._call_json(prompt, _SkillGapEnvelope)  # type: ignore
        return parsed.model_dump()

    def generate_roadmap(
        self,
        context: Dict[str, Any],
        career_title: str,
        weekly_hours: int | None = None,
        budget_context: str | None = None,
        learning_style: str | None = None,
    ) -> Dict[str, Any]:
        prompt = build_roadmap_prompt(context, career_title, weekly_hours, budget_context, learning_style)
        parsed: _RoadmapEnvelope = self._call_json(prompt, _RoadmapEnvelope)  # type: ignore
        return parsed.model_dump()

    def regenerate_roadmap_section(
        self,
        context: Dict[str, Any],
        career_title: str,
        stage: str,
        adjustment_notes: str | None = None,
    ) -> List[Dict[str, Any]]:
        prompt = build_roadmap_section_prompt(context, career_title, stage, adjustment_notes)
        parsed: _RoadmapSectionEnvelope = self._call_json(prompt, _RoadmapSectionEnvelope)  # type: ignore
        return [m.model_dump() for m in parsed.milestones]

    def chat_copilot(
        self,
        context: Dict[str, Any],
        history: List[Dict[str, str]],
        user_message: str,
    ) -> Dict[str, Any]:
        prompt = build_copilot_prompt(context, history, user_message)
        parsed: _CopilotEnvelope = self._call_json(prompt, _CopilotEnvelope, temperature=0.35)  # type: ignore
        return parsed.model_dump()
