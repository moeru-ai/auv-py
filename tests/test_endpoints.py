"""Discovery and context must preserve explicit placement and avoid profile guesses."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from auv.endpoints import (
    Context,
    DiscoveredEndpoint,
    connect_from_context,
    discover_endpoint,
    discovery_path,
    read_context,
)
from auv.local import start_local


def test_descriptor_precedence(tmp_path: Path) -> None:
    path = tmp_path / "api-server.json"
    env = {"AUV_DISCOVERY_FILE": str(path)}
    assert discovery_path(env) == path
    assert discover_endpoint(env=env) is None
    path.write_text(json.dumps({"endpoint": "unix:///tmp/example socket", "instance_id": "one"}))
    assert discover_endpoint(env=env) == DiscoveredEndpoint("/tmp/example socket", "unix")
    path.write_text("{}")
    with pytest.raises(ValueError, match="instance_id"):
        discover_endpoint(env=env)
    env["AUV_ENDPOINT"] = "http://[::1]:5012/"
    assert discover_endpoint(env=env) == DiscoveredEndpoint("http://[::1]:5012", "grpc")
    assert discover_endpoint("unix:///tmp/other", env=env) == DiscoveredEndpoint(
        "/tmp/other", "unix"
    )


@pytest.mark.parametrize(
    "endpoint",
    [
        "unix://relative",
        "http://a/path",
        "http://u@host",
        "http://host:0",
        "npipe://./pipe/bad/extra",
    ],
)
def test_malformed_endpoint(endpoint: str) -> None:
    with pytest.raises(ValueError):
        discover_endpoint(endpoint)


def test_context_selection() -> None:
    env = {
        "AUV_CONTEXT": json.dumps(
            {
                "device_id": "dev",
                "run_id": "run",
                "daemon_endpoint": "unix:///tmp/socket",
                "extra": "ignored",
            }
        )
    }
    assert read_context(env) == Context(
        device_id="dev", run_id="run", daemon_endpoint="unix:///tmp/socket"
    )
    client = connect_from_context(env=env)
    assert client.device_id == "dev" and client.run_id == "run" and not client.local
    with pytest.raises(ValueError, match="daemon_endpoint"):
        connect_from_context(Context(run_id="run"), env={"AUV_ENDPOINT": "unix:///tmp/socket"})
    with pytest.raises(ValueError, match="config_profile"):
        connect_from_context(Context(config_profile="test"))
    with pytest.raises(ValueError, match="device_id"):
        read_context({"AUV_CONTEXT": '{"device_id": null}'})


async def test_launcher_rejects_invalid_configuration() -> None:
    with pytest.raises(ValueError, match="port"):
        async with start_local(remote_listeners=[("127.0.0.1", 0)]):
            pytest.fail("invalid listener accepted")
    with pytest.raises(ValueError, match="owner"):
        async with start_local(local_auth_methods=["paired-device"]):
            pytest.fail("missing owner accepted")
    with pytest.raises(ValueError, match="conflicts"):
        async with start_local(discovery_file="descriptor", no_register=True):
            pytest.fail("conflicting registration accepted")


@pytest.mark.skipif(not os.getenv("AUV_BINARY"), reason="Set AUV_BINARY for live tests")
async def test_registered_local_daemon(tmp_path: Path) -> None:
    descriptor = tmp_path / "discovery.json"
    with TemporaryDirectory(dir="/tmp") as sockets:
        first = Path(sockets) / "first.sock"
        second = Path(sockets) / "second.sock"
        async with start_local(
            binary=os.environ["AUV_BINARY"],
            store=tmp_path,
            discovery_file=descriptor,
            local_sockets=[first, second],
            local_auth_methods=["os-user"],
            daemon_idle_timeout_seconds=30,
        ) as owner:
            assert owner.local
            with pytest.raises(ValueError, match="explicit Device"):
                await owner.control.create_run(device_ids=["desktop"])
            env = {"AUV_DISCOVERY_FILE": str(descriptor)}
            async with connect_from_context(Context(), env=env) as discovered:
                assert (await discovered.health()).id == (await owner.health()).id
                assert await discovered.control.list_devices()
                control = discovered.control
                run = await control.create_run(labels={"source": "auv-py-test"})
                assert (await control.get_run(run.ref.run_id)).labels["source"] == "auv-py-test"
                stopped = await control.stop_run(run.ref.run_id, "succeeded")
                assert stopped.HasField("completed_at")
                classes = await owner.control.list_runner_classes()
                assert classes
                first_class = classes[0].ref
                assert (
                    await owner.control.get_runner_class(first_class.runner_class)
                ).ref == first_class


@pytest.mark.skipif(not os.getenv("AUV_BINARY"), reason="Set AUV_BINARY for live tests")
async def test_owned_runner_lifecycle(tmp_path: Path) -> None:
    async with start_local(binary=os.environ["AUV_BINARY"], store=tmp_path) as owner:
        control = owner.control
        runner = await control.create_runner(
            "auv.core.local", lifecycle="unless_idle", idle_timeout_ms=30000
        )
        runner_id = runner.ref.runner_id
        assert (await control.get_runner(runner_id)).ref == runner.ref
        assert any(item.ref == runner.ref for item in await control.list_runners())
        assert (await control.delete_runner(runner_id, grace_period_ms=2000)).ref == runner.ref


async def test_launcher_options() -> None:
    from unittest.mock import patch

    from auv.local import OverlayTheme

    theme: OverlayTheme = {
        "cursor_image": {"kind": "svg", "source": '<svg viewBox="0 0 2 2"/>'},
        "outline_color": "#123456",
        "cursor_shadow": {
            "blur_radius": 2,
            "offset_x": 0,
            "offset_y": 1,
            "color": {"red": 1, "green": 0, "blue": 0, "alpha": 0.5},
        },
    }
    env = {"AUV_OVERLAY_THEME": "{}", "AUV_MACOS_HELPER_APP": "/old.app"}
    with (
        patch("auv.local.asyncio.create_subprocess_exec", side_effect=FileNotFoundError) as launch,
        pytest.raises(FileNotFoundError),
    ):
        async with start_local(
            overlay_theme=theme,
            macos_helper_app="/new.app",
            environment=env,
            remote_listeners=[("::1", 5210)],
            pairing_store="pairings.json",
            runner_providers=["custom.toml"],
            working_directory="/example",
        ):
            pytest.fail("launch unexpectedly succeeded")
    assert launch.call_args is not None
    args, kwargs = launch.call_args
    assert kwargs["cwd"] == "/example"
    assert json.loads(kwargs["env"]["AUV_OVERLAY_THEME"]) == theme
    assert kwargs["env"]["AUV_MACOS_HELPER_APP"] == "/new.app"
    assert env["AUV_MACOS_HELPER_APP"] == "/old.app"
    assert args[args.index("--remote-bind") + 1] == "[::1]:5210"
    assert args[args.index("--remote-auth-allowed-methods") + 1] == "paired-device"
    assert args[args.index("--pairing-store") + 1] == "pairings.json"
    assert args[args.index("--runner-provider") + 1] == "custom.toml"
    assert "--no-register" in args
