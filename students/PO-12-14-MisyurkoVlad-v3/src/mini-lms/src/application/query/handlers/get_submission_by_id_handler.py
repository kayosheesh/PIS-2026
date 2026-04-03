"""Handler for submission-by-id query."""

from src.application.query.get_submission_by_id_query import GetSubmissionByIdQuery


class GetSubmissionByIdHandler:
    """Loads denormalized submission view from read repository."""

    def __init__(self, submission_read_repository) -> None:
        self._submission_read_repository = submission_read_repository

    def handle(self, query: GetSubmissionByIdQuery):
        """Executes query and returns a read model."""
        submission_view = self._submission_read_repository.get_by_id(query.submission_id)
        if submission_view is None:
            raise ValueError("Submission not found")
        return submission_view
