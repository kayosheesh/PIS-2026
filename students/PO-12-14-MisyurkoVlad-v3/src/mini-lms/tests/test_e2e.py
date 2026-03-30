from tests.test_integration import build_test_client


def test_student_submission_full_flow(monkeypatch):
    client = build_test_client(monkeypatch)

    submit_response = client.post(
        "/api/submissions",
        json={
            "assignment_id": "assignment-001",
            "student_id": "student-001",
            "file_name": "solution-v1.zip",
        },
    )

    assert submit_response.status_code == 201
    submission_id = submit_response.json()["submission_id"]

    grade_response = client.post(
        f"/api/submissions/{submission_id}/grade",
        json={"grade": 96},
    )

    assert grade_response.status_code == 200
    assert grade_response.json() == {"status": "graded"}

    get_response = client.get(f"/api/submissions/{submission_id}")

    assert get_response.status_code == 200
    payload = get_response.json()
    assert payload["submission_id"] == submission_id
    assert payload["assignment_id"] == "assignment-001"
    assert payload["student_id"] == "student-001"
    assert payload["status"] == "GRADED"
    assert payload["file_name"] == "solution-v1.zip"
    assert payload["storage_path"] == "storage/submissions/solution-v1.zip"
    assert payload["grade"] == 96
    assert payload["submitted_at"] is not None

    list_response = client.get("/api/students/student-001/submissions")

    assert list_response.status_code == 200
    payload = list_response.json()
    assert len(payload) == 1
    assert payload[0]["submission_id"] == submission_id
    assert payload[0]["assignment_id"] == "assignment-001"
    assert payload[0]["student_id"] == "student-001"
    assert payload[0]["status"] == "GRADED"
    assert payload[0]["file_name"] == "solution-v1.zip"
    assert payload[0]["storage_path"] == "storage/submissions/solution-v1.zip"
    assert payload[0]["grade"] == 96
    assert payload[0]["submitted_at"] is not None
