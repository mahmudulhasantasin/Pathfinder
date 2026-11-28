from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    password_confirmation: str = Field(min_length=8, max_length=128)
    terms_accepted: bool
    ai_processing_consent: bool = True

    @field_validator("password_confirmation")
    @classmethod
    def passwords_match(cls, v: str, info):
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Password and confirmation do not match")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=10)
    new_password: str = Field(min_length=8, max_length=128)
    password_confirmation: str = Field(min_length=8, max_length=128)

    @field_validator("password_confirmation")
    @classmethod
    def passwords_match(cls, v: str, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("Password and confirmation do not match")
        return v


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=10)


class ConsentUpdateRequest(BaseModel):
    consent_type: str = Field(pattern="^(terms_privacy|ai_processing|document_ocr)$")
    accepted: bool


class ConsentResponse(BaseModel):
    id: str
    consent_type: str
    accepted: bool
    policy_version: str
    consented_at: datetime

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    is_active: bool
    email_verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    onboarding_completed: bool
    verification_token_preview: Optional[str] = None
