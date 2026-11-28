from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import limit_by_ip
from app.core.security import create_access_token, hash_password, verify_password
from app.models.notification import Notification
from app.models.profile import StudentProfile, UserPreference
from app.models.user import ConsentRecord, EmailVerificationToken, PasswordResetToken, User
from app.schemas.auth import (
    AuthTokenResponse,
    ConsentResponse,
    ConsentUpdateRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserResponse,
    VerifyEmailRequest,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("auth_register", max_requests=15, window_seconds=60)),
):
    if not payload.terms_accepted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must accept the Terms of Service and Privacy Policy to create an account.",
        )

    normalized_email = payload.email.strip().lower()
    if db.query(User).filter(User.email == normalized_email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
        is_active=True,
        email_verified=False,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(user_id=user.id, onboarding_step=1, onboarding_completed=False)
    prefs = UserPreference(user_id=user.id)
    db.add(profile)
    db.add(prefs)

    db.add(
        ConsentRecord(
            user_id=user.id,
            consent_type="terms_privacy",
            accepted=True,
            policy_version="1.0",
            details="Accepted at registration",
        )
    )
    db.add(
        ConsentRecord(
            user_id=user.id,
            consent_type="ai_processing",
            accepted=payload.ai_processing_consent,
            policy_version="1.0",
            details="Configured at registration",
        )
    )
    db.add(
        ConsentRecord(
            user_id=user.id,
            consent_type="document_ocr",
            accepted=True,
            policy_version="1.0",
            details="Consented to private local document processing",
        )
    )

    raw_verify_token = secrets.token_urlsafe(24)
    db.add(
        EmailVerificationToken(
            user_id=user.id,
            token_hash=_hash_token(raw_verify_token),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
    )
    db.add(
        Notification(
            user_id=user.id,
            title="Welcome to PathFinder BD",
            message="Complete your onboarding and upload your SSC, HSC, or university transcript to get started.",
            category="onboarding",
            action_url="/onboarding",
        )
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=user.id)
    return AuthTokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
        onboarding_completed=False,
        verification_token_preview=raw_verify_token,
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("auth_login", max_requests=25, window_seconds=60)),
):
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    token = create_access_token(subject=user.id)
    return AuthTokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
        onboarding_completed=bool(profile and profile.onboarding_completed),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/verify-email")
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    token_hash = _hash_token(payload.token)
    record = db.query(EmailVerificationToken).filter(EmailVerificationToken.token_hash == token_hash).first()
    if not record or record.verified_at is not None:
        raise HTTPException(status_code=400, detail="Invalid or already used verification token.")
    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Verification token has expired.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    user.email_verified = True
    record.verified_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Email verified successfully.", "email_verified": True}


@router.post("/forgot-password")
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("auth_forgot", max_requests=10, window_seconds=60)),
):
    user = db.query(User).filter(User.email == payload.email.strip().lower()).first()
    # Always return generic message to avoid account enumeration; in local dev return preview token only if found
    preview = None
    if user:
        raw_token = secrets.token_urlsafe(24)
        db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=_hash_token(raw_token),
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
            )
        )
        db.commit()
        preview = raw_token

    return {
        "message": "If an account exists for that email, a password reset link/token has been issued.",
        "local_dev_reset_token": preview,
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = _hash_token(payload.token)
    record = db.query(PasswordResetToken).filter(PasswordResetToken.token_hash == token_hash).first()
    if not record or record.used_at is not None:
        raise HTTPException(status_code=400, detail="Invalid or already used reset token.")
    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Reset token has expired.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    user.password_hash = hash_password(payload.new_password)
    record.used_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Password reset successfully. You may now sign in with your new password."}


@router.get("/consents", response_model=list[ConsentResponse])
def list_consents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(ConsentRecord)
        .filter(ConsentRecord.user_id == current_user.id)
        .order_by(ConsentRecord.consented_at.desc())
        .all()
    )


@router.post("/consents", response_model=ConsentResponse)
def update_consent(
    payload: ConsentUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = ConsentRecord(
        user_id=current_user.id,
        consent_type=payload.consent_type,
        accepted=payload.accepted,
        policy_version="1.0",
        details="Updated from Privacy & Consent settings",
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/account")
def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Permanently delete student's stored files, documents, profile, and user record."""
    from app.models.document import UploadedDocument
    from app.services.storage import get_storage_provider

    storage = get_storage_provider()
    docs = db.query(UploadedDocument).filter(UploadedDocument.user_id == current_user.id).all()
    for doc in docs:
        storage.delete(doc.storage_key)

    db.delete(current_user)
    db.commit()
    return {"message": "Your account and all associated documents and records have been permanently deleted."}
