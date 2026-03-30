"""Course domain model."""


class Course:
    """Represents a course in Mini-LMS."""

    def __init__(self, course_id: str, title: str) -> None:
        self.id = course_id
        self.title = title
