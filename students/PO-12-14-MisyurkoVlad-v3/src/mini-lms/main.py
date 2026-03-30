"""Minimal entry point for lab-02 architecture demo."""

from src.infrastructure.config.dependency_injection import DependencyContainer


def main() -> None:
    """Runs a tiny demo through inbound adapter."""
    container = DependencyContainer()
    controller = container.get_submission_controller()
    created = controller.submit(
        {
            "assignment_id": "assignment-001",
            "student_id": "student-001",
            "file_name": "solution.zip",
        }
    )
    loaded = controller.get_submission(created["submission_id"])
    print(created)
    print(loaded)


if __name__ == "__main__":
    main()
