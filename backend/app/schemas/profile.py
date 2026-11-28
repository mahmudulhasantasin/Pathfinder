from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ProjectItem(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    description: Optional[str] = None
    skills_used: List[str] = Field(default_factory=list)
    url: Optional[str] = None


class ManualCertificationItem(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    issuing_organization: Optional[str] = None
    completion_date: Optional[str] = None


class StudentProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    current_education_level: Optional[str] = Field(default=None, max_length=80)
    board_or_institution: Optional[str] = Field(default=None, max_length=180)
    academic_group_or_subject: Optional[str] = Field(default=None, max_length=120)
    country: Optional[str] = Field(default=None, max_length=80)
    preferred_language: Optional[str] = Field(default=None, max_length=40)
    interests: Optional[List[str]] = None
    favorite_subjects: Optional[List[str]] = None
    career_goals: Optional[str] = None
    preferred_career_fields: Optional[List[str]] = None
    preferred_location: Optional[str] = Field(default=None, max_length=120)
    budget_constraint: Optional[str] = Field(default=None, max_length=120)
    weekly_study_hours: Optional[int] = Field(default=None, ge=1, le=80)
    preferred_learning_style: Optional[str] = Field(default=None, max_length=80)
    projects: Optional[List[ProjectItem]] = None
    manual_certifications: Optional[List[ManualCertificationItem]] = None
    target_career_title: Optional[str] = Field(default=None, max_length=180)
    onboarding_step: Optional[int] = Field(default=None, ge=1, le=6)
    onboarding_completed: Optional[bool] = None
    initial_skills: Optional[List[str]] = None


class StudentProfileResponse(BaseModel):
    id: str
    user_id: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    current_education_level: Optional[str] = None
    board_or_institution: Optional[str] = None
    academic_group_or_subject: Optional[str] = None
    country: str
    preferred_language: str
    interests: List[str]
    favorite_subjects: List[str]
    career_goals: Optional[str] = None
    preferred_career_fields: List[str]
    preferred_location: Optional[str] = None
    budget_constraint: Optional[str] = None
    weekly_study_hours: Optional[int] = None
    preferred_learning_style: Optional[str] = None
    projects: List[dict[str, Any]]
    manual_certifications: List[dict[str, Any]]
    target_career_title: Optional[str] = None
    onboarding_step: int
    onboarding_completed: bool
    completion_percentage: int = 0
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserPreferenceUpdate(BaseModel):
    email_notifications: Optional[bool] = None
    milestone_reminders: Optional[bool] = None
    include_documents_in_export: Optional[bool] = None
    ui_theme: Optional[str] = Field(default=None, pattern="^(light|dark|system)$")


class UserPreferenceResponse(BaseModel):
    email_notifications: bool
    milestone_reminders: bool
    include_documents_in_export: bool
    ui_theme: str

    model_config = {"from_attributes": True}
