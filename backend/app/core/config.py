from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]  # backend/


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "PathFinder BD Career Guidance"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "dev-local-secret-change-in-production-min-32-chars"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    DATABASE_URL: str = "sqlite:///./data/career_guidance.db"
    DOCUMENT_STORAGE_PATH: str = "./storage/documents"
    MAX_UPLOAD_SIZE_MB: int = 10
    MAX_PDF_PAGES: int = 15
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # AI Configuration (Gemini)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_JSON_MODEL: str = "gemini-3-flash-preview"
    AI_REQUEST_TIMEOUT_SECONDS: int = 45
    AI_MAX_RETRIES: int = 2
    AI_PROVIDER: str = "gemini"  # gemini | mock

    # OCR Configuration (gemini_vision | local_hybrid | mock_ocr)
    OCR_PROVIDER: str = "local_hybrid"

    # Rate limits
    RATE_LIMIT_ENABLED: bool = True

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def resolved_database_url(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("sqlite:///./"):
            rel = url.replace("sqlite:///./", "", 1)
            abs_path = (BASE_DIR / rel).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{abs_path.as_posix()}"
        return url

    @property
    def resolved_storage_path(self) -> Path:
        path = Path(self.DOCUMENT_STORAGE_PATH)
        if not path.is_absolute():
            path = (BASE_DIR / path).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path

    @field_validator("SECRET_KEY")
    @classmethod
    def ensure_secret_not_empty(cls, v: str) -> str:
        if not v or len(v.strip()) < 16:
            return "dev-local-secret-change-in-production-min-32-chars"
        return v


@lru_cache()
def get_settings() -> Settings:
    return Settings()
