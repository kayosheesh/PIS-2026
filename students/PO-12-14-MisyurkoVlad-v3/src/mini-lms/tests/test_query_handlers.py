from datetime import datetime

from src.application.query.dto.submission_dto import SubmissionDto
from src.application.query.get_submission_by_id_query import GetSubmissionByIdQuery
from src.application.query.handlers.get_submission_by_id_handler import (
    GetSubmissionByIdHandler,
)
from src.application.query.handlers.list_submissions_by_student_handler import (
    ListSubmissionsByStudentHandler,
)
from src.application.query.list_submissions_by_student_query import (
    ListSubmissionsByStudentQuery,
)
def create_view(submission_id: str, assignment_id: str, student_id: str) -> SubmissionDto:
    return SubmissionDto(
        submission_id=submission_id,
        assignment_id=assignment_id,
        assignment_title=f"Assignment for {assignment_id}",
        course_id="course-001",
        student_id=student_id,
        status="SUBMITTED",
        file_name=f"{submission_id}.zip",
        storage_path=f"storage/submissions/{submission_id}.zip",
        created_at=datetime(2026, 4, 1, 10, 0, 0),
        submitted_at=datetime(2026, 4, 1, 10, 5, 0),
        grade=None,
    )


class FakeSubmissionReadRepository:
    def __init__(self, submissions) -> None:
        self._submissions = {
            submission.submission_id: submission for submission in submissions
        }

    def get_by_id(self, submission_id: str):
        return self._submissions.get(submission_id)

    def list_by_student_id(self, student_id: str):
        return [
            submission
            for submission in self._submissions.values()
            if submission.student_id == student_id
        ]


def test_get_submission_by_id_handler_returns_dto():
    repository = FakeSubmissionReadRepository(
        [create_view("sub-001", "assignment-001", "student-001")]
    )
    handler = GetSubmissionByIdHandler(repository)

    dto = handler.handle(GetSubmissionByIdQuery("sub-001"))

    assert dto.submission_id == "sub-001"
    assert dto.status == "SUBMITTED"
    assert dto.file_name == "sub-001.zip"
    assert dto.assignment_title == "Assignment for assignment-001"


def test_list_submissions_by_student_handler_returns_only_student_items():
    repository = FakeSubmissionReadRepository(
        [
            create_view("sub-001", "assignment-001", "student-001"),
            create_view("sub-002", "assignment-002", "student-001"),
            create_view("sub-003", "assignment-003", "student-002"),
        ]
    )
    handler = ListSubmissionsByStudentHandler(repository)

    dtos = handler.handle(ListSubmissionsByStudentQuery("student-001"))

    assert len(dtos) == 2
    assert all(dto.student_id == "student-001" for dto in dtos)
