from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class CareerCategoryResponse(BaseModel):
    id: str
    slug: str
    name: str
    description: Optional[str] = None

    model_config = {"from_attributes": True}


class CareerProfileResponse(BaseModel):
    id: str
    slug: str
    title: str
    category_slug: Optional[str] = None
    category_name: Optional[str] = None
    pathway_type: str
    summary: str
    typical_responsibilities: List[str]
    education_levels: List[str]
    required_qualifications: List[str]
    bangladesh_pathways: List[str]
    international_pathways: List[str]
    core_skills: List[str]
    recommended_projects: List[str]
    relevant_certifications: List[str]
    career_progression: List[str]
    challenges_and_considerations: List[str]
    interest_tags: List[str]
    data_notice: str
    is_saved: bool = False

    model_config = {"from_attributes": True}


class RecommendationGenerateRequest(BaseModel):
    refinement_notes: Optional[str] = Field(default=None, max_length=600)
    focus_pathway_types: List[str] = Field(default_factory=list)


class CareerRecommendationResponse(BaseModel):
    id: str
    batch_id: str
    career_slug: Optional[str] = None
    career_title: str
    career_category: str
    pathway_type: str
    why_suitable: str
    relevant_qualifications: List[str]
    relevant_strengths: List[str]
    required_skills: List[str]
    missing_skills: List[str]
    recommended_next_steps: List[str]
    alternative_paths: List[str]
    evidence_level: str
    limitations_and_requirements: List[str]
    follow_up_questions: List[str]
    is_selected_goal: bool
    ai_provider: str
    model_used: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class StudentSkillCreate(BaseModel):
    skill_name: str = Field(min_length=1, max_length=120)
    category: str = Field(default="general", max_length=64)
    status: str = Field(default="learning", pattern="^(not_started|learning|practiced|completed)$")
    proficiency_level: str = Field(default="beginner", pattern="^(beginner|intermediate|advanced)$")
    notes: Optional[str] = None


class StudentSkillUpdate(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(not_started|learning|practiced|completed)$")
    proficiency_level: Optional[str] = Field(default=None, pattern="^(beginner|intermediate|advanced)$")
    notes: Optional[str] = None


class StudentSkillResponse(BaseModel):
    id: str
    skill_id: str
    skill_name: str
    category: str
    status: str
    proficiency_level: str
    source: str
    notes: Optional[str] = None
    updated_at: datetime


class SkillGapRequest(BaseModel):
    career_title: str = Field(min_length=2, max_length=160)
    career_slug: Optional[str] = None


class SkillGapAnalysisResponse(BaseModel):
    id: str
    career_title: str
    career_slug: Optional[str] = None
    methodology_explanation: str
    existing_relevant_skills: List[dict[str, Any]]
    skills_to_improve: List[dict[str, Any]]
    missing_skills: List[dict[str, Any]]
    learning_priorities: List[str]
    suggested_projects: List[dict[str, Any]]
    limitations_note: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SavedCareerRequest(BaseModel):
    career_slug: str = Field(min_length=1, max_length=120)
    career_title: str = Field(min_length=1, max_length=160)
    notes: Optional[str] = None
