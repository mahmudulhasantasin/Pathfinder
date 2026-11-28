from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class CareerRoadmap(Base):
    __tablename__ = "career_roadmaps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    career_title: Mapped[str] = mapped_column(String(160), nullable=False)
    career_slug: Mapped[str | None] = mapped_column(String(120), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    weekly_hours_target: Mapped[int | None] = mapped_column(Integer, nullable=True)
    budget_context: Mapped[str | None] = mapped_column(String(120), nullable=True)
    learning_style: Mapped[str | None] = mapped_column(String(80), nullable=True)
    disclaimer: Mapped[str] = mapped_column(
        Text,
        default="This roadmap is a personalized learning plan for guidance only and does not guarantee admission, scholarships, or employment.",
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="roadmaps")
    milestones = relationship(
        "RoadmapMilestone",
        back_populates="roadmap",
        order_by="RoadmapMilestone.order_index",
        cascade="all, delete-orphan",
    )


class RoadmapMilestone(Base):
    __tablename__ = "roadmap_milestones"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    roadmap_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("career_roadmaps.id", ondelete="CASCADE"), index=True
    )
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    stage: Mapped[str] = mapped_column(String(80), nullable=False)  # Foundation, Skill development, etc.
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    why_it_matters: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    recommended_activities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    suggested_resources: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    estimated_effort: Mapped[str | None] = mapped_column(String(80), nullable=True)
    prerequisites: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    completion_criteria: Mapped[str] = mapped_column(Text, nullable=False)

    # not_started | in_progress | completed
    status: Mapped[str] = mapped_column(String(32), default="not_started", nullable=False)
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    roadmap = relationship("CareerRoadmap", back_populates="milestones")


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    provider: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(48), nullable=False)  # documentation | course | book | practice
    url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    skill_tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    career_slugs: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    cost_note: Mapped[str] = mapped_column(String(120), default="Check provider site for current pricing", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_curated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
