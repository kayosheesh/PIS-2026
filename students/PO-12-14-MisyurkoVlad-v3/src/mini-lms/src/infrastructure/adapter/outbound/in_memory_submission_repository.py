"""In-memory submission repository adapter."""

from src.application.port.outbound.submission_repository import SubmissionRepository


class InMemorySubmissionRepository(SubmissionRepository):
    """Stores submissions in memory for demonstration."""

    def __init__(self) -> None:
        self._submissions = {}

    def save(self, submission) -> None:
        self._submissions[submission.id] = submission

    def find_by_id(self, submission_id: str):
        return self._submissions.get(submission_id)

    def find_by_student_id(self, student_id: str):
        return [
            submission
            for submission in self._submissions.values()
            if submission.student_id == student_id
        ]
