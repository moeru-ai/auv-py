"""Routed reflection, dynamic calls and selection over real gRPC codecs."""

import io
from collections.abc import AsyncIterator

import pytest
from google.protobuf.json_format import ParseError
from grpc import aio

from auv import Client, WebClient, connect, create_mock_transport, endpoints
from auv.api.driver.v1 import capture_stream_pb2 as streams
from auv.api.driver.v1 import capture_stream_pb2_grpc, display_pb2, display_service_pb2_grpc

DISPLAY = "/auv.api.driver.v1.DisplayService/ListDisplays"
FRAMES = "/auv.api.driver.v1.CaptureStreamService/SubscribeFrames"


class Fixture(
    display_service_pb2_grpc.DisplayServiceServicer,
    capture_stream_pb2_grpc.CaptureStreamServiceServicer,
):
    async def ListDisplays(
        self, request: display_pb2.ListDisplaysRequest, context: aio.ServicerContext
    ) -> display_pb2.ListDisplaysResponse:
        headers = dict(context.invocation_metadata() or ())
        assert headers["auv-runner-class"] == "fixture"
        assert headers["auv-device-id"] == "device"
        assert headers["auv-run-id"] == "run"
        return display_pb2.ListDisplaysResponse(displays=[display_pb2.Display(name="Mock")])

    async def SubscribeFrames(
        self, request: streams.SubscribeFramesRequest, context: aio.ServicerContext
    ) -> AsyncIterator[streams.SubscribeFramesResponse]:
        assert request.max_send_fps == 9
        yield streams.SubscribeFramesResponse(status=streams.StreamStatus(reason="idle"))


async def test_reflected_methods() -> None:
    async with (
        create_mock_transport(Fixture()) as socket,
        connect(socket, discover=True, run_id="run") as client,
    ):
        driver = client.runner("fixture", device_id="device")
        api = await driver.discover()
        assert api.runner_class == "fixture"
        assert api.describe_method("/no/such") is None
        method = api.describe_method(DISPLAY)
        assert method is not None and method in api.apis
        assert method.presentation and method.presentation.name == "display.list"
        assert method.effect == "read_only"
        assert method.input_schema["$ref"].endswith("ListDisplaysRequest")
        assert method.output_schema["$ref"].endswith("ListDisplaysResponse")
        assert await method.docs() is None
        assert method.decode_request(b"") == {}
        response = await driver.invoke.unary(
            DISPLAY, display_pb2.ListDisplaysRequest(), display_pb2.ListDisplaysResponse
        )
        assert method.decode_response(response.SerializeToString()) == {
            "displays": [{"name": "Mock"}]
        }
        assert await api.invoke(method, {}) == {"displays": [{"name": "Mock"}]}
        with pytest.raises(ParseError):
            await api.invoke(DISPLAY, {"typo": 1})
        with pytest.raises(ValueError, match="not discoverable"):
            await api.invoke("/auv.api.daemon.v1.HealthService/Check", {})
        with pytest.raises(ValueError, match="server_streaming"):
            await api.invoke(FRAMES, {})
        assert [v async for v in api.server_stream(FRAMES, {"maxSendFps": 9})] == [
            {"status": {"reason": "idle"}}
        ]
        assert client.metadata == (("auv-runner-class", "auv.core.local"), ("auv-run-id", "run"))
    with pytest.raises(RuntimeError):
        await driver.list_displays()


def test_selection_and_transport() -> None:
    with pytest.raises(ValueError, match="local"):
        Client("/sample", local=True).runner(device_id="d")
    with pytest.raises(ValueError, match="conflicts"):
        Client("/sample", run_id="r").runner(run_id="other")
    with pytest.raises(ValueError, match="conflicts"):
        Client("/sample", device_id="d").runner(device_id="other")
    assert isinstance(connect(), WebClient)
    assert type(connect("https://example.org", transport="grpc")) is Client
    assert connect("npipe://./pipe/sample", discover=True)._target == "npipe://./pipe/sample"
    with pytest.raises(ValueError, match="match"):
        connect("/tmp/sample", transport="grpc")


def test_parent_input(monkeypatch: pytest.MonkeyPatch) -> None:
    data = io.BytesIO(b"fixture\r\nnext")

    def read(fd: int, n: int) -> bytes:
        assert fd == 0
        return data.read(n)

    monkeypatch.setattr(endpoints.os, "read", read)
    endpoints._read_credential.cache_clear()
    try:
        assert endpoints.inherited_credential({}) is None
        for _ in range(2):
            assert endpoints.inherited_credential({"AUV_CREDENTIAL_STDIN": "1"}) == "fixture"
        assert data.read() == b"next"
    finally:
        endpoints._read_credential.cache_clear()
