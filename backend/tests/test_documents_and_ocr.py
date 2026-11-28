from io import BytesIO
from PIL import Image

from tests.conftest import register_and_login


def _make_png_bytes(width: int = 400, height: int = 300) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", (width, height), color=(240, 244, 248))
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_document_upload_ocr_verification_and_deletion(client):
    alice = register_and_login(client, "docuser@example.com", "Tasin Rahman")
    bob = register_and_login(client, "other@example.com", "Bob")

    # Reject invalid file bytes
    bad = client.post(
        "/api/v1/documents/upload",
        headers=alice["headers"],
        files={"file": ("evil.pdf", b"not-a-real-pdf", "application/pdf")},
    )
    assert bad.status_code == 400

    # Upload valid HSC PNG -> background task runs immediately inside TestClient
    png_bytes = _make_png_bytes()
    up = client.post(
        "/api/v1/documents/upload",
        headers=alice["headers"],
        files={"file": ("hsc_marksheet.png", png_bytes, "image/png")},
        data={"category_hint": "hsc_certificate"},
    )
    assert up.status_code == 201, up.text
    doc_id = up.json()["id"]

    # Duplicate upload rejected
    dup = client.post(
        "/api/v1/documents/upload",
        headers=alice["headers"],
        files={"file": ("hsc_marksheet_copy.png", png_bytes, "image/png")},
    )
    assert dup.status_code == 409

    # Fetch processed document & extracted academic record
    doc_resp = client.get(f"/api/v1/documents/{doc_id}", headers=alice["headers"])
    assert doc_resp.status_code == 200
    doc_data = doc_resp.json()
    assert doc_data["status"] == "needs_review"
    assert doc_data["extracted_record"] is not None
    assert doc_data["extracted_record"]["document_type"] == "hsc_certificate"
    assert doc_data["extracted_record"]["extracted_fields"]["gpa_or_cgpa"]["value"] == "5.00"

    # Cross-user isolation on document file preview & verify
    assert client.get(f"/api/v1/documents/{doc_id}/file", headers=bob["headers"]).status_code == 404
    assert client.get(f"/api/v1/documents/{doc_id}/file", headers=alice["headers"]).status_code == 200

    # Student reviews and confirms corrected record
    verify_resp = client.post(
        f"/api/v1/ocr/documents/{doc_id}/verify",
        headers=alice["headers"],
        json={
            "document_type": "hsc_certificate",
            "student_name": "Tasin Rahman",
            "institution": "Notre Dame College, Dhaka",
            "education_level": "HSC",
            "board": "Dhaka",
            "group_or_subject": "Science",
            "examination_name": "HSC Examination",
            "passing_year": 2024,
            "gpa_or_cgpa": "5.00",
            "gpa_scale": "5.00",
            "subject_grades": [{"subject": "Physics", "grade": "A+", "marks": "92"}],
        },
    )
    assert verify_resp.status_code == 201
    assert verify_resp.json()["data_source"] == "student_confirmed"

    # Document status becomes verified
    doc_after = client.get(f"/api/v1/documents/{doc_id}", headers=alice["headers"]).json()
    assert doc_after["status"] == "verified"

    # Delete document cleanly
    del_resp = client.delete(f"/api/v1/documents/{doc_id}", headers=alice["headers"])
    assert del_resp.status_code == 200
    assert client.get(f"/api/v1/documents/{doc_id}", headers=alice["headers"]).status_code == 404


def test_blurry_document_ocr_failure_handling(client):
    alice = register_and_login(client, "blur@example.com", "Tasin")
    png_bytes = _make_png_bytes(500, 400)
    up = client.post(
        "/api/v1/documents/upload",
        headers=alice["headers"],
        files={"file": ("blurry_scan.png", png_bytes, "image/png")},
    )
    assert up.status_code == 201
    doc_id = up.json()["id"]

    doc_data = client.get(f"/api/v1/documents/{doc_id}", headers=alice["headers"]).json()
    assert doc_data["status"] == "needs_review"
    assert doc_data["error_message"] is not None
    assert "blurry" in doc_data["error_message"].lower()
