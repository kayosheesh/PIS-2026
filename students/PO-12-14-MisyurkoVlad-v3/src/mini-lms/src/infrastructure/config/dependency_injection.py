"""Dependency injection helpers for Mini-LMS."""

import os
from datetime import datetime

from sqlalchemy.orm import Session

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
from src.domain.value_objects.deadline import Deadline
from src.infrastructure.adapter.outbound.in_memory_assignment_repository import (
    InMemoryAssignmentRepository,
)
from src.infrastructure.adapter.outbound.in_memory_submission_read_repository import (
    InMemorySubmissionReadRepository,
)
from src.infrastructure.adapter.outbound.in_memory_submission_repository import (
    InMemorySubmissionRepository,
)
from src.infrastructure.adapter.outbound.composite_event_publisher import (
    CompositeEventPublisher,
)
from src.infrastructure.adapter.outbound.local_file_storage import LocalFileStorage
from src.infrastructure.adapter.outbound.logging_event_publisher import (
    LoggingEventPublisher,
)
from src.infrastructure.adapter.outbound.logging_notification_service import (
    LoggingNotificationService,
)
from src.infrastructure.adapter.outbound.projection_event_publisher import (
    ProjectionEventPublisher,
)
from src.infrastructure.adapter.outbound.sqlalchemy_assignment_repository import (
    SqlAlchemyAssignmentRepository,
)
from src.infrastructure.adapter.outbound.sqlalchemy_submission_read_repository import (
    SqlAlchemySubmissionReadRepository,
)
from src.infrastructure.adapter.outbound.sqlalchemy_submission_repository import (
    SqlAlchemySubmissionRepository,
)
from src.infrastructure.config.database import SessionLocal, engine
from src.infrastructure.cqrs.projection.submission_projection import (
    InMemorySubmissionProjection,
    SqlAlchemySubmissionProjection,
)
from src.infrastructure.orm.models import AssignmentOrm, Base


def init_database() -> None:
    """Initializes database schema and default seed data."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        exists = (
            session.query(AssignmentOrm)
            .filter(AssignmentOrm.assignment_id == "assignment-001")
            .one_or_none()
        )
        if exists is None:
            session.add(
                AssignmentOrm(
                    assignment_id="assignment-001",
                    course_id="course-001",
                    title="Upload final solution",
                    due_at=Deadline(datetime(2026, 4, 30, 23, 59, 59)).due_at,
                    max_file_size_bytes=10_000_000,
                    is_published=True,
                )
            )
            session.commit()
    finally:
        session.close()


def build_submission_service(session: Session | None = None) -> SubmissionService:
    """Builds submission service with either DB or in-memory adapters."""
    mode = os.getenv("MINI_LMS_MODE", "db")
    file_storage = LocalFileStorage()
    notification_service = LoggingNotificationService()
    logging_event_publisher = LoggingEventPublisher()

    if mode == "memory":
        assignment_repository = InMemoryAssignmentRepository()
        submission_repository = InMemorySubmissionRepository()
        submission_read_repository = InMemorySubmissionReadRepository()
        projection = InMemorySubmissionProjection(
            assignment_repository=assignment_repository,
            submission_repository=submission_repository,
            read_repository=submission_read_repository,
        )
    else:
        init_database()
        active_session = session or SessionLocal()
        assignment_repository = SqlAlchemyAssignmentRepository(active_session)
        submission_repository = SqlAlchemySubmissionRepository(active_session)
        submission_read_repository = SqlAlchemySubmissionReadRepository(active_session)
        projection = SqlAlchemySubmissionProjection(
            session=active_session,
            read_repository=submission_read_repository,
        )

    event_publisher = CompositeEventPublisher(
        [
            logging_event_publisher,
            ProjectionEventPublisher(projection),
        ]
    )

    submit_solution_handler = SubmitSolutionHandler(
        submission_repository=submission_repository,
        assignment_repository=assignment_repository,
        file_storage=file_storage,
        notification_service=notification_service,
        event_publisher=event_publisher,
    )
    replace_submission_file_handler = ReplaceSubmissionFileHandler(
        submission_repository=submission_repository,
        file_storage=file_storage,
        event_publisher=event_publisher,
    )
    grade_submission_handler = GradeSubmissionHandler(
        submission_repository=submission_repository,
        event_publisher=event_publisher,
    )
    get_submission_by_id_handler = GetSubmissionByIdHandler(
        submission_read_repository=submission_read_repository,
    )
    list_submissions_by_student_handler = ListSubmissionsByStudentHandler(
        submission_read_repository=submission_read_repository,
    )

    return SubmissionService(
        submit_solution_handler=submit_solution_handler,
        replace_submission_file_handler=replace_submission_file_handler,
        grade_submission_handler=grade_submission_handler,
        get_submission_by_id_handler=get_submission_by_id_handler,
        list_submissions_by_student_handler=list_submissions_by_student_handler,
    )


def get_submission_service():
    """FastAPI dependency for request-scoped submission service."""
    mode = os.getenv("MINI_LMS_MODE", "db")
    if mode == "memory":
        yield build_submission_service()
        return

    session = SessionLocal()
    try:
        yield build_submission_service(session)
    finally:
        session.close()
