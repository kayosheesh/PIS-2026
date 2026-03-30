"""Outbound port for notifications."""

from abc import ABC, abstractmethod


class NotificationService(ABC):
    """Abstraction for notifying teacher about new submission."""

    @abstractmethod
    def notify_teacher(self, assignment_id: str, submission_id: str) -> None:
        """Sends or schedules a teacher notification."""
