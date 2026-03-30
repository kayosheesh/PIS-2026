"""Inbound port for retrieving submissions."""

from abc import ABC, abstractmethod


class GetSubmissionUseCase(ABC):
    """Primary port for loading submission details."""

    @abstractmethod
    def get_submission(self, submission_id: str):
        """Returns submission by id or None."""
