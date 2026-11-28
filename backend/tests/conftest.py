import os
from pathlib import Path
import sys
import tempfile

import pytest
from fastapi.testclient import TestClient

# Point tests to an isolated temporary SQLite DB and storage directory
_TEST_DIR = Path(tempfile.mkdtemp(prefix="pathfinder_test_"))
os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = f"sqlite:///{(_TEST_DIR / 'test.db').as_posix()}"
os.environ["DOCUMENT_STORAGE_PATH"] = (_TEST_DIR / "docs").as_posix()
os.environ["AI_PROVIDER"] = "mock"
os.environ["OCR_PROVIDER"] = "mock_ocr"
os.environ["RATE_LIMIT_ENABLED"] = "false"
os.environ["GEMINI_API_KEY"] = ""

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings  # noqa: E402
from app.core.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


get_settings.cache_clear()


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    from app.core.database import SessionLocal
    from app.services.career_catalog import seed_career_catalog

    db = SessionLocal()
    try:
        seed_career_catalog(db)
    finally:
        db.close()
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def register_and_login(client: TestClient, email: str = "student@example.com", name: str = "Tasin Rahman") -> dict:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": "StrongPassword123!",
            "password_confirmation": "StrongPassword123!",
            "terms_accepted": True,
            "ai_processing_consent": True,
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {
        "headers": {"Authorization": f"Bearer {data['access_token']}"},
        "user": data["user"],
        "verification_token": data.get("verification_token_preview"),
    }
