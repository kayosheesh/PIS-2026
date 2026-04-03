"""Handler for listing submissions of a student."""

from src.application.query.list_submissions_by_student_query import (
    ListSubmissionsByStudentQuery,
)


class ListSubmissionsByStudentHandler:
    """Returns read models for student's submissions."""

    def __init__(self, submission_read_repository) -> None:
        self._submission_read_repository = submission_read_repository

    def handle(self, query: ListSubmissionsByStudentQuery):
        """Executes list query without changing domain state."""
        return self._submission_read_repository.list_by_student_id(query.student_id)
