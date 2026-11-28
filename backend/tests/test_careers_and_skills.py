from app.core.config import get_settings
from tests.conftest import register_and_login


def test_career_catalog_recommendations_and_skill_gap(client):
    auth = register_and_login(client, "career@example.com", "Nadia")

    # Browse catalog & compare
    cat_list = client.get("/api/v1/careers", headers=auth["headers"])
    assert cat_list.status_code == 200
    assert len(cat_list.json()) >= 5

    comp = client.get(
        "/api/v1/careers/compare?slugs=software-engineer,data-analyst",
        headers=auth["headers"],
    )
    assert comp.status_code == 200
    assert len(comp.json()) == 2

    # Save career
    save = client.post(
        "/api/v1/careers/saved",
        headers=auth["headers"],
        json={"career_slug": "software-engineer", "career_title": "Software Engineer"},
    )
    assert save.status_code == 201

    # Add skill & update status
    sk = client.post(
        "/api/v1/skills",
        headers=auth["headers"],
        json={"skill_name": "Python", "status": "learning", "proficiency_level": "beginner"},
    )
    assert sk.status_code == 201
    sk_id = sk.json()["id"]

    upd_sk = client.patch(
        f"/api/v1/skills/{sk_id}",
        headers=auth["headers"],
        json={"status": "practiced", "proficiency_level": "intermediate"},
    )
    assert upd_sk.status_code == 200
    assert upd_sk.json()["status"] == "practiced"

    # Generate AI recommendations (mock provider)
    recs = client.post(
        "/api/v1/careers/recommendations/generate",
        headers=auth["headers"],
        json={"refinement_notes": "Interested in building real software products"},
    )
    assert recs.status_code == 201, recs.text
    rec_list = recs.json()
    assert len(rec_list) >= 2

    # Select goal
    goal = client.post(
        f"/api/v1/careers/recommendations/{rec_list[0]['id']}/select-goal",
        headers=auth["headers"],
    )
    assert goal.status_code == 200

    # Run skill gap analysis
    gap = client.post(
        "/api/v1/skills/gap-analyses",
        headers=auth["headers"],
        json={"career_title": "Software Engineer", "career_slug": "software-engineer"},
    )
    assert gap.status_code == 201
    assert len(gap.json()["existing_relevant_skills"]) >= 1


def test_missing_gemini_key_returns_clear_503(client, monkeypatch):
    auth = register_and_login(client, "nokey@example.com", "Tester")
    settings = get_settings()
    monkeypatch.setattr(settings, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")

    resp = client.post(
        "/api/v1/careers/recommendations/generate",
        headers=auth["headers"],
        json={},
    )
    assert resp.status_code == 503
    assert "GEMINI_API_KEY" in resp.json()["detail"]
