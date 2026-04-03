"""Generates Python code from protobuf contracts."""

from pathlib import Path

from grpc_tools import protoc


BASE_DIR = Path(__file__).resolve().parent
PROTO_DIR = BASE_DIR / "proto"
OUTPUT_DIR = BASE_DIR / "generated"


def generate() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result = protoc.main(
        [
            "grpc_tools.protoc",
            f"-I{PROTO_DIR}",
            f"--python_out={OUTPUT_DIR}",
            f"--grpc_python_out={OUTPUT_DIR}",
            str(PROTO_DIR / "assignment_service.proto"),
        ]
    )
    if result == 0:
        grpc_module = OUTPUT_DIR / "assignment_service_pb2_grpc.py"
        grpc_module.write_text(
            grpc_module.read_text(encoding="utf-8").replace(
                "import assignment_service_pb2 as assignment__service__pb2",
                (
                    "from microservices.grpc.generated "
                    "import assignment_service_pb2 as assignment__service__pb2"
                ),
            ),
            encoding="utf-8",
        )
    return result


if __name__ == "__main__":
    raise SystemExit(generate())
