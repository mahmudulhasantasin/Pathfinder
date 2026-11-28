from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(64), default="general", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    skill_id: Mapped[str] = mapped_column(String(36), ForeignKey("skills.id", ondelete="CASCADE"), index=True)

    # not_started | learning | practiced | completed
    status: Mapped[str] = mapped_column(String(32), default="learning", nullable=False)
    proficiency_level: Mapped[str] = mapped_column(String(32), default="beginner", nullable=False)
    # student_entered | student_confirmed | ai_inferred
    source: Mapped[str] = mapped_column(String(32), default="student_entered", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="student_skills")
    skill = relationship("Skill")


class CareerCategory(Base):
    __tablename__ = "career_categories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    careers = relationship("CareerProfile", back_populates="category")


class CareerProfile(Base):
    __tablename__ = "career_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    category_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("career_categories.id", ondelete="SET NULL"), nullable=True
    )
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    pathway_type: Mapped[str] = mapped_column(String(64), default="technical", nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    typical_responsibilities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    education_levels: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    required_qualifications: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    bangladesh_pathways: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    international_pathways: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    core_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    recommended_projects: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    relevant_certifications: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    career_progression: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    challenges_and_considerations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    interest_tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    data_notice: Mapped[str] = mapped_column(
        Text,
        default="General career guidance based on curated educational pathways. Verify institution-specific admission and employer requirements independently.",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    category = relationship("CareerCategory", back_populates="careers")


class SavedCareer(Base):
    __tablename__ = "saved_careers"
    __table_args__ = (UniqueConstraint("user_id", "career_slug", name="uq_user_saved_career"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    career_profile_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("career_profiles.id", ondelete="SET NULL"), nullable=True
    )
    career_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    career_title: Mapped[str] = mapped_column(String(160), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="saved_careers")


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    batch_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    career_slug: Mapped[str | None] = mapped_column(String(120), nullable=True)
    career_title: Mapped[str] = mapped_column(String(160), nullable=False)
    career_category: Mapped[str] = mapped_column(String(80), nullable=False)
    pathway_type: Mapped[str] = mapped_column(String(64), default="technical", nullable=False)
    why_suitable: Mapped[str] = mapped_column(Text, nullable=False)
    relevant_qualifications: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    relevant_strengths: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    required_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    missing_skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    recommended_next_steps: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    alternative_paths: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    evidence_level: Mapped[str] = mapped_column(String(32), default="moderate", nullable=False)
    limitations_and_requirements: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    follow_up_questions: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    is_selected_goal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ai_provider: Mapped[str] = mapped_column(String(64), default="gemini", nullable=False)
    model_used: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="recommendations")


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    career_title: Mapped[str] = mapped_column(String(160), nullable=False)
    career_slug: Mapped[str | None] = mapped_column(String(120), nullable=True)
    methodology_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    existing_relevant_skills: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    skills_to_improve: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    missing_skills: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    learning_priorities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    suggested_projects: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    limitations_note: Mapped[str] = mapped_column(
        Text,
        default="AI-assisted comparison of your verified profile against general role expectations; not a standardized test or psychometric score.",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="skill_gap_analyses")
