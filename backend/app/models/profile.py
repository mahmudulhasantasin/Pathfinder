from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )

    # Academic background
    current_education_level: Mapped[str | None] = mapped_column(String(80), nullable=True)
    board_or_institution: Mapped[str | None] = mapped_column(String(180), nullable=True)
    academic_group_or_subject: Mapped[str | None] = mapped_column(String(120), nullable=True)
    country: Mapped[str] = mapped_column(String(80), default="Bangladesh", nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(40), default="English", nullable=False)

    # Interests, skills, goals & constraints
    interests: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    favorite_subjects: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    career_goals: Mapped[str | None] = mapped_column(Text, nullable=True)
    preferred_career_fields: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    preferred_location: Mapped[str | None] = mapped_column(String(120), nullable=True)
    budget_constraint: Mapped[str | None] = mapped_column(String(120), nullable=True)
    weekly_study_hours: Mapped[int | None] = mapped_column(Integer, nullable=True)
    preferred_learning_style: Mapped[str | None] = mapped_column(String(80), nullable=True)

    # Profile extras (projects, certifications entered manually, target career)
    projects: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    manual_certifications: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    target_career_title: Mapped[str | None] = mapped_column(String(180), nullable=True)

    # Onboarding state
    onboarding_step: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="profile")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    milestone_reminders: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    include_documents_in_export: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ui_theme: Mapped[str] = mapped_column(String(24), default="light", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="preferences")
