import hashlib
from io import BytesIO
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Response, UploadFile, status
from PIL import Image
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import SessionLocal, get_db
from app.models.document import (
    ExtractedAcademicRecord,
    OCRProcessingJob,
    UploadedDocument,
)
from app.models.user import User
from app.schemas.document import DocumentResponse, ExtractedRecordResponse, OCRJobResponse
from app.services.context_builder import has_consent
from app.services.extraction import extract_academic_structure
from app.services.ocr import get_ocr_provider
from app.services.storage import get_storage_provider

router = APIRouter(prefix="/documents", tags=["Documents"])

ALLOWED_MIME_EXTENSIONS = {
    "application/pdf": "pdf",
    "image/jpeg": "jpg",
    "image/png": "png",
}


def _detect_magic_mime(data: bytes, declared_mime: str | None, filename: str) -> str:
    if data.startswith(b"%PDF"):
        return "application/pdf"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Unsupported or corrupted file content. Only valid PDF, JPG/JPEG, and PNG files are accepted.",
    )


def _validate_and_inspect_file(data: bytes, mime_type: str) -> int:
    settings = get_settings()
    if len(data) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB limit.",
        )

    if mime_type == "application/pdf":
        try:
            reader = PdfReader(BytesIO(data))
            page_count = len(reader.pages)
            if page_count == 0:
                raise HTTPException(status_code=400, detail="PDF has zero pages.")
            if page_count > settings.MAX_PDF_PAGES:
                raise HTTPException(
                    status_code=400,
                    detail=f"PDF has {page_count} pages, exceeding the {settings.MAX_PDF_PAGES}-page limit.",
                )
            return page_count
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(status_code=400, detail="The PDF file appears corrupted or encrypted.")

    try:
        img = Image.open(BytesIO(data))
        img.verify()
        return 1
    except Exception:
        raise HTTPException(status_code=400, detail="The image file appears corrupted or unreadable.")


def process_document_ocr_job(document_id: str, job_id: str) -> None:
    """Background task executing OCR and structured academic extraction safely."""
    from datetime import datetime, timezone

    db = SessionLocal()
    try:
        doc = db.query(UploadedDocument).filter(UploadedDocument.id == document_id).first()
        job = db.query(OCRProcessingJob).filter(OCRProcessingJob.id == job_id).first()
        if not doc or not job:
            return

        doc.status = "processing"
        job.status = "running"
        job.attempt_count += 1
        job.started_at = datetime.now(timezone.utc)
        db.commit()

        storage = get_storage_provider()
        file_bytes = storage.read_bytes(doc.storage_key)

        ocr_provider = get_ocr_provider(job.provider)
        ocr_result = ocr_provider.extract_text(file_bytes, doc.mime_type, doc.original_filename)

        job.raw_text = ocr_result.full_text
        job.average_confidence = ocr_result.average_confidence
        job.provider_metadata = ocr_result.metadata
        job.completed_at = datetime.now(timezone.utc)

        allow_ai = has_consent(db, doc.user_id, "ai_processing")
        structured = extract_academic_structure(
            raw_text=ocr_result.full_text,
            doc_id=doc.id,
            ocr_confidence=ocr_result.average_confidence,
            filename=doc.original_filename,
            category_hint=doc.document_category_hint,
            allow_ai=allow_ai,
        )

        # Upsert extracted record for this document
        existing_rec = (
            db.query(ExtractedAcademicRecord)
            .filter(ExtractedAcademicRecord.document_id == doc.id)
            .first()
        )
        review_reason = ocr_result.quality_warning or structured.get("review_reason")
        if existing_rec:
            existing_rec.ocr_job_id = job.id
            existing_rec.document_type = structured["document_type"]
            existing_rec.overall_confidence = structured["overall_confidence"]
            existing_rec.requires_manual_review = True
            existing_rec.review_reason = review_reason
            existing_rec.extracted_fields = structured["extracted_fields"]
            existing_rec.subject_grades = structured["subject_grades"]
            existing_rec.review_status = "pending_review"
        else:
            db.add(
                ExtractedAcademicRecord(
                    document_id=doc.id,
                    user_id=doc.user_id,
                    ocr_job_id=job.id,
                    document_type=structured["document_type"],
                    overall_confidence=structured["overall_confidence"],
                    requires_manual_review=True,
                    review_reason=review_reason,
                    extracted_fields=structured["extracted_fields"],
                    subject_grades=structured["subject_grades"],
                    review_status="pending_review",
                )
            )

        if not ocr_result.is_readable:
            job.status = "completed"
            job.error_message = ocr_result.quality_warning
            doc.status = "needs_review"
            doc.error_message = ocr_result.quality_warning
        else:
            job.status = "completed"
            job.error_message = None
            doc.status = "needs_review"
            doc.error_message = None

        db.commit()
    except Exception as exc:
        db.rollback()
        doc = db.query(UploadedDocument).filter(UploadedDocument.id == document_id).first()
        job = db.query(OCRProcessingJob).filter(OCRProcessingJob.id == job_id).first()
        if job:
            job.status = "failed"
            job.error_message = f"Document processing failed: {type(exc).__name__}"
            job.completed_at = datetime.now(timezone.utc)
        if doc:
            doc.status = "failed"
            doc.error_message = "We could not process this document automatically. Please retry or replace the file."
        db.commit()
    finally:
        db.close()


