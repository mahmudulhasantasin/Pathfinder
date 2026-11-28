from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class RoadmapGenerateRequest(BaseModel):
    career_title: str = Field(min_length=2, max_length=160)
    career_slug: Optional[str] = None
    weekly_hours_target: Optional[int] = Field(default=None, ge=1, le=70)
    budget_context: Optional[str] = Field(default=None, max_length=120)
    learning_style: Optional[str] = Field(default=None, max_length=80)


class MilestoneUpdateRequest(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(not_started|in_progress|completed)$")
    title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    explanation: Optional[str] = None
    estimated_effort: Optional[str] = Field(default=None, max_length=80)


class CustomMilestoneCreate(BaseModel):
    stage: str = Field(default="Skill development", max_length=80)
    title: str = Field(min_length=2, max_length=200)
    explanation: str = Field(min_length=5)
    why_it_matters: str = Field(default="Custom student milestone supporting target career readiness.")
    required_skills: List[str] = Field(default_factory=list)
    recommended_activities: List[str] = Field(default_factory=list)
    estimated_effort: Optional[str] = Field(default=None, max_length=80)
    prerequisites: List[str] = Field(default_factory=list)
    completion_criteria: str = Field(default="Completed according to personal study plan.")


class RoadmapSectionRegenerateRequest(BaseModel):
    stage: str = Field(min_length=2, max_length=80)
    adjustment_notes: Optional[str] = Field(default=None, max_length=500)


class RoadmapScheduleAdjustRequest(BaseModel):
    weekly_hours_target: int = Field(ge=1, le=70)
    budget_context: Optional[str] = Field(default=None, max_length=120)
    learning_style: Optional[str] = Field(default=None, max_length=80)


class RoadmapMilestoneResponse(BaseModel):
    id: str
    roadmap_id: str
    order_index: int
    stage: str
    title: str
    explanation: str
    why_it_matters: str
    required_skills: List[str]
    recommended_activities: List[str]
    suggested_resources: List[dict[str, Any]]
    estimated_effort: Optional[str] = None
    prerequisites: List[str]
    completion_criteria: str
    status: str
    is_custom: bool
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class CareerRoadmapResponse(BaseModel):
    id: str
    career_title: str
    career_slug: Optional[str] = None
    summary: str
    weekly_hours_target: Optional[int] = None
    budget_context: Optional[str] = None
    learning_style: Optional[str] = None
    disclaimer: str
    is_active: bool
    completion_percentage: int = 0
    milestones: List[RoadmapMilestoneResponse]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LearningResourceResponse(BaseModel):
    id: str
    title: str
    provider: str
    resource_type: str
    url: Optional[str] = None
    skill_tags: List[str]
    career_slugs: List[str]
    cost_note: str
    description: Optional[str] = None

    model_config = {"from_attributes": True}
