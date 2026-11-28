from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.career import CareerRecommendation, SkillGapAnalysis
from app.models.document import UploadedDocument
from app.models.roadmap import CareerRoadmap
from app.models.user import User
from app.services.context_builder import build_verified_student_context
from app.services.report_export import build_career_report_html

router = APIRouter(prefix="/reports", tags=["Reports & Data Export"])


@router.get("/export")
def export_career_report(
    format: str = Query(default="html", pattern="^(html|json)$"),
    include_documents: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ctx = build_verified_student_context(db, current_user)
    recs = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.user_id == current_user.id)
        .order_by(CareerRecommendation.created_at.desc())
        .limit(6)
        .all()
    )
    latest_gap = (
        db.query(SkillGapAnalysis)
        .filter(SkillGapAnalysis.user_id == current_user.id)
        .order_by(SkillGapAnalysis.created_at.desc())
        .first()
    )
    active_roadmap = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.user_id == current_user.id, CareerRoadmap.is_active == True)  # noqa: E712
        .order_by(CareerRoadmap.updated_at.desc())
        .first()
    )

    docs_payload = None
    if include_documents:
        docs = db.query(UploadedDocument).filter(UploadedDocument.user_id == current_user.id).all()
        docs_payload = [{"original_filename": d.original_filename, "status": d.status} for d in docs]

    rec_dicts = [
        {
            "career_title": r.career_title,
            "pathway_type": r.pathway_type,
            "evidence_level": r.evidence_level,
            "why_suitable": r.why_suitable,
            "required_skills": r.required_skills,
            "missing_skills": r.missing_skills,
        }
        for r in recs
    ]
    gap_dict = (
        {
            "career_title": latest_gap.career_title,
            "methodology_explanation": latest_gap.methodology_explanation,
            "learning_priorities": latest_gap.learning_priorities,
        }
        if latest_gap
        else None
    )
    roadmap_dict = (
        {
            "career_title": active_roadmap.career_title,
            "summary": active_roadmap.summary,
            "milestones": [
                {
                    "order_index": m.order_index,
                    "stage": m.stage,
                    "title": m.title,
                    "estimated_effort": m.estimated_effort,
                    "status": m.status,
                }
                for m in active_roadmap.milestones
            ],
        }
        if active_roadmap
        else None
    )

    if format == "json":
        return {
            "student": {"full_name": current_user.full_name, "email": current_user.email},
            "profile": ctx["profile"],
            "verified_academic_records": ctx["verified_academic_records"],
            "skills": ctx["skills"],
            "recommendations": rec_dicts,
            "skill_gap": gap_dict,
            "roadmap": roadmap_dict,
            "documents_included": docs_payload,
        }

    html = build_career_report_html(
        user_name=current_user.full_name,
        user_email=current_user.email,
        profile_data=ctx["profile"],
        verified_records=ctx["verified_academic_records"],
        skills=ctx["skills"],
        recommendations=rec_dicts,
        skill_gap=gap_dict,
        roadmap=roadmap_dict,
        include_documents=include_documents,
        documents=docs_payload,
    )
    return Response(
        content=html,
        media_type="text/html",
        headers={"Content-Disposition": 'attachment; filename="pathfinder-career-report.html"'},
    )
