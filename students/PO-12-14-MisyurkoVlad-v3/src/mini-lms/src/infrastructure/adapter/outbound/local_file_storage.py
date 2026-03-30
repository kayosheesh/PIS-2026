"""Local file storage adapter example."""

from src.application.port.outbound.file_storage import FileStorage


class LocalFileStorage(FileStorage):
    """Simulates saving a file to local storage."""

    def save_submission_file(self, file_name: str) -> str:
        return f"storage/submissions/{file_name}"
