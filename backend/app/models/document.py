from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"
    __table_args__ = (UniqueConstraint("user_id", "sha256_hash", name="uq_user_doc_sha256"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    document_category_hint: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Processing lifecycle: uploaded | queued | processing | needs_review | verified | failed
    status: Mapped[str] = mapped_column(String(32), default="uploaded", index=True, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="documents")
    ocr_jobs = relationship("OCRProcessingJob", back_populates="document", cascade="all, delete-orphan")
    extracted_records = relationship(
        "ExtractedAcademicRecord", back_populates="document", cascade="all, delete-orphan"
    )


class OCRProcessingJob(Base):
    __tablename__ = "ocr_processing_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("uploaded_documents.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    # queued | running | completed | failed
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True, nullable=False)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    average_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    provider_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    document = relationship("UploadedDocument", back_populates="ocr_jobs")


class ExtractedAcademicRecord(Base):
    __tablename__ = "extracted_academic_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("uploaded_documents.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    ocr_job_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("ocr_processing_jobs.id", ondelete="SET NULL"), nullable=True
    )

    document_type: Mapped[str] = mapped_column(String(64), default="unknown", nullable=False)
    overall_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    requires_manual_review: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    review_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Structured fields map: {field_name: {value, confidence, source_document_id, page_number}}
    extracted_fields: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    subject_grades: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # pending_review | verified | rejected
    review_status: Mapped[str] = mapped_column(String(32), default="pending_review", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    document = relationship("UploadedDocument", back_populates="extracted_records")


class VerifiedAcademicRecord(Base):
    __tablename__ = "verified_academic_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    source_document_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("uploaded_documents.id", ondelete="SET NULL"), nullable=True
    )
    extracted_record_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("extracted_academic_records.id", ondelete="SET NULL"), nullable=True
    )

    # Provenance: ocr_extracted | student_confirmed | student_entered
    data_source: Mapped[str] = mapped_column(String(32), default="student_confirmed", nullable=False)
    document_type: Mapped[str] = mapped_column(String(64), default="academic_record", nullable=False)

    student_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    institution: Mapped[str | None] = mapped_column(String(200), nullable=True)
    education_level: Mapped[str | None] = mapped_column(String(80), nullable=True)
    board: Mapped[str | None] = mapped_column(String(120), nullable=True)
    group_or_subject: Mapped[str | None] = mapped_column(String(120), nullable=True)
    examination_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    passing_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gpa_or_cgpa: Mapped[str | None] = mapped_column(String(32), nullable=True)
    gpa_scale: Mapped[str | None] = mapped_column(String(32), nullable=True)
    total_marks: Mapped[str | None] = mapped_column(String(40), nullable=True)
    subject_grades: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    degree_title: Mapped[str | None] = mapped_column(String(160), nullable=True)
    major_or_specialization: Mapped[str | None] = mapped_column(String(160), nullable=True)
    academic_achievements: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    certificate_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    issuing_organization: Mapped[str | None] = mapped_column(String(180), nullable=True)
    completion_date: Mapped[str | None] = mapped_column(String(40), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user = relationship("User", back_populates="verified_records")
