"""Enforce the reviewed SDK surface even without a JavaScript checkout."""

import json
from pathlib import Path

import auv


def test_reviewed_sdk_methods_are_callable() -> None:
    client = auv.Client("/unused.sock")
    objects: dict[str, object] = {
        "AuvClient": client,
        "RunnerClient": client.driver,
        "WindowClient": client.driver.windows.from_target("sample"),
        "ScrollStreamController": auv.ScrollStream,
        "DiscoveredRunner": auv.DiscoveredRunner,
        "DescribedRpcMethod": auv.Method,
        "AuvDaemon": auv.Daemon,
    }
    path = Path(__file__).resolve().parents[1] / "docs" / "sdk-methods.json"
    mapping = json.loads(path.read_text())
    assert objects.keys() == mapping.keys()
    for interface, methods in mapping.items():
        for name, python_path in methods.items():
            member = objects[interface]
            for part in python_path.split("."):
                member = getattr(member, part, None)
            assert callable(member), f"{interface}.{name} -> {python_path}"
