"""Outbound port for submission persistence."""

from abc import ABC, abstractmethod


class SubmissionRepository(ABC):
    """Abstraction for storing and loading submissions."""

    @abstractmethod
    def save(self, submission) -> None:
        """Persists a submission."""

    @abstractmethod
    def find_by_id(self, submission_id: str):
        """Finds submission by id."""

    @abstractmethod
    def find_by_student_id(self, student_id: str):
        """Finds all submissions belonging to a student."""
