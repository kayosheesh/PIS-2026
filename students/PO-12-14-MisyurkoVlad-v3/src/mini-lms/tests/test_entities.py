from datetime import datetime

import pytest

from src.domain.entities.assignment import Assignment
from src.domain.entities.course import Course
from src.domain.entities.student import Student
from src.domain.exceptions.domain_exceptions import (
    AssignmentStateError,
    CourseStateError,
    StudentEnrollmentError,
)
from src.domain.value_objects.file_reference import FileReference
from src.domain.value_objects.deadline import Deadline
from src.domain.value_objects.student_email import StudentEmail


def test_course_equality_depends_only_on_id():
    left = Course("course-001", "Math")
    right = Course("course-001", "Physics")
    assert left == right


def test_student_can_enroll_into_course():
    student = Student("student-001", "Vlad Misyurko", StudentEmail("vlad@example.com"))
    student.enroll("course-001")
    assert student.is_enrolled_in("course-001") is True


def test_student_cannot_enroll_twice_into_same_course():
    student = Student("student-001", "Vlad Misyurko", StudentEmail("vlad@example.com"))
    student.enroll("course-001")

    with pytest.raises(StudentEnrollmentError):
        student.enroll("course-001")


def test_assignment_publish_changes_state():
    assignment = Assignment(
        "assignment-001",
        "course-001",
        "Final task",
        Deadline(datetime(2026, 4, 30, 23, 59, 59)),
    )
    assignment.publish()
    assert assignment.is_published is True


def test_assignment_rejects_submission_when_deadline_expired():
    assignment = Assignment(
        "assignment-001",
        "course-001",
        "Final task",
        Deadline(datetime(2026, 4, 1, 12, 0, 0)),
    )
    assignment.publish()

    with pytest.raises(AssignmentStateError):
        assignment.ensure_accepts_submission(
            FileReference("storage/file.zip", "file.zip", 1024),
            datetime(2026, 4, 2, 12, 0, 0),
        )


def test_course_cannot_be_published_twice():
    course = Course("course-001", "Math")
    course.publish()

    with pytest.raises(CourseStateError):
        course.publish()
