"""Handler for submission-by-id query."""

from src.application.query.dto.submission_dto import SubmissionDto
from src.application.query.get_submission_by_id_query import GetSubmissionByIdQuery


class GetSubmissionByIdHandler:
    """Loads submission from repository and maps it to DTO."""

    def __init__(self, submission_repository) -> None:
        self._submission_repository = submission_repository

    def handle(self, query: GetSubmissionByIdQuery) -> SubmissionDto:
        """Executes query and returns a read model."""
        submission = self._submission_repository.find_by_id(query.submission_id)
        if submission is None:
            raise ValueError("Submission not found")
        return to_dto(submission)


def to_dto(submission) -> SubmissionDto:
    """Maps a domain submission to read DTO."""
    file_reference = submission.file_reference
    return SubmissionDto(
        submission_id=submission.id,
        assignment_id=submission.assignment_id,
        student_id=submission.student_id,
        status=submission.status.value,
        file_name=file_reference.original_name if file_reference else None,
        storage_path=file_reference.storage_path if file_reference else None,
        submitted_at=submission.submitted_at,
        grade=submission.grade,
    )
