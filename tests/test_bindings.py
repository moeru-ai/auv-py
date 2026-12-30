"""Check every generated module, including services outside the high-level API."""

import importlib
from pathlib import Path

import auv


def test_packaged_protocol() -> None:
    package = Path(auv.__file__).parent
    assert (package / "py.typed").is_file()
    bindings = list((package / "api").rglob("*_pb2.py"))
    assert bindings
    for messages in bindings:
        name = ".".join(messages.relative_to(package.parent).with_suffix("").parts)
        assert messages.with_suffix(".pyi").is_file()
        assert importlib.import_module(name).DESCRIPTOR
        importlib.import_module(name + "_grpc")
