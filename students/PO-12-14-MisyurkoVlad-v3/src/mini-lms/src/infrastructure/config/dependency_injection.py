"""Dependency injection skeleton."""

from src.application.service.submission_service import SubmissionService
from src.infrastructure.adapter.inbound.submission_controller import SubmissionController
from src.infrastructure.adapter.outbound.in_memory_assignment_repository import (
    InMemoryAssignmentRepository,
)
from src.infrastructure.adapter.outbound.in_memory_submission_repository import (
    InMemorySubmissionRepository,
)
from src.infrastructure.adapter.outbound.local_file_storage import LocalFileStorage
from src.infrastructure.adapter.outbound.logging_notification_service import (
    LoggingNotificationService,
)


class DependencyContainer:
    """Connects ports with adapter implementations."""

    def __init__(self) -> None:
        self.assignment_repository = InMemoryAssignmentRepository()
        self.submission_repository = InMemorySubmissionRepository()
        self.file_storage = LocalFileStorage()
        self.notification_service = LoggingNotificationService()

        self.submission_service = SubmissionService(
            submission_repository=self.submission_repository,
            assignment_repository=self.assignment_repository,
            file_storage=self.file_storage,
            notification_service=self.notification_service,
        )
        self.submission_controller = SubmissionController(self.submission_service)

    def get_submission_controller(self) -> SubmissionController:
        """Returns configured inbound adapter."""
        return self.submission_controller
