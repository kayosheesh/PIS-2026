from datetime import timedelta

import pytest

from src.domain.exceptions.domain_exceptions import SubmissionStateError, SubmissionValidationError
from src.domain.models.submission import Submission
from src.domain.value_objects.file_reference import FileReference
from src.domain.value_objects.submission_status import SubmissionStatus


def create_file_reference() -> FileReference:
    return FileReference("storage/submissions/solution.zip", "solution.zip", 1024)


def create_submit_time(submission: Submission):
    return submission.created_at + timedelta(minutes=1)


def test_submission_cannot_be_sent_without_file():
    submission = Submission("sub-001", "assignment-001", "student-001")

    with pytest.raises(SubmissionValidationError):
        submission.submit(create_submit_time(submission))


def test_submission_changes_status_to_submitted():
    submission = Submission("sub-001", "assignment-001", "student-001", create_file_reference())
    submission.submit(create_submit_time(submission))
    assert submission.status == SubmissionStatus.SUBMITTED


def test_file_cannot_be_replaced_after_grading():
    submission = Submission("sub-001", "assignment-001", "student-001", create_file_reference())
    submission.submit(create_submit_time(submission))
    submission.grade_submission(90)

    with pytest.raises(SubmissionStateError):
        submission.replace_file(create_file_reference())


def test_file_cannot_be_replaced_after_submit():
    submission = Submission("sub-001", "assignment-001", "student-001", create_file_reference())
    submission.submit(create_submit_time(submission))

    with pytest.raises(SubmissionStateError):
        submission.replace_file(create_file_reference())


def test_only_submitted_work_can_be_graded():
    submission = Submission("sub-001", "assignment-001", "student-001", create_file_reference())

    with pytest.raises(SubmissionStateError):
        submission.grade_submission(90)


def test_grade_must_fit_allowed_range():
    submission = Submission("sub-001", "assignment-001", "student-001", create_file_reference())
    submission.submit(create_submit_time(submission))

    with pytest.raises(SubmissionValidationError):
        submission.grade_submission(110)
