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
from src.domain.models.submission import Submission
from src.domain.value_objects.file_reference import FileReference


def create_submission(submission_id: str, assignment_id: str, student_id: str) -> Submission:
    submission = Submission(
        submission_id,
        assignment_id,
        student_id,
        FileReference(
            f"storage/submissions/{submission_id}.zip",
            f"{submission_id}.zip",
            1024,
        ),
    )
    submission.submit(submission.created_at)
    submission.pull_events()
    return submission


class FakeSubmissionRepository:
    def __init__(self, submissions) -> None:
        self._submissions = {submission.id: submission for submission in submissions}

    def find_by_id(self, submission_id: str):
        return self._submissions.get(submission_id)

    def find_by_student_id(self, student_id: str):
        return [
            submission
            for submission in self._submissions.values()
            if submission.student_id == student_id
        ]


def test_get_submission_by_id_handler_returns_dto():
    repository = FakeSubmissionRepository(
        [create_submission("sub-001", "assignment-001", "student-001")]
    )
    handler = GetSubmissionByIdHandler(repository)

    dto = handler.handle(GetSubmissionByIdQuery("sub-001"))

    assert dto.submission_id == "sub-001"
    assert dto.status == "SUBMITTED"
    assert dto.file_name == "sub-001.zip"


def test_list_submissions_by_student_handler_returns_only_student_items():
    repository = FakeSubmissionRepository(
        [
            create_submission("sub-001", "assignment-001", "student-001"),
            create_submission("sub-002", "assignment-002", "student-001"),
            create_submission("sub-003", "assignment-003", "student-002"),
        ]
    )
    handler = ListSubmissionsByStudentHandler(repository)

    dtos = handler.handle(ListSubmissionsByStudentQuery("student-001"))

    assert len(dtos) == 2
    assert all(dto.student_id == "student-001" for dto in dtos)
