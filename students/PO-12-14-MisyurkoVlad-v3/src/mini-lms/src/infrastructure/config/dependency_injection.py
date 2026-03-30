"""Dependency injection skeleton."""

from src.application.command.handlers.grade_submission_handler import (
    GradeSubmissionHandler,
)
from src.application.command.handlers.replace_submission_file_handler import (
    ReplaceSubmissionFileHandler,
)
from src.application.command.handlers.submit_solution_handler import (
    SubmitSolutionHandler,
)
from src.application.query.handlers.get_submission_by_id_handler import (
    GetSubmissionByIdHandler,
)
from src.application.query.handlers.list_submissions_by_student_handler import (
    ListSubmissionsByStudentHandler,
)
from src.application.service.submission_service import SubmissionService
from src.infrastructure.adapter.inbound.submission_controller import SubmissionController
from src.infrastructure.adapter.outbound.in_memory_assignment_repository import (
    InMemoryAssignmentRepository,
)
from src.infrastructure.adapter.outbound.logging_event_publisher import (
    LoggingEventPublisher,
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
        self.event_publisher = LoggingEventPublisher()

        self.submit_solution_handler = SubmitSolutionHandler(
            submission_repository=self.submission_repository,
            assignment_repository=self.assignment_repository,
            file_storage=self.file_storage,
            notification_service=self.notification_service,
            event_publisher=self.event_publisher,
        )
        self.replace_submission_file_handler = ReplaceSubmissionFileHandler(
            submission_repository=self.submission_repository,
            file_storage=self.file_storage,
            event_publisher=self.event_publisher,
        )
        self.grade_submission_handler = GradeSubmissionHandler(
            submission_repository=self.submission_repository,
            event_publisher=self.event_publisher,
        )
        self.get_submission_by_id_handler = GetSubmissionByIdHandler(
            submission_repository=self.submission_repository,
        )
        self.list_submissions_by_student_handler = ListSubmissionsByStudentHandler(
            submission_repository=self.submission_repository,
        )

        self.submission_service = SubmissionService(
            submit_solution_handler=self.submit_solution_handler,
            replace_submission_file_handler=self.replace_submission_file_handler,
            grade_submission_handler=self.grade_submission_handler,
            get_submission_by_id_handler=self.get_submission_by_id_handler,
            list_submissions_by_student_handler=self.list_submissions_by_student_handler,
        )
        self.submission_controller = SubmissionController(self.submission_service)

    def get_submission_controller(self) -> SubmissionController:
        """Returns configured inbound adapter."""
        return self.submission_controller
