"""File reference value object."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FileReference:
    """Immutable file metadata for a submission."""

    storage_path: str
    original_name: str
    size_bytes: int

    def __post_init__(self) -> None:
        if not self.storage_path:
            raise ValueError("Storage path cannot be empty")
        if not self.original_name:
            raise ValueError("Original file name cannot be empty")
        if self.size_bytes <= 0:
            raise ValueError("File size must be positive")
