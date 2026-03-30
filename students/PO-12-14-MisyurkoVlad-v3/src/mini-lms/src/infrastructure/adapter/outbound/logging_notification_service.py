"""Notification adapter example."""

from src.application.port.outbound.notification_service import NotificationService


class LoggingNotificationService(NotificationService):
    """Simulates teacher notification via logging."""

    def notify_teacher(self, assignment_id: str, submission_id: str) -> None:
        print(
            f"[Notification] Teacher notified about submission {submission_id} "
            f"for assignment {assignment_id}"
        )
