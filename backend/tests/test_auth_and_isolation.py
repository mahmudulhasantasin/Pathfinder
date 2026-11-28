from tests.conftest import register_and_login


def test_registration_login_verify_and_password_reset(client):
    # Terms must be accepted
    bad = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "noterms@example.com",
            "password": "Password123!",
            "password_confirmation": "Password123!",
            "terms_accepted": False,
        },
    )
    assert bad.status_code == 400

    auth = register_and_login(client, "alice@example.com", "Alice")
    assert auth["user"]["email_verified"] is False

    # Verify email
    ver = client.post("/api/v1/auth/verify-email", json={"token": auth["verification_token"]})
    assert ver.status_code == 200
    assert ver.json()["email_verified"] is True

    # Forgot + reset password
    forgot = client.post("/api/v1/auth/forgot-password", json={"email": "alice@example.com"})
    assert forgot.status_code == 200
    reset_token = forgot.json()["local_dev_reset_token"]
    assert reset_token

    reset = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": reset_token,
            "new_password": "NewStrongPassword99!",
            "password_confirmation": "NewStrongPassword99!",
        },
    )
    assert reset.status_code == 200

    # Old password fails, new password succeeds
    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "StrongPassword123!"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "NewStrongPassword99!"},
    )
    assert new_login.status_code == 200


def test_profile_onboarding_and_cross_user_isolation(client):
    alice = register_and_login(client, "alice2@example.com", "Alice")
    bob = register_and_login(client, "bob2@example.com", "Bob")

    # Alice updates profile & adds a manual record
    upd = client.put(
        "/api/v1/profile",
        headers=alice["headers"],
        json={
            "current_education_level": "HSC",
            "board_or_institution": "Dhaka Board",
            "academic_group_or_subject": "Science",
            "interests": ["Software", "Data"],
            "favorite_subjects": ["Higher Mathematics", "ICT"],
            "onboarding_step": 6,
            "onboarding_completed": True,
        },
    )
    assert upd.status_code == 200
    assert upd.json()["onboarding_completed"] is True

    rec = client.post(
        "/api/v1/profile/records",
        headers=alice["headers"],
        json={
            "data_source": "student_entered",
            "document_type": "hsc_certificate",
            "institution": "Notre Dame College",
            "education_level": "HSC",
            "board": "Dhaka",
            "passing_year": 2024,
            "gpa_or_cgpa": "5.00",
            "gpa_scale": "5.00",
        },
    )
    assert rec.status_code == 201
    rec_id = rec.json()["id"]

    # Bob cannot see or delete Alice's records
    bob_list = client.get("/api/v1/profile/records", headers=bob["headers"])
    assert bob_list.status_code == 200
    assert len(bob_list.json()) == 0

    bob_del = client.delete(f"/api/v1/profile/records/{rec_id}", headers=bob["headers"])
    assert bob_del.status_code == 404

    # Alice can delete her own account
    del_acc = client.delete("/api/v1/auth/account", headers=alice["headers"])
    assert del_acc.status_code == 200
    me_after = client.get("/api/v1/auth/me", headers=alice["headers"])
    assert me_after.status_code == 401
