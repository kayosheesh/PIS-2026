from unittest.mock import Mock

import pytest

from src.application.command.grade_submission_command import GradeSubmissionCommand
from src.application.command.handlers.grade_submission_handler import (
    GradeSubmissionHandler,
)
from src.application.command.handlers.replace_submission_file_handler import (
    ReplaceSubmissionFileHandler,
)
from src.application.command.handlers.submit_solution_handler import SubmitSolutionHandler
from src.application.command.replace_submission_file_command import (
    ReplaceSubmissionFileCommand,
)
from src.application.command.submit_solution_command import SubmitSolutionCommand
from src.domain.models.submission import Submission
from src.domain.value_objects.file_reference import FileReference


def create_submission() -> Submission:
    return Submission(
        "sub-001",
        "assignment-001",
        "student-001",
        FileReference("storage/submissions/file.zip", "file.zip", 1024),
    )


def test_submit_solution_handler_saves_and_publishes_events():
    assignment = Mock()
    assignment.ensure_accepts_submission = Mock()
    assignment_repository = Mock()
    assignment_repository.find_by_id.return_value = assignment
    submission_repository = Mock()
    file_storage = Mock()
    file_storage.save_submission_file.return_value = "storage/submissions/solution.zip"
    notification_service = Mock()
    event_publisher = Mock()

    handler = SubmitSolutionHandler(
        submission_repository=submission_repository,
        assignment_repository=assignment_repository,
        file_storage=file_storage,
        notification_service=notification_service,
        event_publisher=event_publisher,
    )

    submission_id = handler.handle(
        SubmitSolutionCommand("assignment-001", "student-001", "solution.zip")
    )

    assert submission_id == "sub-student-001-assignment-001"
    submission_repository.save.assert_called_once()
    assert event_publisher.publish.call_count == 2
    notification_service.notify_teacher.assert_called_once_with(
        "assignment-001",
        "sub-student-001-assignment-001",
    )


def test_replace_submission_file_handler_updates_draft_and_publishes_event():
    submission = create_submission()
    repository = Mock()
    repository.find_by_id.return_value = submission
    file_storage = Mock()
    file_storage.save_submission_file.return_value = "storage/submissions/new.zip"
    event_publisher = Mock()
    handler = ReplaceSubmissionFileHandler(repository, file_storage, event_publisher)

    handler.handle(ReplaceSubmissionFileCommand("sub-001", "new.zip"))

    assert submission.file_reference.original_name == "new.zip"
    repository.save.assert_called_once_with(submission)
    assert event_publisher.publish.call_count == 2


def test_grade_submission_handler_grades_and_publishes_event():
    submission = create_submission()
    submission.submit(submission.created_at)
    submission.pull_events()
    repository = Mock()
    repository.find_by_id.return_value = submission
    event_publisher = Mock()
    handler = GradeSubmissionHandler(repository, event_publisher)

    handler.handle(GradeSubmissionCommand("sub-001", 95))

    assert submission.grade == 95
    repository.save.assert_called_once_with(submission)
    event_publisher.publish.assert_called_once()


def test_grade_submission_handler_raises_for_unknown_submission():
    repository = Mock()
    repository.find_by_id.return_value = None
    handler = GradeSubmissionHandler(repository, Mock())

    with pytest.raises(ValueError):
        handler.handle(GradeSubmissionCommand("missing", 50))
