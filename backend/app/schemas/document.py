from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ExtractedFieldValue(BaseModel):
    value: Optional[Any] = None
    confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    source_document_id: Optional[str] = None
    page_number: Optional[int] = 1


class SubjectGradeItem(BaseModel):
    subject: str
    grade: Optional[str] = None
    marks: Optional[str] = None
    confidence: Optional[float] = None


class OCRJobResponse(BaseModel):
    id: str
    document_id: str
    provider: str
    status: str
    attempt_count: int
    average_confidence: Optional[float] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ExtractedRecordResponse(BaseModel):
    id: str
    document_id: str
    document_type: str
    overall_confidence: float
    requires_manual_review: bool
    review_reason: Optional[str] = None
    extracted_fields: dict[str, Any]
    subject_grades: List[dict[str, Any]]
    review_status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentResponse(BaseModel):
    id: str
    original_filename: str
    mime_type: str
    file_size_bytes: int
    page_count: int
    document_category_hint: Optional[str] = None
    status: str
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    latest_ocr_job: Optional[OCRJobResponse] = None
    extracted_record: Optional[ExtractedRecordResponse] = None

    model_config = {"from_attributes": True}


class VerifiedAcademicRecordCreate(BaseModel):
    source_document_id: Optional[str] = None
    extracted_record_id: Optional[str] = None
    data_source: str = Field(default="student_entered", pattern="^(ocr_extracted|student_confirmed|student_entered)$")
    document_type: str = Field(default="academic_record", max_length=64)
    student_name: Optional[str] = Field(default=None, max_length=150)
    institution: Optional[str] = Field(default=None, max_length=200)
    education_level: Optional[str] = Field(default=None, max_length=80)
    board: Optional[str] = Field(default=None, max_length=120)
    group_or_subject: Optional[str] = Field(default=None, max_length=120)
    examination_name: Optional[str] = Field(default=None, max_length=120)
    passing_year: Optional[int] = Field(default=None, ge=1970, le=2040)
    gpa_or_cgpa: Optional[str] = Field(default=None, max_length=32)
    gpa_scale: Optional[str] = Field(default=None, max_length=32)
    total_marks: Optional[str] = Field(default=None, max_length=40)
    subject_grades: List[SubjectGradeItem] = Field(default_factory=list)
    degree_title: Optional[str] = Field(default=None, max_length=160)
    major_or_specialization: Optional[str] = Field(default=None, max_length=160)
    academic_achievements: List[str] = Field(default_factory=list)
    certificate_name: Optional[str] = Field(default=None, max_length=180)
    issuing_organization: Optional[str] = Field(default=None, max_length=180)
    completion_date: Optional[str] = Field(default=None, max_length=40)
    notes: Optional[str] = None


class VerifiedAcademicRecordResponse(BaseModel):
    id: str
    user_id: str
    source_document_id: Optional[str] = None
    extracted_record_id: Optional[str] = None
    data_source: str
    document_type: str
    student_name: Optional[str] = None
    institution: Optional[str] = None
    education_level: Optional[str] = None
    board: Optional[str] = None
    group_or_subject: Optional[str] = None
    examination_name: Optional[str] = None
    passing_year: Optional[int] = None
    gpa_or_cgpa: Optional[str] = None
    gpa_scale: Optional[str] = None
    total_marks: Optional[str] = None
    subject_grades: List[dict[str, Any]]
    degree_title: Optional[str] = None
    major_or_specialization: Optional[str] = None
    academic_achievements: List[str]
    certificate_name: Optional[str] = None
    issuing_organization: Optional[str] = None
    completion_date: Optional[str] = None
    notes: Optional[str] = None
    verified_at: datetime
    created_at: datetime

    model_config = {"from_attributes": True}
