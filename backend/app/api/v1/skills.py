from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import limit_by_ip
from app.models.career import CareerProfile, Skill, SkillGapAnalysis, StudentSkill
from app.models.user import User
from app.schemas.career import (
    SkillGapAnalysisResponse,
    SkillGapRequest,
    StudentSkillCreate,
    StudentSkillResponse,
    StudentSkillUpdate,
)
from app.services.ai import get_ai_service
from app.services.ai.base import AIConfigurationError, AIProviderError
from app.services.context_builder import build_verified_student_context, has_consent, log_ai_usage

router = APIRouter(prefix="/skills", tags=["Skills & Skill-Gap Analysis"])


def _serialize_student_skill(ss: StudentSkill, sk: Skill) -> StudentSkillResponse:
    return StudentSkillResponse(
        id=ss.id,
        skill_id=sk.id,
        skill_name=sk.name,
        category=sk.category,
        status=ss.status,
        proficiency_level=ss.proficiency_level,
        source=ss.source,
        notes=ss.notes,
        updated_at=ss.updated_at,
    )


@router.get("", response_model=List[StudentSkillResponse])
def list_student_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.user_id == current_user.id)
        .order_by(StudentSkill.updated_at.desc())
        .all()
    )
    return [_serialize_student_skill(ss, sk) for ss, sk in rows]


@router.post("", response_model=StudentSkillResponse, status_code=201)
def add_student_skill(
    payload: StudentSkillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    clean_name = payload.skill_name.strip()
    slug = clean_name.lower().replace("&", "and").replace("/", "-").replace(" ", "-")
    skill = db.query(Skill).filter(Skill.slug == slug).first()
    if not skill:
        skill = Skill(name=clean_name, slug=slug, category=payload.category)
        db.add(skill)
        db.flush()

    existing = (
        db.query(StudentSkill)
        .filter(StudentSkill.user_id == current_user.id, StudentSkill.skill_id == skill.id)
        .first()
    )
    if existing:
        existing.status = payload.status
        existing.proficiency_level = payload.proficiency_level
        existing.notes = payload.notes
        db.commit()
        db.refresh(existing)
        return _serialize_student_skill(existing, skill)

    ss = StudentSkill(
        user_id=current_user.id,
        skill_id=skill.id,
        status=payload.status,
        proficiency_level=payload.proficiency_level,
        source="student_entered",
        notes=payload.notes,
    )
    db.add(ss)
    db.commit()
    db.refresh(ss)
    return _serialize_student_skill(ss, skill)


@router.patch("/{student_skill_id}", response_model=StudentSkillResponse)
def update_student_skill(
    student_skill_id: str,
    payload: StudentSkillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.id == student_skill_id, StudentSkill.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Skill entry not found.")
    ss, sk = row
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(ss, k, v)
    db.commit()
    db.refresh(ss)
    return _serialize_student_skill(ss, sk)


@router.delete("/{student_skill_id}")
def delete_student_skill(
    student_skill_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ss = (
        db.query(StudentSkill)
        .filter(StudentSkill.id == student_skill_id, StudentSkill.user_id == current_user.id)
        .first()
    )
    if not ss:
        raise HTTPException(status_code=404, detail="Skill entry not found.")
    db.delete(ss)
    db.commit()
    return {"message": "Skill removed."}


@router.get("/gap-analyses", response_model=List[SkillGapAnalysisResponse])
def list_skill_gap_analyses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(SkillGapAnalysis)
        .filter(SkillGapAnalysis.user_id == current_user.id)
        .order_by(SkillGapAnalysis.created_at.desc())
        .limit(10)
        .all()
    )


@router.post("/gap-analyses", response_model=SkillGapAnalysisResponse, status_code=201)
def run_skill_gap_analysis(
    payload: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("ai_skill_gap", max_requests=10, window_seconds=60)),
):
    if not has_consent(db, current_user.id, "ai_processing"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="AI processing consent is required for skill-gap analysis.",
        )

    catalog_entry = None
    if payload.career_slug:
        c = db.query(CareerProfile).filter(CareerProfile.slug == payload.career_slug).first()
        if c:
            catalog_entry = {
                "title": c.title,
                "core_skills": c.core_skills,
                "required_qualifications": c.required_qualifications,
                "recommended_projects": c.recommended_projects,
            }

    context = build_verified_student_context(db, current_user)
    ai = get_ai_service()

    try:
        result = ai.generate_skill_gap_analysis(context, payload.career_title, catalog_entry)
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except AIProviderError as exc:
        log_ai_usage(db, current_user.id, "skill_gap", ai.provider_name, getattr(ai, "last_usage", {}), False, type(exc).__name__)
        raise HTTPException(status_code=502, detail=str(exc))

    log_ai_usage(db, current_user.id, "skill_gap", ai.provider_name, getattr(ai, "last_usage", {}), True)

    analysis = SkillGapAnalysis(
        user_id=current_user.id,
        career_title=payload.career_title,
        career_slug=payload.career_slug,
        methodology_explanation=result["methodology_explanation"],
        existing_relevant_skills=result.get("existing_relevant_skills", []),
        skills_to_improve=result.get("skills_to_improve", []),
        missing_skills=result.get("missing_skills", []),
        learning_priorities=result.get("learning_priorities", []),
        suggested_projects=result.get("suggested_projects", []),
        limitations_note=result.get("limitations_note", "AI-assisted comparison for guidance only."),
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis
