from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    id: str
    title: str
    message: str
    category: str
    action_url: Optional[str] = None
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardSummaryResponse(BaseModel):
    profile_completion: int
    onboarding_completed: bool
    target_career_title: Optional[str] = None
    verified_records_count: int
    documents_summary: dict[str, int]
    skills_summary: dict[str, int]
    recommendations_count: int
    saved_careers_count: int
    active_roadmap_summary: Optional[dict[str, Any]] = None
    upcoming_milestones: List[dict[str, Any]]
    unread_notifications_count: int
    recent_activities: List[dict[str, Any]]
    ai_configured: bool
    ocr_provider: str
