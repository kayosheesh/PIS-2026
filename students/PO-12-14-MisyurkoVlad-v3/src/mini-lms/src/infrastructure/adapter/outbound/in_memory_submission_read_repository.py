"""In-memory read repository for submission projections."""

from src.application.port.outbound.submission_read_repository import (
    SubmissionReadRepository,
)


class InMemorySubmissionReadRepository(SubmissionReadRepository):
    """Stores denormalized submission views in memory."""

    def __init__(self) -> None:
        self._items = {}

    def save(self, submission_view) -> None:
        self._items[submission_view.submission_id] = submission_view

    def get_by_id(self, submission_id: str):
        return self._items.get(submission_id)

    def list_by_student_id(self, student_id: str):
        items = [
            item for item in self._items.values() if item.student_id == student_id
        ]
        return sorted(items, key=lambda item: item.created_at)
