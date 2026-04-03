from importlib import reload
from pathlib import Path
import uuid

from fastapi.testclient import TestClient


def build_test_client(monkeypatch):
    db_dir = Path(__file__).resolve().parent / ".tmp_db"
    db_dir.mkdir(exist_ok=True)
    db_path = db_dir / f"{uuid.uuid4().hex}.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("MINI_LMS_MODE", "db")

    import src.infrastructure.config.database as database_module
    import src.infrastructure.config.dependency_injection as di_module
    import src.infrastructure.adapter.inbound.submission_controller as controller_module

    reload(database_module)
    reload(di_module)
    reload(controller_module)

    app = controller_module.create_app()
    return TestClient(app)


def test_submit_and_read_submission_via_api(monkeypatch):
    client = build_test_client(monkeypatch)

    create_response = client.post(
        "/api/submissions",
        json={
            "assignment_id": "assignment-001",
            "student_id": "student-001",
            "file_name": "solution.zip",
        },
    )

    assert create_response.status_code == 201
    submission_id = create_response.json()["submission_id"]

    get_response = client.get(f"/api/submissions/{submission_id}")

    assert get_response.status_code == 200
    assert get_response.json()["submission_id"] == submission_id
    assert get_response.json()["status"] == "SUBMITTED"
    assert get_response.json()["assignment_title"] == "Upload final solution"
    assert get_response.json()["course_id"] == "course-001"


def test_list_student_submissions_via_api(monkeypatch):
    client = build_test_client(monkeypatch)

    for file_name in ("solution-1.zip", "solution-2.zip"):
        response = client.post(
            "/api/submissions",
            json={
                "assignment_id": "assignment-001",
                "student_id": "student-001",
                "file_name": file_name,
            },
        )
        assert response.status_code == 201

    list_response = client.get("/api/students/student-001/submissions")

    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["student_id"] == "student-001"
    assert list_response.json()[0]["assignment_title"] == "Upload final solution"


def test_grade_updates_read_model_via_projection(monkeypatch):
    client = build_test_client(monkeypatch)

    create_response = client.post(
        "/api/submissions",
        json={
            "assignment_id": "assignment-001",
            "student_id": "student-009",
            "file_name": "solution.zip",
        },
    )
    submission_id = create_response.json()["submission_id"]

    grade_response = client.post(
        f"/api/submissions/{submission_id}/grade",
        json={"grade": 88},
    )

    assert grade_response.status_code == 200

    get_response = client.get(f"/api/submissions/{submission_id}")

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "GRADED"
    assert get_response.json()["grade"] == 88
