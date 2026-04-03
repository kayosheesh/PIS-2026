"""gRPC server exposing Assignment Service."""

from concurrent import futures

import grpc

from microservices.assignment_service.app import InMemoryAssignmentStore
from microservices.grpc.generated import assignment_service_pb2
from microservices.grpc.generated import assignment_service_pb2_grpc


class AssignmentServiceGrpc(
    assignment_service_pb2_grpc.AssignmentServiceServicer
):
    """Maps assignment bounded context into gRPC contract."""

    def __init__(self, store: InMemoryAssignmentStore | None = None) -> None:
        self._store = store or InMemoryAssignmentStore()

    def GetAssignment(self, request, context):
        record = self._store.get(request.assignment_id)
        if record is None:
            return assignment_service_pb2.GetAssignmentResponse(found=False)
        return assignment_service_pb2.GetAssignmentResponse(
            found=True,
            assignment=self._to_proto(record),
        )

    def ListAssignments(self, request, context):
        return assignment_service_pb2.ListAssignmentsResponse(
            assignments=[self._to_proto(item) for item in self._store.list_all()]
        )

    def StreamPublishedAssignments(self, request, context):
        for item in self._store.list_all():
            if item.is_published:
                yield self._to_proto(item)

    def _to_proto(self, record):
        return assignment_service_pb2.Assignment(
            assignment_id=record.assignment_id,
            course_id=record.course_id,
            title=record.title,
            is_published=record.is_published,
        )


def create_server(store: InMemoryAssignmentStore | None = None) -> grpc.Server:
    """Builds a gRPC server instance without starting it."""

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    assignment_service_pb2_grpc.add_AssignmentServiceServicer_to_server(
        AssignmentServiceGrpc(store),
        server,
    )
    return server
