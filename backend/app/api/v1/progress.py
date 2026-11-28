from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models.career import CareerRecommendation, SavedCareer, StudentSkill
from app.models.document import UploadedDocument, VerifiedAcademicRecord
from app.models.notification import Notification
from app.models.profile import StudentProfile
from app.models.roadmap import CareerRoadmap
from app.models.user import User
from app.schemas.progress import DashboardSummaryResponse, NotificationResponse
from app.services.context_builder import compute_profile_completion

router = APIRouter(prefix="/progress", tags=["Progress & Dashboard"])


@router.get("/dashboard", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    verified_records = (
        db.query(VerifiedAcademicRecord)
        .filter(VerifiedAcademicRecord.user_id == current_user.id)
        .order_by(VerifiedAcademicRecord.updated_at.desc())
        .all()
    )
    docs = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.user_id == current_user.id)
        .order_by(UploadedDocument.updated_at.desc())
        .all()
    )
    skills = db.query(StudentSkill).filter(StudentSkill.user_id == current_user.id).all()
    recs = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.user_id == current_user.id)
        .order_by(CareerRecommendation.created_at.desc())
        .all()
    )
    saved_count = db.query(SavedCareer).filter(SavedCareer.user_id == current_user.id).count()
    active_roadmap = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.user_id == current_user.id, CareerRoadmap.is_active == True)  # noqa: E712
        .order_by(CareerRoadmap.updated_at.desc())
        .first()
    )
    unread_notifs = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id, Notification.is_read == False)  # noqa: E712
        .count()
    )

    doc_summary = {
        "total": len(docs),
        "verified": sum(1 for d in docs if d.status == "verified"),
        "needs_review": sum(1 for d in docs if d.status == "needs_review"),
        "processing": sum(1 for d in docs if d.status in {"queued", "processing"}),
        "failed": sum(1 for d in docs if d.status == "failed"),
    }
    skills_summary = {
        "total": len(skills),
        "not_started": sum(1 for s in skills if s.status == "not_started"),
        "learning": sum(1 for s in skills if s.status == "learning"),
        "practiced": sum(1 for s in skills if s.status == "practiced"),
        "completed": sum(1 for s in skills if s.status == "completed"),
    }

    roadmap_summary = None
    upcoming_milestones = []
    if active_roadmap:
        total_m = len(active_roadmap.milestones)
        done_m = sum(1 for m in active_roadmap.milestones if m.status == "completed")
        roadmap_summary = {
            "id": active_roadmap.id,
            "career_title": active_roadmap.career_title,
            "total_milestones": total_m,
            "completed_milestones": done_m,
            "completion_percentage": int(round((done_m / total_m) * 100)) if total_m else 0,
        }
        upcoming_milestones = [
            {
                "id": m.id,
                "stage": m.stage,
                "title": m.title,
                "status": m.status,
                "estimated_effort": m.estimated_effort,
            }
            for m in active_roadmap.milestones
            if m.status != "completed"
        ][:4]

    recent_activities = []
    for d in docs[:3]:
        recent_activities.append({
            "type": "document",
            "title": f"Document '{d.original_filename}' ({d.status.replace('_', ' ')})",
            "timestamp": d.updated_at.isoformat(),
        })
    for r in verified_records[:2]:
        recent_activities.append({
            "type": "record",
            "title": f"Verified {r.examination_name or r.degree_title or r.document_type}",
            "timestamp": r.updated_at.isoformat(),
        })
    recent_activities.sort(key=lambda x: x["timestamp"], reverse=True)

    return DashboardSummaryResponse(
        profile_completion=compute_profile_completion(profile, len(verified_records), len(skills)),
        onboarding_completed=bool(profile and profile.onboarding_completed),
        target_career_title=profile.target_career_title if profile else None,
        verified_records_count=len(verified_records),
        documents_summary=doc_summary,
        skills_summary=skills_summary,
        recommendations_count=len(recs),
        saved_careers_count=saved_count,
        active_roadmap_summary=roadmap_summary,
        upcoming_milestones=upcoming_milestones,
        unread_notifications_count=unread_notifs,
        recent_activities=recent_activities[:5],
        ai_configured=bool(settings.GEMINI_API_KEY) or settings.AI_PROVIDER == "mock",
        ocr_provider=settings.OCR_PROVIDER,
    )


@router.get("/notifications", response_model=List[NotificationResponse])
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(30)
        .all()
    )


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == current_user.id)
        .first()
    )
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    return {"message": "Marked as read."}
