"""Generate the checked-in Python bindings from an AUV proto checkout."""

import argparse
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = (
    "annotations",
    "daemon",
    "driver",
    "driver/macos",
    "image",
    "runtime",
    "transport/websocket",
)


def module_path(module: str) -> Path:
    spec = find_spec(module)
    if spec is None or spec.origin is None:
        raise RuntimeError(f"Missing {module}. Run with uv run --group codegen.")
    return Path(spec.origin).parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proto", type=Path, help="AUV's proto directory")
    args = parser.parse_args()
    source = args.proto.resolve()
    files = []
    for package in PACKAGES:
        inputs = sorted((source / "auv/api" / package / "v1").glob("*.proto"))
        if not inputs:
            parser.error(f"No v1 schemas found for {package} in {source}")
        files.extend(str(path.relative_to(source)) for path in inputs)

    with TemporaryDirectory() as directory:
        reflection = "auv/api/reflection/v1/reflection.proto"
        schema = Path(directory) / reflection
        schema.parent.mkdir(parents=True)
        schema.write_bytes((source / "grpc/reflection/v1/reflection.proto").read_bytes())
        files.append(reflection)
        options = [
            sys.executable,
            "-m",
            "grpc_tools.protoc",
            f"-I{source}",
            f"-I{directory}",
            f"-I{module_path('grpc_tools') / '_proto'}",
            f"-I{module_path('google.api.annotations_pb2').parents[1]}",
            f"--python_out={directory}",
            f"--pyi_out={directory}",
            f"--grpc_python_out={directory}",
            *files,
        ]
        subprocess.run(options, check=True)
        output = ROOT / "src/auv/api"
        generated = Path(directory) / "auv/api"
        for stale in output.rglob("*_pb2*.py*"):
            if (
                stale.suffix in {".py", ".pyi"}
                and not (generated / stale.relative_to(output)).exists()
            ):
                stale.unlink()
        for path in generated.rglob("*"):
            if path.is_file() and path.suffix in {".py", ".pyi"}:
                target = output / path.relative_to(generated)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())


if __name__ == "__main__":
    main()
