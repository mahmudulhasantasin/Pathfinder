from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.career import Skill, StudentSkill
from app.models.document import VerifiedAcademicRecord
from app.models.profile import StudentProfile, UserPreference
from app.models.user import User
from app.schemas.document import VerifiedAcademicRecordCreate, VerifiedAcademicRecordResponse
from app.schemas.profile import (
    StudentProfileResponse,
    StudentProfileUpdate,
    UserPreferenceResponse,
    UserPreferenceUpdate,
)
from app.services.context_builder import compute_profile_completion

router = APIRouter(prefix="/profile", tags=["Student Profile"])


def _serialize_profile(db: Session, user: User, profile: StudentProfile) -> StudentProfileResponse:
    verified_count = (
        db.query(VerifiedAcademicRecord).filter(VerifiedAcademicRecord.user_id == user.id).count()
    )
    skills_count = db.query(StudentSkill).filter(StudentSkill.user_id == user.id).count()
    return StudentProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=user.full_name,
        email=user.email,
        current_education_level=profile.current_education_level,
        board_or_institution=profile.board_or_institution,
        academic_group_or_subject=profile.academic_group_or_subject,
        country=profile.country,
        preferred_language=profile.preferred_language,
        interests=profile.interests or [],
        favorite_subjects=profile.favorite_subjects or [],
        career_goals=profile.career_goals,
        preferred_career_fields=profile.preferred_career_fields or [],
        preferred_location=profile.preferred_location,
        budget_constraint=profile.budget_constraint,
        weekly_study_hours=profile.weekly_study_hours,
        preferred_learning_style=profile.preferred_learning_style,
        projects=profile.projects or [],
        manual_certifications=profile.manual_certifications or [],
        target_career_title=profile.target_career_title,
        onboarding_step=profile.onboarding_step,
        onboarding_completed=profile.onboarding_completed,
        completion_percentage=compute_profile_completion(profile, verified_count, skills_count),
        updated_at=profile.updated_at,
    )


@router.get("", response_model=StudentProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return _serialize_profile(db, current_user, profile)


@router.put("", response_model=StudentProfileResponse)
def update_profile(
    payload: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    data = payload.model_dump(exclude_unset=True)
    if "full_name" in data and data["full_name"]:
        current_user.full_name = data.pop("full_name").strip()
    else:
        data.pop("full_name", None)

    initial_skills = data.pop("initial_skills", None)
    if "projects" in data and data["projects"] is not None:
        data["projects"] = [p.model_dump() if hasattr(p, "model_dump") else p for p in data["projects"]]
    if "manual_certifications" in data and data["manual_certifications"] is not None:
        data["manual_certifications"] = [
            c.model_dump() if hasattr(c, "model_dump") else c for c in data["manual_certifications"]
        ]

    for field, value in data.items():
        setattr(profile, field, value)

    if initial_skills is not None:
        for raw_skill in initial_skills:
            clean = raw_skill.strip()
            if not clean:
                continue
            slug = clean.lower().replace("&", "and").replace("/", "-").replace(" ", "-")
            skill = db.query(Skill).filter(Skill.slug == slug).first()
            if not skill:
                skill = Skill(name=clean, slug=slug, category="student-added")
                db.add(skill)
                db.flush()
            existing_ss = (
                db.query(StudentSkill)
                .filter(StudentSkill.user_id == current_user.id, StudentSkill.skill_id == skill.id)
                .first()
            )
            if not existing_ss:
                db.add(
                    StudentSkill(
                        user_id=current_user.id,
                        skill_id=skill.id,
                        status="practiced",
                        proficiency_level="intermediate",
                        source="student_entered",
                    )
                )

    db.commit()
    db.refresh(profile)
    return _serialize_profile(db, current_user, profile)


@router.get("/preferences", response_model=UserPreferenceResponse)
def get_preferences(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)
        db.commit()
        db.refresh(prefs)
    return prefs


@router.put("/preferences", response_model=UserPreferenceResponse)
def update_preferences(
    payload: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)
        db.flush()
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(prefs, k, v)
    db.commit()
    db.refresh(prefs)
    return prefs


@router.get("/records", response_model=List[VerifiedAcademicRecordResponse])
def list_verified_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(VerifiedAcademicRecord)
        .filter(VerifiedAcademicRecord.user_id == current_user.id)
        .order_by(VerifiedAcademicRecord.passing_year.desc().nullslast(), VerifiedAcademicRecord.created_at.desc())
        .all()
    )


@router.post("/records", response_model=VerifiedAcademicRecordResponse, status_code=201)
def add_verified_record(
    payload: VerifiedAcademicRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = VerifiedAcademicRecord(
        user_id=current_user.id,
        **payload.model_dump(exclude={"subject_grades"}),
        subject_grades=[s.model_dump() for s in payload.subject_grades],
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.put("/records/{record_id}", response_model=VerifiedAcademicRecordResponse)
def update_verified_record(
    record_id: str,
    payload: VerifiedAcademicRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(VerifiedAcademicRecord)
        .filter(VerifiedAcademicRecord.id == record_id, VerifiedAcademicRecord.user_id == current_user.id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Academic record not found.")

    data = payload.model_dump(exclude={"subject_grades"})
    for k, v in data.items():
        setattr(rec, k, v)
    rec.subject_grades = [s.model_dump() for s in payload.subject_grades]
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/records/{record_id}")
def delete_verified_record(
    record_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(VerifiedAcademicRecord)
        .filter(VerifiedAcademicRecord.id == record_id, VerifiedAcademicRecord.user_id == current_user.id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Academic record not found.")
    db.delete(rec)
    db.commit()
    return {"message": "Academic record removed."}
