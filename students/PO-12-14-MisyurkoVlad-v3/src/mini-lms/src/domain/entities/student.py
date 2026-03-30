"""Student entity."""

from src.domain.exceptions.domain_exceptions import StudentEnrollmentError
from src.domain.value_objects.student_email import StudentEmail


class Student:
    """Entity representing a student."""

    MAX_ACTIVE_COURSES = 10

    def __init__(self, student_id: str, full_name: str, email: StudentEmail) -> None:
        if not student_id:
            raise ValueError("Student id cannot be empty")
        if not full_name:
            raise ValueError("Student name cannot be empty")
        self.id = student_id
        self.full_name = full_name
        self.email = email
        self._enrolled_course_ids: set[str] = set()

    def enroll(self, course_id: str) -> None:
        """Enrolls student into a course."""
        if not course_id:
            raise ValueError("Course id cannot be empty")
        if course_id in self._enrolled_course_ids:
            raise StudentEnrollmentError("Student is already enrolled in this course")
        if len(self._enrolled_course_ids) >= self.MAX_ACTIVE_COURSES:
            raise StudentEnrollmentError("Student reached active course limit")
        self._enrolled_course_ids.add(course_id)

    def leave_course(self, course_id: str) -> None:
        """Removes student from enrolled course list."""
        if course_id not in self._enrolled_course_ids:
            raise StudentEnrollmentError("Student is not enrolled in this course")
        self._enrolled_course_ids.remove(course_id)

    def is_enrolled_in(self, course_id: str) -> bool:
        """Returns True if student is enrolled into given course."""
        return course_id in self._enrolled_course_ids

    def __eq__(self, other) -> bool:
        return isinstance(other, Student) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
