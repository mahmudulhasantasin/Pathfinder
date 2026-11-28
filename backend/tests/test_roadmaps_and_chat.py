from tests.conftest import register_and_login


def test_roadmap_copilot_dashboard_and_export(client):
    auth = register_and_login(client, "roadmap@example.com", "Farhan")

    # Generate roadmap
    rm_resp = client.post(
        "/api/v1/roadmaps/generate",
        headers=auth["headers"],
        json={
            "career_title": "Software Engineer",
            "career_slug": "software-engineer",
            "weekly_hours_target": 12,
            "learning_style": "hands-on",
        },
    )
    assert rm_resp.status_code == 201, rm_resp.text
    rm = rm_resp.json()
    assert len(rm["milestones"]) >= 3
    first_ms_id = rm["milestones"][0]["id"]

    # Complete milestone
    ms_upd = client.patch(
        f"/api/v1/roadmaps/{rm['id']}/milestones/{first_ms_id}",
        headers=auth["headers"],
        json={"status": "completed"},
    )
    assert ms_upd.status_code == 200
    assert ms_upd.json()["status"] == "completed"

    # Add custom milestone
    custom = client.post(
        f"/api/v1/roadmaps/{rm['id']}/milestones",
        headers=auth["headers"],
        json={
            "stage": "Portfolio building",
            "title": "Write Bangladeshi tech community blog post",
            "explanation": "Share project learnings clearly.",
            "completion_criteria": "Published draft article",
        },
    )
    assert custom.status_code == 201

    # Adjust schedule
    sched = client.patch(
        f"/api/v1/roadmaps/{rm['id']}/schedule",
        headers=auth["headers"],
        json={"weekly_hours_target": 15},
    )
    assert sched.status_code == 200
    assert sched.json()["weekly_hours_target"] == 15

    # Chat with Career Copilot
    chat = client.post(
        "/api/v1/chat/send",
        headers=auth["headers"],
        json={"message": "Can I also explore Data Analyst roles?"},
    )
    assert chat.status_code == 200
    conv = chat.json()
    assert len(conv["messages"]) == 2
    assert conv["messages"][1]["structured_metadata"]["suggested_target_career"] == "Data Analyst & BI Specialist"

    # Dashboard reflects real data
    dash = client.get("/api/v1/progress/dashboard", headers=auth["headers"])
    assert dash.status_code == 200
    assert dash.json()["active_roadmap_summary"]["completed_milestones"] == 1

    # Export report (HTML without documents by default)
    rep = client.get("/api/v1/reports/export?format=html", headers=auth["headers"])
    assert rep.status_code == 200
    assert "PathFinder BD" in rep.text
    assert "Uploaded Documents Summary" not in rep.text
