from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import limit_by_ip
from app.models.notification import Notification
from app.models.profile import StudentProfile
from app.models.roadmap import CareerRoadmap, LearningResource, RoadmapMilestone
from app.models.user import User
from app.schemas.roadmap import (
    CareerRoadmapResponse,
    CustomMilestoneCreate,
    LearningResourceResponse,
    MilestoneUpdateRequest,
    RoadmapGenerateRequest,
    RoadmapMilestoneResponse,
    RoadmapScheduleAdjustRequest,
    RoadmapSectionRegenerateRequest,
)
from app.services.ai import get_ai_service
from app.services.ai.base import AIConfigurationError, AIProviderError
from app.services.context_builder import build_verified_student_context, has_consent, log_ai_usage

router = APIRouter(prefix="/roadmaps", tags=["Career Roadmaps & Resources"])


def _serialize_roadmap(rm: CareerRoadmap) -> CareerRoadmapResponse:
    total = len(rm.milestones)
    done = sum(1 for m in rm.milestones if m.status == "completed")
    pct = int(round((done / total) * 100)) if total else 0
    return CareerRoadmapResponse(
        id=rm.id,
        career_title=rm.career_title,
        career_slug=rm.career_slug,
        summary=rm.summary,
        weekly_hours_target=rm.weekly_hours_target,
        budget_context=rm.budget_context,
        learning_style=rm.learning_style,
        disclaimer=rm.disclaimer,
        is_active=rm.is_active,
        completion_percentage=pct,
        milestones=[RoadmapMilestoneResponse.model_validate(m) for m in rm.milestones],
        created_at=rm.created_at,
        updated_at=rm.updated_at,
    )


@router.get("/resources", response_model=List[LearningResourceResponse])
def list_learning_resources(
    career_slug: Optional[str] = Query(default=None),
    skill: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    items = db.query(LearningResource).all()
    results = []
    for item in items:
        if career_slug and career_slug not in (item.career_slugs or []):
            continue
        if skill and not any(skill.lower() in s.lower() for s in (item.skill_tags or [])):
            continue
        results.append(item)
    return results


@router.get("", response_model=List[CareerRoadmapResponse])
def list_roadmaps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rms = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.user_id == current_user.id)
        .order_by(CareerRoadmap.created_at.desc())
        .all()
    )
    return [_serialize_roadmap(r) for r in rms]


@router.post("/generate", response_model=CareerRoadmapResponse, status_code=201)
def generate_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("ai_roadmap", max_requests=10, window_seconds=60)),
):
    if not has_consent(db, current_user.id, "ai_processing"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="AI processing consent is required to generate a personalized roadmap.",
        )

    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    weekly_hours = payload.weekly_hours_target or (profile.weekly_study_hours if profile else None)
    budget = payload.budget_context or (profile.budget_constraint if profile else None)
    style = payload.learning_style or (profile.preferred_learning_style if profile else None)

    context = build_verified_student_context(db, current_user)
    ai = get_ai_service()

    try:
        data = ai.generate_roadmap(context, payload.career_title, weekly_hours, budget, style)
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except AIProviderError as exc:
        log_ai_usage(db, current_user.id, "roadmap_generate", ai.provider_name, getattr(ai, "last_usage", {}), False, type(exc).__name__)
        raise HTTPException(status_code=502, detail=str(exc))

    log_ai_usage(db, current_user.id, "roadmap_generate", ai.provider_name, getattr(ai, "last_usage", {}), True)

    # Mark older roadmaps inactive, keep history intact
    db.query(CareerRoadmap).filter(CareerRoadmap.user_id == current_user.id).update({"is_active": False})

    roadmap = CareerRoadmap(
        user_id=current_user.id,
        career_title=payload.career_title,
        career_slug=payload.career_slug,
        summary=data["summary"],
        weekly_hours_target=weekly_hours,
        budget_context=budget,
        learning_style=style,
        disclaimer=data.get("disclaimer") or "Guidance only; does not guarantee admission or employment.",
        is_active=True,
    )
    db.add(roadmap)
    db.flush()

    for idx, m in enumerate(data.get("milestones", []), start=1):
        db.add(
            RoadmapMilestone(
                roadmap_id=roadmap.id,
                order_index=m.get("order_index") or idx,
                stage=m["stage"],
                title=m["title"],
                explanation=m["explanation"],
                why_it_matters=m["why_it_matters"],
                required_skills=m.get("required_skills", []),
                recommended_activities=m.get("recommended_activities", []),
                suggested_resources=m.get("suggested_resources", []),
                estimated_effort=m.get("estimated_effort"),
                prerequisites=m.get("prerequisites", []),
                completion_criteria=m["completion_criteria"],
                status="not_started",
            )
        )

    if profile:
        profile.target_career_title = payload.career_title

    db.add(
        Notification(
            user_id=current_user.id,
            title=f"Roadmap Created: {payload.career_title}",
            message="Your personalized career roadmap is ready. Start with the Foundation stage.",
            category="roadmap",
            action_url="/roadmap",
        )
    )
    db.commit()
    db.refresh(roadmap)
    return _serialize_roadmap(roadmap)


