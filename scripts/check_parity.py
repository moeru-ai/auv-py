"""Compare callable JS SDK interface members with the checked-in Python mapping."""

import argparse
import json
import re
from pathlib import Path

MAPPING = Path(__file__).resolve().parents[1] / "docs" / "sdk-methods.json"
CONTROL = {
    "devices.ensureUserSessionUnlocked": "control.ensure_user_session_unlocked",
    "devices.get": "control.get_device",
    "devices.getUserSession": "control.get_user_session",
    "devices.list": "control.list_devices",
    "devices.listUserSessions": "control.list_user_sessions",
    "health.check": "health",
    "pairing.createToken": "control.create_pairing_token",
    "pairing.pair": "control.pair_device",
    "pairing.revokeCredential": "control.revoke_device_credential",
    "pairing.setEnabled": "control.set_paired_device_enabled",
    "pairing.unpair": "control.unpair_device",
    "runners.create": "control.create_runner",
    "runners.delete": "control.delete_runner",
    "runners.discover": "driver.discover",
    "runners.get": "control.get_runner",
    "runners.getClass": "control.get_runner_class",
    "runners.list": "control.list_runners",
    "runners.listClasses": "control.list_runner_classes",
    "runs.create": "control.create_run",
    "runs.get": "control.get_run",
    "runs.list": "control.list_runs",
    "runs.stop": "control.stop_run",
}


def methods(source: str, interface: str) -> dict[str, str]:
    block = source.split(f"export interface {interface} {{", 1)[1].split("\n}", 1)[0]
    result = {}
    parents: list[str] = []
    for line in block.splitlines():
        member = re.match(r"^( +)(?:readonly )?(\w+): (.+)", line)
        if not member:
            continue
        indent, name, value = member.groups()
        parents = parents[: len(indent) // 2 - 1]
        if value == "{":
            parents.append(name)
        elif value.startswith(("(", "<")) or "=>" in value:
            path = ".".join([*parents, name])
            python = re.sub("[A-Z]", lambda m: "_" + m[0].lower(), path)
            if interface == "AuvClient":
                python = CONTROL.get(path, python)
            if path == "windows.from":
                python = "windows.from_target"
            if interface == "DiscoveredRunner":
                python = {
                    "invokeServerStreamJson": "server_stream",
                    "invokeUnaryJson": "invoke",
                }.get(path, python)
            result[path] = python
    if not result:
        raise ValueError(f"No methods parsed for {interface}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sdk", type=Path, help="Path to js/packages/sdk")
    parser.add_argument("--write", action="store_true", help="Refresh the reviewed method list")
    args = parser.parse_args()
    src = args.sdk / "src/apis/auv"
    targets = {
        "AuvClient": "client",
        "RunnerClient": "driver",
        "WindowClient": "driver",
        "ScrollStreamController": "driver",
        "DiscoveredRunner": "discover",
        "DescribedRpcMethod": "discover",
        "AuvDaemon": "../../node/daemon",
    }
    mapping = {}
    for interface, file in targets.items():
        group = methods((src / f"{file}.ts").read_text(), interface)
        print(interface, len(group))
        mapping[interface] = group
    if args.write:
        MAPPING.write_text(json.dumps(mapping, indent=2) + "\n")
    elif mapping != json.loads(MAPPING.read_text()):
        raise SystemExit("JS method list has changed. Review docs/sdk-methods.json.")


if __name__ == "__main__":
    main()
