"""Course entity."""

from src.domain.exceptions.domain_exceptions import CourseStateError


class Course:
    """Entity representing a course."""

    def __init__(self, course_id: str, title: str) -> None:
        if not course_id:
            raise ValueError("Course id cannot be empty")
        if not title:
            raise ValueError("Course title cannot be empty")
        self.id = course_id
        self.title = title
        self.is_published = False
        self.is_archived = False

    def publish(self) -> None:
        """Marks course as published."""
        if self.is_archived:
            raise CourseStateError("Archived course cannot be published")
        if self.is_published:
            raise CourseStateError("Course is already published")
        self.is_published = True

    def archive(self) -> None:
        """Archives a published course."""
        if not self.is_published:
            raise CourseStateError("Only published course can be archived")
        self.is_archived = True

    def __eq__(self, other) -> bool:
        return isinstance(other, Course) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
