"""Outbound port for file storage."""

from abc import ABC, abstractmethod


class FileStorage(ABC):
    """Abstraction for saving files outside the domain."""

    @abstractmethod
    def save_submission_file(self, file_name: str) -> str:
        """Stores a file and returns storage path."""
