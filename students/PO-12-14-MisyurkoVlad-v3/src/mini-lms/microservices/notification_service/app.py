"""FastAPI app for Notification Service."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from fastapi import FastAPI

from microservices.shared.events import SubmissionGraded, SubmissionSubmitted


@dataclass
class NotificationRecord:
    """Stored outbound notification."""

    notification_id: str
    recipient_id: str
    channel: str
    message: str
    created_at: str


class InMemoryNotificationStore:
    """Independent persistence for notification service."""

    def __init__(self) -> None:
        self._items: list[NotificationRecord] = []

    def add(self, recipient_id: str, channel: str, message: str) -> NotificationRecord:
        record = NotificationRecord(
            notification_id=f"notif-{len(self._items) + 1:03d}",
            recipient_id=recipient_id,
            channel=channel,
            message=message,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self._items.append(record)
        return record

    def list_all(self) -> list[NotificationRecord]:
        return list(self._items)


class NotificationProjection:
    """Consumes integration events and builds notification queue."""

    def __init__(self, store: InMemoryNotificationStore) -> None:
        self._store = store

    def on_submission_submitted(self, event: SubmissionSubmitted) -> None:
        self._store.add(
            recipient_id=event.student_id,
            channel="email",
            message=(
                f"Submission {event.submission_id} accepted for "
                f"assignment '{event.assignment_title}'"
            ),
        )

    def on_submission_graded(self, event: SubmissionGraded) -> None:
        self._store.add(
            recipient_id=event.student_id,
            channel="email",
            message=f"Submission {event.submission_id} graded with {event.grade}",
        )


def create_app(store: InMemoryNotificationStore | None = None) -> FastAPI:
    store = store or InMemoryNotificationStore()
    app = FastAPI(title="Notification Service", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "notification-service"}

    @app.get("/notifications")
    def list_notifications():
        return [asdict(item) for item in store.list_all()]

    app.state.notification_store = store
    app.state.notification_projection = NotificationProjection(store)
    return app
