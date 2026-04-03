from microservices.assignment_service.app import AssignmentRecord, InMemoryAssignmentStore
from microservices.grpc.client import AssignmentServiceClient
from microservices.grpc.server import create_server


def create_assignment_store() -> InMemoryAssignmentStore:
    store = InMemoryAssignmentStore()
    store.create(
        AssignmentRecord(
            assignment_id="assignment-002",
            course_id="course-002",
            title="Streaming assignment",
            is_published=True,
        )
    )
    store.create(
        AssignmentRecord(
            assignment_id="assignment-003",
            course_id="course-002",
            title="Draft assignment",
            is_published=False,
        )
    )
    return store


def test_grpc_client_calls_unary_methods():
    server = create_server(create_assignment_store())
    port = server.add_insecure_port("127.0.0.1:0")
    server.start()

    client = AssignmentServiceClient(f"127.0.0.1:{port}")

    try:
        assignment = client.get_assignment("assignment-001")
        assignments = client.list_assignments()
    finally:
        client.close()
        server.stop(None)

    assert assignment["title"] == "Upload final solution"
    assert len(assignments) == 3


def test_grpc_server_streams_only_published_assignments():
    server = create_server(create_assignment_store())
    port = server.add_insecure_port("127.0.0.1:0")
    server.start()

    client = AssignmentServiceClient(f"127.0.0.1:{port}")

    try:
        streamed = list(client.stream_published_assignments())
    finally:
        client.close()
        server.stop(None)

    assert {item["assignment_id"] for item in streamed} == {
        "assignment-001",
        "assignment-002",
    }
