from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.documents import process_document_ocr_job, serialize_document
from app.core.config import get_settings
from app.core.database import get_db
from app.models.document import (
    ExtractedAcademicRecord,
    OCRProcessingJob,
    UploadedDocument,
    VerifiedAcademicRecord,
)
from app.models.user import User
from app.schemas.document import DocumentResponse, VerifiedAcademicRecordCreate, VerifiedAcademicRecordResponse

router = APIRouter(prefix="/ocr", tags=["OCR Processing"])


@router.post("/documents/{document_id}/retry", response_model=DocumentResponse)
def retry_ocr(
    document_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.id == document_id, UploadedDocument.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Prevent duplicate concurrent jobs
    active_job = (
        db.query(OCRProcessingJob)
        .filter(
            OCRProcessingJob.document_id == doc.id,
            OCRProcessingJob.status.in_(["queued", "running"]),
        )
        .first()
    )
    if active_job:
        return serialize_document(db, doc)

    settings = get_settings()
    job = OCRProcessingJob(
        document_id=doc.id,
        user_id=current_user.id,
        provider=settings.OCR_PROVIDER,
        status="queued",
    )
    doc.status = "queued"
    doc.error_message = None
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(process_document_ocr_job, doc.id, job.id)
    return serialize_document(db, doc)


@router.post("/documents/{document_id}/verify", response_model=VerifiedAcademicRecordResponse, status_code=201)
def verify_extracted_document(
    document_id: str,
    payload: VerifiedAcademicRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.id == document_id, UploadedDocument.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    extracted = (
        db.query(ExtractedAcademicRecord)
        .filter(ExtractedAcademicRecord.document_id == doc.id, ExtractedAcademicRecord.user_id == current_user.id)
        .first()
    )

    existing_verified = (
        db.query(VerifiedAcademicRecord)
        .filter(
            VerifiedAcademicRecord.source_document_id == doc.id,
            VerifiedAcademicRecord.user_id == current_user.id,
        )
        .first()
    )

    data = payload.model_dump(exclude={"subject_grades", "source_document_id", "extracted_record_id"})
    subjects = [s.model_dump() for s in payload.subject_grades]

    if existing_verified:
        for k, v in data.items():
            setattr(existing_verified, k, v)
        existing_verified.data_source = "student_confirmed"
        existing_verified.subject_grades = subjects
        existing_verified.verified_at = datetime.now(timezone.utc)
        verified_rec = existing_verified
    else:
        verified_rec = VerifiedAcademicRecord(
            user_id=current_user.id,
            source_document_id=doc.id,
            extracted_record_id=extracted.id if extracted else None,
            **{**data, "data_source": "student_confirmed"},
            subject_grades=subjects,
        )
        db.add(verified_rec)

    if extracted:
        extracted.review_status = "verified"
    doc.status = "verified"
    doc.error_message = None

    db.commit()
    db.refresh(verified_rec)
    return verified_rec
