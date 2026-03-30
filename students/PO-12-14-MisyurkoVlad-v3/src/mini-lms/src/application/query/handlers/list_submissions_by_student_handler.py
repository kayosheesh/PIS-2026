"""Handler for listing submissions of a student."""

from src.application.query.handlers.get_submission_by_id_handler import to_dto
from src.application.query.list_submissions_by_student_query import (
    ListSubmissionsByStudentQuery,
)


class ListSubmissionsByStudentHandler:
    """Returns read models for student's submissions."""

    def __init__(self, submission_repository) -> None:
        self._submission_repository = submission_repository

    def handle(self, query: ListSubmissionsByStudentQuery):
        """Executes list query without changing domain state."""
        submissions = self._submission_repository.find_by_student_id(query.student_id)
        return [to_dto(submission) for submission in submissions]
