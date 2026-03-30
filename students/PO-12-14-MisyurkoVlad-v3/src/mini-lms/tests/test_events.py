from datetime import timedelta

from src.domain.events.submission_events import (
    SubmissionCreatedEvent,
    SubmissionSubmittedEvent,
)
from src.domain.models.submission import Submission
from src.domain.value_objects.file_reference import FileReference


def test_submission_registers_created_event_on_init():
    submission = Submission("sub-001", "assignment-001", "student-001")
    events = submission.pull_events()
    assert len(events) == 1
    assert isinstance(events[0], SubmissionCreatedEvent)


def test_submission_registers_submitted_event():
    submission = Submission(
        "sub-001",
        "assignment-001",
        "student-001",
        FileReference("storage/submissions/file.zip", "file.zip", 2048),
    )
    submission.pull_events()
    submission.submit(submission.created_at + timedelta(minutes=1))
    events = submission.pull_events()
    assert len(events) == 1
    assert isinstance(events[0], SubmissionSubmittedEvent)


def test_pull_events_clears_internal_buffer():
    submission = Submission("sub-001", "assignment-001", "student-001")
    submission.pull_events()

    assert submission.pull_events() == []
