"""Exercise the pipe HTTP/2 implementation against a real gRPC Unix socket."""

import asyncio
from collections.abc import AsyncIterator

import grpc
import pytest
from grpc import aio

from auv import named_pipe
from auv.api.driver.v1 import capture_stream_pb2 as streams
from auv.api.driver.v1 import capture_stream_pb2_grpc, window_pb2, window_service_pb2_grpc
from auv.api.reflection.v1 import reflection_pb2 as reflection
from auv.api.reflection.v1.reflection_pb2_grpc import ServerReflectionStub
from auv.endpoints import connect
from auv.mock import MockDevice, create_mock_transport


class Desktop(
    window_service_pb2_grpc.WindowServiceServicer,
    capture_stream_pb2_grpc.CaptureStreamServiceServicer,
):
    def __init__(self) -> None:
        self.cancelled = asyncio.Event()

    async def GetWindow(
        self, request: window_pb2.GetWindowRequest, context: aio.ServicerContext
    ) -> window_pb2.GetWindowResponse:
        assert dict(context.invocation_metadata() or ())["auv-device-id"] == "local"
        if request.window.window_id == "gone":
            await context.abort(
                grpc.StatusCode.NOT_FOUND,
                "Window gone 年",
                trailing_metadata=(("grpc-status-details-bin", b"abc1234"),),
            )
        return window_pb2.GetWindowResponse(window=window_pb2.Window(ref=request.window))

    async def SubscribeFrames(
        self, request: streams.SubscribeFramesRequest, context: aio.ServicerContext
    ) -> AsyncIterator[streams.SubscribeFramesResponse]:
        try:
            yield streams.SubscribeFramesResponse()
            await asyncio.Event().wait()
        finally:
            self.cancelled.set()


async def test_pipe_rpc_shapes(monkeypatch: pytest.MonkeyPatch) -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop, device=MockDevice("local", "Test")) as socket:

        async def dial(path: str) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
            assert path == r"\\.\pipe\auv-test"
            return await asyncio.open_unix_connection(socket)

        monkeypatch.setattr(named_pipe, "_connect", dial)
        async with (
            asyncio.timeout(5),
            connect("npipe://./pipe/auv-test", transport="npipe", device_id="local") as client,
        ):
            assert (await client.devices())[0].name == "Test"
            # Exceed initial HTTP/2 windows in both directions.
            big = "w" * 300000
            assert (await client.driver.get_window(big)).ref.window_id == big
            with pytest.raises(aio.AioRpcError) as exc:
                await client.driver.get_window("gone")
            assert exc.value.code() == grpc.StatusCode.NOT_FOUND
            assert exc.value.details() == "Window gone 年"
            assert ("grpc-status-details-bin", b"abc1234") in tuple(
                exc.value.trailing_metadata() or ()
            )
            call = ServerReflectionStub(client.channel).ServerReflectionInfo()
            await call.write(reflection.ServerReflectionRequest(list_services=""))
            assert (await call.read()).list_services_response.service
            await call.write(reflection.ServerReflectionRequest(list_services=""))
            await call.done_writing()
            assert (await call.read()).list_services_response.service
            assert await call.read() is aio.EOF
            frames = client.driver.capture_streams.subscribe_frames(
                streams.SubscribeFramesRequest()
            )
            assert await frames.read() == streams.SubscribeFramesResponse()
            assert frames.cancel()
            await desktop.cancelled.wait()


async def test_pipe_connect_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    async def stall(path: str) -> None:
        await asyncio.Event().wait()

    monkeypatch.setattr(named_pipe, "_connect", stall)
    async with asyncio.timeout(2):
        with pytest.raises(aio.AioRpcError) as exc:
            async with connect("npipe://./pipe/auv-test", transport="npipe", timeout=0.025):
                pytest.fail("Connection should have timed out")
        assert exc.value.code() == grpc.StatusCode.DEADLINE_EXCEEDED


def test_pipe_launch_paths() -> None:
    from pathlib import Path

    from auv.local import _listeners

    assert _listeners([], Path("."), "fixture", windows=True) == [
        (r"\\.\pipe\auv-fixture", "npipe://./pipe/auv-fixture")
    ]
    with pytest.raises(ValueError):
        _listeners([r"\\other\pipe\auv"], Path("."), "fixture", windows=True)
