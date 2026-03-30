"""Assignment domain model."""


class Assignment:
    """Represents a published assignment."""

    def __init__(self, assignment_id: str, course_id: str, title: str, deadline: str) -> None:
        self.id = assignment_id
        self.course_id = course_id
        self.title = title
        self.deadline = deadline

    def is_open(self) -> bool:
        """Simple placeholder for deadline validation."""
        return True
