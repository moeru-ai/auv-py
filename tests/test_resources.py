"""Public resources over private gRPC, including a finite frame subscription."""

from collections.abc import AsyncIterator

import pytest
from grpc import aio

from auv import Auv, create_mock_transport
from auv.api.driver.v1 import capture_pb2 as cap
from auv.api.driver.v1 import capture_stream_pb2 as stream
from auv.api.driver.v1 import (
    capture_stream_pb2_grpc,
    display_service_pb2_grpc,
    text_recognition_pb2_grpc,
)
from auv.api.driver.v1 import display_pb2 as display
from auv.api.driver.v1 import text_recognition_pb2 as text


class Desktop(
    display_service_pb2_grpc.DisplayServiceServicer,
    capture_stream_pb2_grpc.CaptureStreamServiceServicer,
    text_recognition_pb2_grpc.TextServiceServicer,
):
    async def ListDisplays(
        self, request: display.ListDisplaysRequest, context: aio.ServicerContext
    ) -> display.ListDisplaysResponse:
        return display.ListDisplaysResponse(
            displays=[display.Display(primary=True, display_id="main", name="Desk")]
        )

    async def CaptureDisplay(
        self, request: cap.CaptureDisplayRequest, context: aio.ServicerContext
    ) -> cap.CaptureDisplayResponse:
        assert request.selector.display.display_id == "main"
        return cap.CaptureDisplayResponse(
            capture=cap.CapturedFrame(ref=cap.CaptureRef(capture_id="screen"))
        )

    async def RecognizeText(
        self, request: text.RecognizeTextRequest, context: aio.ServicerContext
    ) -> text.RecognizeTextResponse:
        assert dict(context.invocation_metadata() or ())["auv-run-id"] == "job"
        assert request.capture_ref.capture_id in {"screen", "frame"}
        return text.RecognizeTextResponse(text=request.capture_ref.capture_id)

    async def SubscribeFrames(
        self, request: stream.SubscribeFramesRequest, context: aio.ServicerContext
    ) -> AsyncIterator[stream.SubscribeFramesResponse]:
        assert request.include_capture_ref
        assert request.stream.target.window.window_id == "7"
        yield stream.SubscribeFramesResponse(
            frame=stream.StreamFrame(
                capture=cap.CapturedFrame(ref=cap.CaptureRef(capture_id="frame")),
                time=cap.FrameTime(source_sequence=1),
            )
        )


async def test_display_and_stream_ocr(monkeypatch: pytest.MonkeyPatch) -> None:
    async with create_mock_transport(Desktop()) as socket:
        monkeypatch.setenv("AUV_ENDPOINT", socket)
        async with Auv() as client:
            runner = client.runner(run_id="job")
            screen = await runner.displays.get()
            assert screen.name == "Desk"
            with pytest.raises(LookupError):
                await runner.displays.get("missing")
            capture = await screen.capture()
            assert (await capture.recognize_text()).text == "screen"
            assert (await runner.recognize_text(capture)).text == "screen"
            window = runner.windows.from_target("7")
            async with window.frames() as frames:
                frame = await anext(frames)
                assert (await frame.recognize_text()).text == "frame"
                assert await anext(frames, None) is None
