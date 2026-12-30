"""Async gRPC transport for AUV daemon and routed Runner calls."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import TracebackType
from typing import Self
from urllib.parse import quote, urlsplit

import grpc
from grpc import aio

from auv.api.daemon.v1 import device_pb2, device_pb2_grpc, health_pb2, health_pb2_grpc
from auv.driver import Driver

from .control import Control
from .inputs import Keyboard, Mouse
from .local import Daemon, start_local
from .windows import Displays, Windows

_Metadata = tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class Route:
    """Immutable target for Runner calls, independent of channel and credentials."""

    runner_class: str = "auv.core.local"
    device_id: str | None = None
    run_id: str | None = None

    @property
    def headers(self) -> _Metadata:
        return tuple(
            (key, value)
            for key, value in (
                ("auv-runner-class", self.runner_class),
                ("auv-device-id", self.device_id),
                ("auv-run-id", self.run_id),
            )
            if value is not None
        )

    def __post_init__(self) -> None:
        if not self.runner_class:
            raise ValueError("Invalid auv-runner-class metadata")
        for key, value in self.headers:
            if not value.strip() or not value.isascii() or not value.isprintable():
                raise ValueError(f"Invalid {key} metadata")


@dataclass(frozen=True, slots=True)
class _BoundRunner:
    """Borrow its owner's active channel. A route has no independent lifecycle."""

    owner: Client = field(repr=False)
    route: Route

    @property
    def channel(self) -> aio.Channel:
        return self.owner.channel

    @property
    def timeout(self) -> float:
        return self.owner.timeout

    @property
    def metadata(self) -> _Metadata:
        return (*self.route.headers, *self.owner._auth)


class Client:
    """Use OS-user or bearer authentication on a Unix socket or gRPC origin.

    Use as an async context manager. Opening waits for the daemon to serve
    health checks. Device and Run selection apply only to Runner calls.
    When using a credential, keep the channel metadata private.
    """

    start = staticmethod(start_local)

    def __init__(
        self,
        socket: str | None = None,
        *,
        local: bool = False,
        runner_class: str = "auv.core.local",
        device_id: str | None = None,
        run_id: str | None = None,
        credential: str | None = None,
        timeout: float = 10,
    ) -> None:
        self.daemon: Daemon | None = None
        self.local = local
        self._route = Route(runner_class, device_id, run_id)
        if local and device_id is not None:
            raise ValueError("local connection cannot select an explicit Device")
        from .endpoints import discover_endpoint

        selected = discover_endpoint(socket)
        if selected is None:
            raise FileNotFoundError("No AUV daemon found. Pass an endpoint or use Auv.start()")
        self._unix = selected.transport == "unix"
        self._secure = selected.endpoint.startswith("https://")
        if selected.transport == "npipe":
            if type(self)._open_channel is Client._open_channel:
                raise ValueError("Use connect(..., transport='npipe') for named pipes")
            self._target = selected.endpoint
        elif self._unix:
            self._target = f"unix:{quote(selected.endpoint)}"
        else:
            self._target = urlsplit(selected.endpoint).netloc
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be finite and positive")

        self._channel: aio.Channel | None = None
        self._auth: tuple[tuple[str, str], ...] = ()
        if credential is not None:
            if (
                not credential
                or not credential.isascii()
                or not credential.isprintable()
                or " " in credential
            ):
                raise ValueError("Invalid AUV bearer credential")
            self._auth = (("authorization", f"Bearer {credential}"),)
        self.metadata = (*self.route.headers, *self._auth)
        self.timeout = timeout
        self.driver = Driver(self)
        self.control = Control(self)
        self.invoke = self.driver.invoke

    @property
    def route(self) -> Route:
        return self._route

    @property
    def runner_class(self) -> str:
        return self.route.runner_class

    @property
    def device_id(self) -> str | None:
        return self.route.device_id

    @property
    def run_id(self) -> str | None:
        return self.route.run_id

    @property
    def windows(self) -> Windows:
        return self.driver.windows

    @property
    def displays(self) -> Displays:
        return self.driver.displays

    @property
    def keyboard(self) -> Keyboard:
        return self.driver.keyboard

    @property
    def mouse(self) -> Mouse:
        return self.driver.mouse

    def runner(
        self,
        runner_class: str | None = None,
        *,
        device_id: str | None = None,
        run_id: str | None = None,
    ) -> Driver:
        """Bind a route without changing this client's channel or default selection."""
        if device_id is not None and self.device_id not in (None, device_id):
            raise ValueError("Device conflicts with inherited context")
        if run_id is not None and self.run_id not in (None, run_id):
            raise ValueError("Run conflicts with inherited context")
        if self.local and device_id is not None:
            raise ValueError("local connection cannot select an explicit Device")
        route = Route(
            self.runner_class if runner_class is None else runner_class,
            self.device_id if device_id is None else device_id,
            self.run_id if run_id is None else run_id,
        )
        return Driver(_BoundRunner(self, route))

    @property
    def channel(self) -> aio.Channel:
        """The active channel, usable with generated gRPC stubs."""
        if self._channel is None:
            raise RuntimeError("Open the AUV client with 'async with' before making calls")
        return self._channel

    def _open_channel(self) -> aio.Channel:
        # An explicit GetCaptureImage can return an 80 MiB Retina frame in
        # one response, well above gRPC's default 4 MiB receive limit.
        options = [("grpc.max_receive_message_length", 128 * 1024 * 1024)]
        if self._unix:
            # Tonic rejects a Unix socket path in HTTP/2 :authority.
            options.append(("grpc.default_authority", "localhost"))
        return (
            aio.secure_channel(self._target, grpc.ssl_channel_credentials(), options=options)
            if self._secure
            else aio.insecure_channel(self._target, options=options)
        )

    async def __aenter__(self) -> Self:
        if self._channel is not None:
            raise RuntimeError("The AUV client is already open")
        self._channel = self._open_channel()
        try:
            if (await self.health()).status != health_pb2.HEALTH_STATUS_SERVING:
                raise ConnectionError("AUV daemon is not serving")
        except BaseException:
            # __aexit__ is skipped on entry failure, including cancellation.
            await self.close()
            raise
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the local channel. The daemon belongs to its launcher."""
        channel, self._channel = self._channel, None
        if channel is not None:
            await channel.close()

    async def health(self) -> health_pb2.CheckResponse:
        """Read the daemon instance ID and serving status."""
        stub = health_pb2_grpc.HealthServiceStub(self.channel)
        return await stub.Check(
            health_pb2.CheckRequest(),
            metadata=self._auth,
            timeout=self.timeout,
            wait_for_ready=True,
        )

    async def devices(self) -> tuple[device_pb2.Device, ...]:
        """List devices visible to the daemon caller."""
        stub = device_pb2_grpc.DeviceServiceStub(self.channel)
        response = await stub.ListDevices(
            device_pb2.ListDevicesRequest(), metadata=self._auth, timeout=self.timeout
        )
        return tuple(response.devices)


RunnerConnection = Client | _BoundRunner
