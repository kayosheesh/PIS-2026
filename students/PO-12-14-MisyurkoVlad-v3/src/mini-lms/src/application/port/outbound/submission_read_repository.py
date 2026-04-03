"""Outbound port for denormalized submission read model."""

from abc import ABC, abstractmethod


class SubmissionReadRepository(ABC):
    """Provides optimized access to submission read-side projections."""

    @abstractmethod
    def save(self, submission_view) -> None:
        """Creates or updates a read-model projection."""

    @abstractmethod
    def get_by_id(self, submission_id: str):
        """Returns a single read-model item or None."""

    @abstractmethod
    def list_by_student_id(self, student_id: str):
        """Returns all read-model items for a student."""
