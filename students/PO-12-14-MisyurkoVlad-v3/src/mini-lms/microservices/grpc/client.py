"""gRPC client for Assignment Service."""

import grpc

from microservices.grpc.generated import assignment_service_pb2
from microservices.grpc.generated import assignment_service_pb2_grpc


class AssignmentServiceClient:
    """Small client wrapper for unary and streaming RPCs."""

    def __init__(self, target: str) -> None:
        self._channel = grpc.insecure_channel(target)
        self._stub = assignment_service_pb2_grpc.AssignmentServiceStub(self._channel)

    def get_assignment(self, assignment_id: str):
        response = self._stub.GetAssignment(
            assignment_service_pb2.GetAssignmentRequest(assignment_id=assignment_id)
        )
        if not response.found:
            return None
        return self._assignment_to_dict(response.assignment)

    def list_assignments(self):
        response = self._stub.ListAssignments(
            assignment_service_pb2.ListAssignmentsRequest()
        )
        return [self._assignment_to_dict(item) for item in response.assignments]

    def stream_published_assignments(self):
        response = self._stub.StreamPublishedAssignments(
            assignment_service_pb2.StreamPublishedAssignmentsRequest()
        )
        for item in response:
            yield self._assignment_to_dict(item)

    def close(self) -> None:
        self._channel.close()

    def _assignment_to_dict(self, assignment):
        return {
            "assignment_id": assignment.assignment_id,
            "course_id": assignment.course_id,
            "title": assignment.title,
            "is_published": assignment.is_published,
        }