def serialize_document(db: Session, doc: UploadedDocument) -> DocumentResponse:
    latest_job = (
        db.query(OCRProcessingJob)
        .filter(OCRProcessingJob.document_id == doc.id)
        .order_by(OCRProcessingJob.created_at.desc())
        .first()
    )
    extracted = (
        db.query(ExtractedAcademicRecord)
        .filter(ExtractedAcademicRecord.document_id == doc.id)
        .order_by(ExtractedAcademicRecord.created_at.desc())
        .first()
    )
    return DocumentResponse(
        id=doc.id,
        original_filename=doc.original_filename,
        mime_type=doc.mime_type,
        file_size_bytes=doc.file_size_bytes,
        page_count=doc.page_count,
        document_category_hint=doc.document_category_hint,
        status=doc.status,
        error_message=doc.error_message,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
        latest_ocr_job=OCRJobResponse.model_validate(latest_job) if latest_job else None,
        extracted_record=ExtractedRecordResponse.model_validate(extracted) if extracted else None,
    )


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    category_hint: Optional[str] = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = await file.read()
    mime_type = _detect_magic_mime(data, file.content_type, file.filename or "")
    page_count = _validate_and_inspect_file(data, mime_type)

    sha256_hash = hashlib.sha256(data).hexdigest()
    duplicate = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.user_id == current_user.id, UploadedDocument.sha256_hash == sha256_hash)
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"This exact document was already uploaded as '{duplicate.original_filename}'.",
        )

    storage = get_storage_provider()
    ext = ALLOWED_MIME_EXTENSIONS[mime_type]
    storage_key = storage.save_bytes(data, ext)

    doc = UploadedDocument(
        user_id=current_user.id,
        original_filename=(file.filename or f"document.{ext}")[:240],
        storage_key=storage_key,
        mime_type=mime_type,
        file_size_bytes=len(data),
        page_count=page_count,
        sha256_hash=sha256_hash,
        document_category_hint=category_hint,
        status="queued",
    )
    db.add(doc)
    db.flush()

    settings = get_settings()
    job = OCRProcessingJob(
        document_id=doc.id,
        user_id=current_user.id,
        provider=settings.OCR_PROVIDER,
        status="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(doc)
    db.refresh(job)

    background_tasks.add_task(process_document_ocr_job, doc.id, job.id)
    return serialize_document(db, doc)


@router.get("", response_model=List[DocumentResponse])
def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    docs = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.user_id == current_user.id)
        .order_by(UploadedDocument.created_at.desc())
        .all()
    )
    return [serialize_document(db, d) for d in docs]


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: str,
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
    return serialize_document(db, doc)


@router.get("/{document_id}/file")
def download_document_preview(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Authenticated private file preview—never exposed via public static URLs."""
    doc = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.id == document_id, UploadedDocument.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    storage = get_storage_provider()
    try:
        content = storage.read_bytes(doc.storage_key)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Stored document file not found.")

    return Response(
        content=content,
        media_type=doc.mime_type,
        headers={
            "Content-Disposition": f'inline; filename="{doc.original_filename}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        },
    )


@router.delete("/{document_id}")
def delete_document(
    document_id: str,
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

    storage = get_storage_provider()
    storage.delete(doc.storage_key)
    db.delete(doc)
    db.commit()
    return {"message": "Document and its extracted draft records deleted."}
