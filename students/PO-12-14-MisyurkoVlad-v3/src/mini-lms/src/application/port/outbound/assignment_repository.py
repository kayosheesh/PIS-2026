"""Outbound port for assignments."""

from abc import ABC, abstractmethod


class AssignmentRepository(ABC):
    """Abstraction for loading assignments."""

    @abstractmethod
    def find_by_id(self, assignment_id: str):
        """Finds assignment by id."""
