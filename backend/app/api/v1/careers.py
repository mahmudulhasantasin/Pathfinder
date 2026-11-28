from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import limit_by_ip
from app.models.career import CareerCategory, CareerProfile, CareerRecommendation, SavedCareer
from app.models.notification import Notification
from app.models.profile import StudentProfile
from app.models.user import User
from app.schemas.career import (
    CareerCategoryResponse,
    CareerProfileResponse,
    CareerRecommendationResponse,
    RecommendationGenerateRequest,
    SavedCareerRequest,
)
from app.services.ai import get_ai_service
from app.services.ai.base import AIConfigurationError, AIProviderError
from app.services.context_builder import build_verified_student_context, has_consent, log_ai_usage

router = APIRouter(prefix="/careers", tags=["Careers & Recommendations"])


def _serialize_career(c: CareerProfile, saved_slugs: set[str], cat_map: dict[str, CareerCategory]) -> CareerProfileResponse:
    cat = cat_map.get(c.category_id) if c.category_id else None
    return CareerProfileResponse(
        id=c.id,
        slug=c.slug,
        title=c.title,
        category_slug=cat.slug if cat else None,
        category_name=cat.name if cat else None,
        pathway_type=c.pathway_type,
        summary=c.summary,
        typical_responsibilities=c.typical_responsibilities or [],
        education_levels=c.education_levels or [],
        required_qualifications=c.required_qualifications or [],
        bangladesh_pathways=c.bangladesh_pathways or [],
        international_pathways=c.international_pathways or [],
        core_skills=c.core_skills or [],
        recommended_projects=c.recommended_projects or [],
        relevant_certifications=c.relevant_certifications or [],
        career_progression=c.career_progression or [],
        challenges_and_considerations=c.challenges_and_considerations or [],
        interest_tags=c.interest_tags or [],
        data_notice=c.data_notice,
        is_saved=c.slug in saved_slugs,
    )


