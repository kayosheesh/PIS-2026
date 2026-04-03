"""gRPC-based adapter for calling Assignment Service."""

from microservices.grpc.client import AssignmentServiceClient


class GrpcAssignmentGateway:
    """Replaces REST lookup with gRPC unary call."""

    def __init__(self, target: str) -> None:
        self._client = AssignmentServiceClient(target)

    def get_assignment(self, assignment_id: str) -> dict | None:
        return self._client.get_assignment(assignment_id)

    def close(self) -> None:
        self._client.close()
