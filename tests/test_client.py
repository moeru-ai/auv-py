"""Serve real unary gRPC calls over a private Unix socket, without a desktop."""

from collections.abc import AsyncIterator
from tempfile import TemporaryDirectory

import grpc
import pytest
from grpc import aio

from auv.api.daemon.v1 import device_pb2, device_pb2_grpc, health_pb2, health_pb2_grpc
from auv.client import Client


class Daemon(device_pb2_grpc.DeviceServiceServicer, health_pb2_grpc.HealthServiceServicer):
    serving = True
    authorization: str | None = None

    def check_headers(self, context: aio.ServicerContext) -> None:
        headers = dict(context.invocation_metadata() or ())
        assert not any(k.startswith("auv-") for k in headers)
        assert headers.get("authorization") == self.authorization

    async def Check(
        self, request: health_pb2.CheckRequest, context: aio.ServicerContext
    ) -> health_pb2.CheckResponse:
        self.check_headers(context)
        return health_pb2.CheckResponse(
            id="fixture",
            status=(
                health_pb2.HEALTH_STATUS_SERVING
                if self.serving
                else health_pb2.HEALTH_STATUS_UNSPECIFIED
            ),
        )

    async def ListDevices(
        self, request: device_pb2.ListDevicesRequest, context: aio.ServicerContext
    ) -> device_pb2.ListDevicesResponse:
        self.check_headers(context)
        return device_pb2.ListDevicesResponse(
            devices=[device_pb2.Device(name="desktop", local=True)]
        )


@pytest.fixture
async def daemon() -> AsyncIterator[tuple[str, Daemon]]:
    # Short names stay below sockaddr_un limits on macOS.
    with TemporaryDirectory(dir="/tmp") as directory:
        path = f"{directory}/auv test.sock"
        server = aio.server()
        service = Daemon()
        health_pb2_grpc.add_HealthServiceServicer_to_server(service, server)
        device_pb2_grpc.add_DeviceServiceServicer_to_server(service, server)
        assert server.add_insecure_port(f"unix:{path}")
        await server.start()
        try:
            yield path, service
        finally:
            await server.stop(0)


async def test_daemon_and_runner_routes(daemon: tuple[str, Daemon]) -> None:
    path, service = daemon
    service.authorization = "Bearer test-token"
    client = Client(
        f"unix://{path}", device_id="dev", run_id="run", timeout=2, credential="test-token"
    )
    async with client:
        assert (await client.health()).id == "fixture"
        assert [device.name for device in await client.devices()] == ["desktop"]
        assert client.metadata == (
            ("auv-runner-class", "auv.core.local"),
            ("auv-device-id", "dev"),
            ("auv-run-id", "run"),
            ("authorization", "Bearer test-token"),
        )
        with pytest.raises(RuntimeError, match="already open"):
            async with client:
                pytest.fail("nested use would close the outer client's channel")
    with pytest.raises(RuntimeError, match="async with"):
        await client.health()
    await client.close()


async def test_failed_entry_releases_channel(daemon: tuple[str, Daemon]) -> None:
    path, service = daemon
    client = Client(path, timeout=2)
    service.serving = False
    with pytest.raises(ConnectionError, match="not serving"):
        async with client:
            pytest.fail("unhealthy daemon accepted")
    service.serving = True
    async with client:
        assert client.metadata == (("auv-runner-class", "auv.core.local"),)


async def test_readiness_deadline() -> None:
    with TemporaryDirectory(dir="/tmp") as directory:
        client = Client(f"{directory}/missing.sock", timeout=0.1)
        with pytest.raises(aio.AioRpcError) as error:
            async with client:
                pytest.fail("missing socket accepted")
        assert error.value.code() == grpc.StatusCode.DEADLINE_EXCEEDED


@pytest.mark.parametrize("value", ["", " ", "a\nb", "日本語"])
def test_malformed_route_rejected(value: str) -> None:
    with pytest.raises(ValueError, match="auv-device-id"):
        Client("/tmp/socket", device_id=value)
    with pytest.raises(ValueError, match="auv-run-id"):
        Client("/tmp/socket", run_id=value)
    with pytest.raises(ValueError, match="credential"):
        Client("/tmp/socket", credential=value)


def test_invalid_parameters() -> None:
    with pytest.raises(ValueError, match="socket"):
        Client("host:5000")
    with pytest.raises(ValueError, match="timeout"):
        Client("/tmp/socket", timeout=float("nan"))


async def test_runner_routes_share_the_open_connection_and_lifetime() -> None:
    from auv.api.driver.v1 import display_pb2, display_service_pb2_grpc
    from auv.mock import create_mock_transport

    class Desktop(display_service_pb2_grpc.DisplayServiceServicer):
        async def ListDisplays(
            self, request: display_pb2.ListDisplaysRequest, context: aio.ServicerContext
        ) -> display_pb2.ListDisplaysResponse:
            headers = dict(context.invocation_metadata() or ())
            assert headers["auv-run-id"] == "run1"
            assert headers["authorization"] == "Bearer test-token"
            remaining = context.time_remaining()
            assert remaining is not None and 0 < remaining < 4
            runner_class = headers["auv-runner-class"]
            assert isinstance(runner_class, str)
            return display_pb2.ListDisplaysResponse(
                displays=[display_pb2.Display(name=runner_class)]
            )

    async with create_mock_transport(Desktop()) as socket:
        client = Client(socket, run_id="run1", credential="test-token")
        second = client.runner("other")
        # Updating the shared timeout after binding must affect both routes.
        client.timeout = 2
        # Bound resources can be selected before connecting, then reused on reopen.
        for _ in range(2):
            async with client:
                assert (await second.list_displays())[0].name == "other"
                assert (await client.driver.list_displays())[0].name == "auv.core.local"
            with pytest.raises(RuntimeError, match="async with"):
                await second.list_displays()


def test_default_resources_share_the_same_instances() -> None:
    client = Client("/sample")
    assert client.windows is client.driver.windows
    assert client.displays is client.driver.displays
    assert client.keyboard is client.driver.keyboard
    assert client.mouse is client.driver.mouse


def test_route_is_immutable_and_excludes_credentials() -> None:
    from dataclasses import FrozenInstanceError

    from auv.client import Route

    client = Client("/sample", credential="test-token", device_id="desk", run_id="one")
    assert client.route == Route(device_id="desk", run_id="one")
    assert client.driver.route is client.route
    assert client.runner("remote").route == Route("remote", device_id="desk", run_id="one")
    assert "test-token" not in repr(client.route)
    assert client.route.headers == client.metadata[:-1]
    with pytest.raises(FrozenInstanceError):
        setattr(client.route, "run_id", "two")  # noqa: B010 - exercise the runtime guard
    with pytest.raises(ValueError, match="auv-runner-class"):
        client.runner("")