@router.get("/categories", response_model=List[CareerCategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return db.query(CareerCategory).order_by(CareerCategory.display_order).all()


@router.get("", response_model=List[CareerProfileResponse])
def browse_careers(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    education_level: Optional[str] = Query(default=None),
    interest: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cats = db.query(CareerCategory).all()
    cat_map = {c.id: c for c in cats}
    cat_by_slug = {c.slug: c for c in cats}

    query = db.query(CareerProfile)
    if category and category in cat_by_slug:
        query = query.filter(CareerProfile.category_id == cat_by_slug[category].id)

    items = query.order_by(CareerProfile.title).all()
    saved_slugs = {
        s.career_slug for s in db.query(SavedCareer).filter(SavedCareer.user_id == current_user.id).all()
    }

    filtered = []
    for item in items:
        if q:
            ql = q.lower()
            hay = f"{item.title} {item.summary} {' '.join(item.core_skills or [])}".lower()
            if ql not in hay:
                continue
        if education_level:
            if not any(education_level.lower() in lvl.lower() for lvl in (item.education_levels or [])):
                continue
        if interest:
            if not any(interest.lower() in tag.lower() for tag in (item.interest_tags or [])):
                continue
        filtered.append(_serialize_career(item, saved_slugs, cat_map))

    return filtered


@router.get("/compare", response_model=List[CareerProfileResponse])
def compare_careers(
    slugs: str = Query(..., description="Comma-separated career slugs to compare"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    slug_list = [s.strip() for s in slugs.split(",") if s.strip()][:4]
    if len(slug_list) < 2:
        raise HTTPException(status_code=400, detail="Select at least 2 careers to compare.")
    cats = {c.id: c for c in db.query(CareerCategory).all()}
    saved_slugs = {
        s.career_slug for s in db.query(SavedCareer).filter(SavedCareer.user_id == current_user.id).all()
    }
    rows = db.query(CareerProfile).filter(CareerProfile.slug.in_(slug_list)).all()
    return [_serialize_career(r, saved_slugs, cats) for r in rows]


@router.get("/saved", response_model=List[CareerProfileResponse])
def list_saved_careers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved = db.query(SavedCareer).filter(SavedCareer.user_id == current_user.id).all()
    saved_slugs = {s.career_slug for s in saved}
    cats = {c.id: c for c in db.query(CareerCategory).all()}
    profiles = db.query(CareerProfile).filter(CareerProfile.slug.in_(list(saved_slugs))).all() if saved_slugs else []
    return [_serialize_career(p, saved_slugs, cats) for p in profiles]


@router.post("/saved", status_code=201)
def save_career(
    payload: SavedCareerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(SavedCareer)
        .filter(SavedCareer.user_id == current_user.id, SavedCareer.career_slug == payload.career_slug)
        .first()
    )
    if existing:
        return {"message": "Career already saved.", "career_slug": payload.career_slug}

    catalog_entry = db.query(CareerProfile).filter(CareerProfile.slug == payload.career_slug).first()
    db.add(
        SavedCareer(
            user_id=current_user.id,
            career_profile_id=catalog_entry.id if catalog_entry else None,
            career_slug=payload.career_slug,
            career_title=payload.career_title,
            notes=payload.notes,
        )
    )
    db.commit()
    return {"message": "Career saved to favorites.", "career_slug": payload.career_slug}


@router.delete("/saved/{career_slug}")
def unsave_career(
    career_slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(SavedCareer)
        .filter(SavedCareer.user_id == current_user.id, SavedCareer.career_slug == career_slug)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
    return {"message": "Removed from saved careers."}


@router.get("/recommendations", response_model=List[CareerRecommendationResponse])
def list_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.user_id == current_user.id)
        .order_by(CareerRecommendation.created_at.desc())
        .limit(20)
        .all()
    )


@router.post("/recommendations/generate", response_model=List[CareerRecommendationResponse], status_code=201)
def generate_recommendations(
    payload: RecommendationGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("ai_recommendations", max_requests=10, window_seconds=60)),
):
    if not has_consent(db, current_user.id, "ai_processing"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="AI processing consent is currently disabled. Enable it in Profile & Privacy Settings to run Gemini career analysis.",
        )

    context = build_verified_student_context(db, current_user)
    ai = get_ai_service()

    try:
        results = ai.generate_career_recommendations(
            context=context,
            refinement_notes=payload.refinement_notes,
            focus_pathway_types=payload.focus_pathway_types,
        )
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except AIProviderError as exc:
        log_ai_usage(db, current_user.id, "career_recommendations", ai.provider_name, getattr(ai, "last_usage", {}), False, type(exc).__name__)
        raise HTTPException(status_code=502, detail=str(exc))

    usage = getattr(ai, "last_usage", {})
    log_ai_usage(db, current_user.id, "career_recommendations", ai.provider_name, usage, True)

    batch_id = str(uuid.uuid4())
    created: List[CareerRecommendation] = []
    for item in results:
        rec = CareerRecommendation(
            user_id=current_user.id,
            batch_id=batch_id,
            career_slug=item.get("career_slug"),
            career_title=item["career_title"],
            career_category=item.get("career_category", "General"),
            pathway_type=item.get("pathway_type", "technical"),
            why_suitable=item["why_suitable"],
            relevant_qualifications=item.get("relevant_qualifications", []),
            relevant_strengths=item.get("relevant_strengths", []),
            required_skills=item.get("required_skills", []),
            missing_skills=item.get("missing_skills", []),
            recommended_next_steps=item.get("recommended_next_steps", []),
            alternative_paths=item.get("alternative_paths", []),
            evidence_level=item.get("evidence_level", "moderate"),
            limitations_and_requirements=item.get("limitations_and_requirements", []),
            follow_up_questions=item.get("follow_up_questions", []),
            ai_provider=ai.provider_name,
            model_used=usage.get("model_name"),
        )
        db.add(rec)
        created.append(rec)

    db.add(
        Notification(
            user_id=current_user.id,
            title="New Career Recommendations Ready",
            message=f"Generated {len(created)} personalized career pathways based on your verified profile.",
            category="career",
            action_url="/recommendations",
        )
    )
    db.commit()
    for c in created:
        db.refresh(c)
    return created


@router.post("/recommendations/{recommendation_id}/select-goal")
def select_career_goal(
    recommendation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.id == recommendation_id, CareerRecommendation.user_id == current_user.id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found.")

    db.query(CareerRecommendation).filter(CareerRecommendation.user_id == current_user.id).update(
        {"is_selected_goal": False}
    )
    rec.is_selected_goal = True

    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if profile:
        profile.target_career_title = rec.career_title
    db.commit()
    return {"message": f"Target career goal updated to '{rec.career_title}'.", "target_career_title": rec.career_title}


@router.get("/{slug}", response_model=CareerProfileResponse)
def get_career_detail(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    career = db.query(CareerProfile).filter(CareerProfile.slug == slug).first()
    if not career:
        raise HTTPException(status_code=404, detail="Career profile not found.")
    cats = {c.id: c for c in db.query(CareerCategory).all()}
    saved_slugs = {
        s.career_slug for s in db.query(SavedCareer).filter(SavedCareer.user_id == current_user.id).all()
    }
    return _serialize_career(career, saved_slugs, cats)
