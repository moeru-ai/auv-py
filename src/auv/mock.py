"""Mock AUV services over a private temporary Unix socket, with real gRPC codecs."""

from __future__ import annotations

from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

import grpc
from google.protobuf.descriptor import FileDescriptor
from grpc import aio

from .api.daemon.v1 import device_pb2 as devices
from .api.daemon.v1 import device_pb2_grpc, health_pb2, health_pb2_grpc
from .api.reflection.v1 import reflection_pb2 as reflection
from .api.reflection.v1 import reflection_pb2_grpc
from .api.runtime.v1 import run_pb2 as runs
from .api.runtime.v1 import run_pb2_grpc


@dataclass
class MockDevice:
    id: str
    name: str
    platform: devices.DevicePlatform = devices.DEVICE_PLATFORM_UNSPECIFIED
    labels: dict[str, str] = field(default_factory=dict)


class MockRouter(reflection_pb2_grpc.ServerReflectionServicer):
    """Register generated Servicer subclasses, including partial implementations."""

    def __init__(self) -> None:
        self.server = aio.server()
        self._services: dict[str, FileDescriptor] = {}
        self._files: dict[str, FileDescriptor] = {}

    def service(self, implementation: object) -> None:
        found = False
        for base in type(implementation).__mro__:
            if not base.__module__.endswith("_pb2_grpc") or not base.__name__.endswith("Servicer"):
                continue
            found = True
            module = import_module(base.__module__)
            descriptor = import_module(base.__module__.removesuffix("_grpc")).DESCRIPTOR
            name = descriptor.services_by_name[base.__name__.removesuffix("Servicer")].full_name
            if name in self._services:
                raise ValueError(f"Already registered {name}")
            getattr(module, f"add_{base.__name__}_to_server")(implementation, self.server)
            self._services[name] = descriptor
            pending = [descriptor]
            while pending:
                current = pending.pop()
                if current.name not in self._files:
                    self._files[current.name] = current
                    pending.extend(current.dependencies)
        if not found:
            raise TypeError("Subclass a generated gRPC Servicer")

    async def ServerReflectionInfo(
        self,
        request_iterator: AsyncIterator[reflection.ServerReflectionRequest],
        context: aio.ServicerContext,
    ) -> AsyncIterator[reflection.ServerReflectionResponse]:
        async for request in request_iterator:
            response = reflection.ServerReflectionResponse(
                original_request=request, valid_host=request.host
            )
            kind = request.WhichOneof("message_request")
            if kind == "list_services":
                for name in self._services:
                    response.list_services_response.service.add(name=name)
            elif kind in ("file_by_filename", "file_containing_symbol"):
                descriptor = (
                    self._files.get(request.file_by_filename)
                    if kind == "file_by_filename"
                    else next(
                        (
                            file
                            for name, file in self._services.items()
                            if request.file_containing_symbol == name
                            or request.file_containing_symbol.startswith(name + ".")
                        ),
                        None,
                    )
                )
                if descriptor is None or descriptor.serialized_pb is None:
                    response.error_response.error_code = grpc.StatusCode.NOT_FOUND.value[0]
                    response.error_response.error_message = "Unknown file or symbol"
                else:
                    response.file_descriptor_response.file_descriptor_proto.append(
                        descriptor.serialized_pb
                    )
            else:
                response.error_response.error_code = grpc.StatusCode.UNIMPLEMENTED.value[0]
                response.error_response.error_message = f"Unsupported reflection request {kind}"
            yield response


class _Health(health_pb2_grpc.HealthServiceServicer):
    async def Check(
        self, request: health_pb2.CheckRequest, context: aio.ServicerContext
    ) -> health_pb2.CheckResponse:
        return health_pb2.CheckResponse(status=health_pb2.HEALTH_STATUS_SERVING)


class _Daemon(device_pb2_grpc.DeviceServiceServicer, run_pb2_grpc.RunServiceServicer):
    def __init__(self, device: MockDevice) -> None:
        self.device = devices.Device(
            name=device.name, platform=device.platform, labels=device.labels, local=True
        )
        self.device.ref.device_id = device.id
        self.runs: dict[str, runs.Run] = {}

    async def ListDevices(
        self, request: devices.ListDevicesRequest, context: aio.ServicerContext
    ) -> devices.ListDevicesResponse:
        return devices.ListDevicesResponse(devices=[self.device])

    async def GetDevice(
        self, request: devices.GetDeviceRequest, context: aio.ServicerContext
    ) -> devices.GetDeviceResponse:
        if request.device.device_id and request.device.device_id != self.device.ref.device_id:
            await context.abort(grpc.StatusCode.NOT_FOUND, "Unknown device")
        return devices.GetDeviceResponse(device=self.device)

    async def CreateRun(
        self, request: runs.CreateRunRequest, context: aio.ServicerContext
    ) -> runs.CreateRunResponse:
        run = runs.Run(
            phase=runs.RUN_PHASE_RUNNING, devices=[self.device.ref], labels=request.labels
        )
        run.ref.run_id = f"{len(self.runs) + 1:032x}"
        run.created_at.GetCurrentTime()
        self.runs[run.ref.run_id] = run
        return runs.CreateRunResponse(run=run)

    async def ListRuns(
        self, request: runs.ListRunsRequest, context: aio.ServicerContext
    ) -> runs.ListRunsResponse:
        return runs.ListRunsResponse(runs=self.runs.values())

    async def _known(self, run_id: str, context: aio.ServicerContext) -> runs.Run:
        if run_id not in self.runs:
            await context.abort(grpc.StatusCode.NOT_FOUND, "Unknown run")
        return self.runs[run_id]

    async def GetRun(
        self, request: runs.GetRunRequest, context: aio.ServicerContext
    ) -> runs.GetRunResponse:
        return runs.GetRunResponse(run=await self._known(request.run.run_id, context))

    async def StopRun(
        self, request: runs.StopRunRequest, context: aio.ServicerContext
    ) -> runs.StopRunResponse:
        run = await self._known(request.run.run_id, context)
        run.phase = {
            runs.RUN_OUTCOME_CANCELED: runs.RUN_PHASE_CANCELED,
            runs.RUN_OUTCOME_FAILED: runs.RUN_PHASE_FAILED,
        }.get(request.outcome, runs.RUN_PHASE_SUCCEEDED)
        run.completed_at.GetCurrentTime()
        return runs.StopRunResponse(run=run)


def serve_mock_daemon(router: MockRouter, device: MockDevice) -> None:
    """Add one local device and run correlation without persistent recording."""
    router.service(_Daemon(device))


@asynccontextmanager
async def create_mock_transport(
    *services: object, device: MockDevice | None = None, router: MockRouter | None = None
) -> AsyncGenerator[str]:
    """Yield a socket path for Client. Register health and reflection automatically."""
    router = router or MockRouter()
    router.service(_Health())
    if device is not None:
        serve_mock_daemon(router, device)
    for implementation in services:
        router.service(implementation)
    server = router.server
    reflection_pb2_grpc.add_ServerReflectionServicer_to_server(router, server)
    with TemporaryDirectory() as directory:
        socket = str(Path(directory) / "auv.sock")
        server.add_insecure_port(f"unix:{quote(socket)}")
        await server.start()
        try:
            yield socket
        finally:
            await server.stop(None)