@router.patch("/{roadmap_id}/milestones/{milestone_id}", response_model=RoadmapMilestoneResponse)
def update_milestone(
    roadmap_id: str,
    milestone_id: str,
    payload: MilestoneUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.id == roadmap_id, CareerRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    ms = (
        db.query(RoadmapMilestone)
        .filter(RoadmapMilestone.id == milestone_id, RoadmapMilestone.roadmap_id == rm.id)
        .first()
    )
    if not ms:
        raise HTTPException(status_code=404, detail="Milestone not found.")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(ms, k, v)
    if payload.status == "completed":
        ms.completed_at = datetime.now(timezone.utc)
    elif payload.status in {"not_started", "in_progress"}:
        ms.completed_at = None

    db.commit()
    db.refresh(ms)
    return ms


@router.post("/{roadmap_id}/milestones", response_model=RoadmapMilestoneResponse, status_code=201)
def add_custom_milestone(
    roadmap_id: str,
    payload: CustomMilestoneCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.id == roadmap_id, CareerRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    next_order = (max((m.order_index for m in rm.milestones), default=0)) + 1
    ms = RoadmapMilestone(
        roadmap_id=rm.id,
        order_index=next_order,
        stage=payload.stage,
        title=payload.title,
        explanation=payload.explanation,
        why_it_matters=payload.why_it_matters,
        required_skills=payload.required_skills,
        recommended_activities=payload.recommended_activities,
        suggested_resources=[],
        estimated_effort=payload.estimated_effort,
        prerequisites=payload.prerequisites,
        completion_criteria=payload.completion_criteria,
        status="not_started",
        is_custom=True,
    )
    db.add(ms)
    db.commit()
    db.refresh(ms)
    return ms


@router.post("/{roadmap_id}/regenerate-section", response_model=CareerRoadmapResponse)
def regenerate_roadmap_section(
    roadmap_id: str,
    payload: RoadmapSectionRegenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.id == roadmap_id, CareerRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    if not has_consent(db, current_user.id, "ai_processing"):
        raise HTTPException(status_code=403, detail="AI processing consent is required.")

    context = build_verified_student_context(db, current_user)
    ai = get_ai_service()

    try:
        new_items = ai.regenerate_roadmap_section(context, rm.career_title, payload.stage, payload.adjustment_notes)
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    # Replace non-completed milestones in the selected stage
    for existing in list(rm.milestones):
        if existing.stage.lower() == payload.stage.lower() and existing.status != "completed":
            db.delete(existing)
    db.flush()

    base_idx = max((m.order_index for m in rm.milestones), default=0) + 1
    for offset, item in enumerate(new_items):
        db.add(
            RoadmapMilestone(
                roadmap_id=rm.id,
                order_index=base_idx + offset,
                stage=item.get("stage") or payload.stage,
                title=item["title"],
                explanation=item["explanation"],
                why_it_matters=item["why_it_matters"],
                required_skills=item.get("required_skills", []),
                recommended_activities=item.get("recommended_activities", []),
                suggested_resources=item.get("suggested_resources", []),
                estimated_effort=item.get("estimated_effort"),
                prerequisites=item.get("prerequisites", []),
                completion_criteria=item["completion_criteria"],
                status="not_started",
            )
        )
    db.commit()
    db.refresh(rm)
    return _serialize_roadmap(rm)


@router.patch("/{roadmap_id}/schedule", response_model=CareerRoadmapResponse)
def adjust_schedule(
    roadmap_id: str,
    payload: RoadmapScheduleAdjustRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.id == roadmap_id, CareerRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    rm.weekly_hours_target = payload.weekly_hours_target
    if payload.budget_context is not None:
        rm.budget_context = payload.budget_context
    if payload.learning_style is not None:
        rm.learning_style = payload.learning_style

    db.commit()
    db.refresh(rm)
    return _serialize_roadmap(rm)
