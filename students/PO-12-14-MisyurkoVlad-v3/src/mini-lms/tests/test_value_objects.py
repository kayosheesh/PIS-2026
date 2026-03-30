from datetime import datetime

import pytest

from src.domain.value_objects.deadline import Deadline
from src.domain.value_objects.file_reference import FileReference
from src.domain.value_objects.student_email import StudentEmail
from src.domain.value_objects.submission_status import SubmissionStatus


def test_student_email_validates_separator():
    with pytest.raises(ValueError):
        StudentEmail("invalid-email")


def test_deadline_detects_expiration():
    deadline = Deadline(datetime(2026, 4, 1, 12, 0, 0))
    assert deadline.is_expired(datetime(2026, 4, 2, 12, 0, 0)) is True


def test_file_reference_requires_positive_size():
    with pytest.raises(ValueError):
        FileReference("storage/file.zip", "file.zip", 0)


def test_value_object_is_immutable():
    email = StudentEmail("vlad@example.com")

    with pytest.raises(Exception):
        email.value = "new@example.com"


def test_submission_status_has_expected_value():
    assert SubmissionStatus.SUBMITTED.value == "SUBMITTED"
