from typing import Any, Dict, List
from sqlalchemy.orm import Session

from app.models.career import Skill, StudentSkill
from app.models.document import VerifiedAcademicRecord
from app.models.notification import AIUsageLog
from app.models.profile import StudentProfile
from app.models.user import ConsentRecord, User


def compute_profile_completion(
    profile: StudentProfile | None,
    verified_count: int,
    skills_count: int,
) -> int:
    if not profile:
        return 0
    checks = [
        bool(profile.current_education_level),
        bool(profile.board_or_institution),
        bool(profile.academic_group_or_subject),
        bool(profile.interests),
        bool(profile.favorite_subjects),
        bool(profile.career_goals or profile.preferred_career_fields),
        verified_count > 0,
        skills_count > 0,
    ]
    return int(round((sum(1 for c in checks if c) / len(checks)) * 100))


def build_verified_student_context(db: Session, user: User) -> Dict[str, Any]:
    """
    Assemble ONLY verified academic records, confirmed profile preferences,
    and tracked skills for AI prompts. Never feeds unverified OCR text directly.
    """
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    verified_records = (
        db.query(VerifiedAcademicRecord)
        .filter(VerifiedAcademicRecord.user_id == user.id)
        .order_by(VerifiedAcademicRecord.passing_year.desc().nullslast())
        .all()
    )
    skill_rows = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.user_id == user.id)
        .all()
    )

    return {
        "profile": {
            "current_education_level": profile.current_education_level if profile else None,
            "board_or_institution": profile.board_or_institution if profile else None,
            "academic_group_or_subject": profile.academic_group_or_subject if profile else None,
            "country": profile.country if profile else "Bangladesh",
            "preferred_language": profile.preferred_language if profile else "English",
            "interests": profile.interests if profile else [],
            "favorite_subjects": profile.favorite_subjects if profile else [],
            "career_goals": profile.career_goals if profile else None,
            "preferred_career_fields": profile.preferred_career_fields if profile else [],
            "preferred_location": profile.preferred_location if profile else None,
            "budget_constraint": profile.budget_constraint if profile else None,
            "weekly_study_hours": profile.weekly_study_hours if profile else None,
            "preferred_learning_style": profile.preferred_learning_style if profile else None,
            "target_career_title": profile.target_career_title if profile else None,
            "projects": profile.projects if profile else [],
            "manual_certifications": profile.manual_certifications if profile else [],
        },
        "verified_academic_records": [
            {
                "document_type": r.document_type,
                "data_source": r.data_source,
                "institution": r.institution,
                "education_level": r.education_level,
                "board": r.board,
                "group_or_subject": r.group_or_subject,
                "examination_name": r.examination_name,
                "passing_year": r.passing_year,
                "gpa_or_cgpa": r.gpa_or_cgpa,
                "gpa_scale": r.gpa_scale,
                "degree_title": r.degree_title,
                "major_or_specialization": r.major_or_specialization,
                "certificate_name": r.certificate_name,
                "issuing_organization": r.issuing_organization,
                "subject_grades": r.subject_grades,
            }
            for r in verified_records
        ],
        "skills": [
            {
                "skill_name": sk.name,
                "category": sk.category,
                "status": ss.status,
                "proficiency_level": ss.proficiency_level,
                "source": ss.source,
            }
            for ss, sk in skill_rows
        ],
    }


def has_consent(db: Session, user_id: str, consent_type: str) -> bool:
    latest = (
        db.query(ConsentRecord)
        .filter(ConsentRecord.user_id == user_id, ConsentRecord.consent_type == consent_type)
        .order_by(ConsentRecord.consented_at.desc())
        .first()
    )
    return bool(latest and latest.accepted)


def log_ai_usage(
    db: Session,
    user_id: str | None,
    task_type: str,
    provider: str,
    usage: Dict[str, Any],
    success: bool = True,
    error_code: str | None = None,
) -> None:
    entry = AIUsageLog(
        user_id=user_id,
        task_type=task_type,
        provider=provider,
        model_name=str(usage.get("model_name") or "unknown"),
        prompt_tokens=usage.get("prompt_tokens"),
        output_tokens=usage.get("output_tokens"),
        success=success,
        error_code=error_code,
        latency_ms=usage.get("latency_ms"),
    )
    db.add(entry)
    db.commit()
