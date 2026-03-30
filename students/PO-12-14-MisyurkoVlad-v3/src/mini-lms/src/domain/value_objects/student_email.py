"""Student email value object."""

from dataclasses import dataclass


@dataclass(frozen=True)
class StudentEmail:
    """Immutable email with basic validation."""

    value: str

    def __post_init__(self) -> None:
        if "@" not in self.value or self.value.startswith("@") or self.value.endswith("@"):
            raise ValueError("Email must contain a valid @ separator")
