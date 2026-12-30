"""Exercise generated request/response codecs without accessing a real desktop."""

import asyncio
from collections.abc import AsyncIterator
from tempfile import TemporaryDirectory

import grpc
import pytest
from grpc import aio

from auv.api.daemon.v1 import health_pb2, health_pb2_grpc
from auv.api.driver.v1 import (
    capture_pb2,
    capture_pb2_grpc,
    capture_stream_pb2_grpc,
    display_pb2,
    display_service_pb2_grpc,
    input_pb2,
    input_pb2_grpc,
    window_pb2,
    window_service_pb2_grpc,
)
from auv.api.driver.v1 import capture_stream_pb2 as streams
from auv.api.image.v1 import image_pb2
from auv.client import Client
from auv.driver import Driver


class Desktop(
    window_service_pb2_grpc.WindowServiceServicer,
    input_pb2_grpc.InputServiceServicer,
    capture_pb2_grpc.CaptureServiceServicer,
    capture_stream_pb2_grpc.CaptureStreamServiceServicer,
    display_service_pb2_grpc.DisplayServiceServicer,
):
    reads = 0
    clicks = 0

    def __init__(self) -> None:
        self.advance = asyncio.Event()
        self.released = asyncio.Event()
        self.age: int | None = None

    async def SubscribeFrames(
        self, request: streams.SubscribeFramesRequest, context: aio.ServicerContext
    ) -> AsyncIterator[streams.SubscribeFramesResponse]:
        assert ("auv-run-id", "run") in (context.invocation_metadata() or ())
        assert request.profile.resolution == capture_pb2.CAPTURE_RESOLUTION_NATIVE
        assert request.max_send_fps == 15
        if request.stream.target.window.window_id == "lost":
            await context.abort(grpc.StatusCode.UNAVAILABLE, "window capture unavailable")
        assert request.stream.target.window.window_id == "7"
        try:
            yield streams.SubscribeFramesResponse(
                status=streams.StreamStatus(state=streams.STREAM_STATE_LIVE)
            )
            for index in (1, 2, 3):
                frame = streams.StreamFrame(
                    time=capture_pb2.FrameTime(
                        source_sequence=index,
                        source_time_ns=index * 10,
                        arrival_time_ns=index * 10 + 4,
                    )
                )
                if request.include_capture_ref:
                    frame.capture.ref.capture_id = "shot"
                yield streams.SubscribeFramesResponse(frame=frame)
                if index == 1:
                    await self.advance.wait()
            await asyncio.Event().wait()
        finally:
            self.released.set()

    async def Check(
        self, request: health_pb2.CheckRequest, context: aio.ServicerContext
    ) -> health_pb2.CheckResponse:
        return health_pb2.CheckResponse(status=health_pb2.HEALTH_STATUS_SERVING)

    async def ListWindows(
        self, request: window_pb2.ListWindowsRequest, context: aio.ServicerContext
    ) -> window_pb2.ListWindowsResponse:
        assert request.exclude_minimized and not request.exclude_other_desktops
        return window_pb2.ListWindowsResponse(
            windows=[window_pb2.Window(ref=window_pb2.WindowRef(window_id="7"))]
        )

    async def GetWindow(
        self, request: window_pb2.GetWindowRequest, context: aio.ServicerContext
    ) -> window_pb2.GetWindowResponse:
        assert request.window.window_id == "7"
        return window_pb2.GetWindowResponse(
            window=window_pb2.Window(ref=request.window, process_id=42, title="Test")
        )

    async def CaptureWindow(
        self, request: capture_pb2.CaptureWindowRequest, context: aio.ServicerContext
    ) -> capture_pb2.CaptureWindowResponse:
        assert request.window.window_id == "7"
        assert request.resolution == capture_pb2.CAPTURE_RESOLUTION_NATIVE
        if request.HasField("max_stream_frame_age"):
            self.age = request.max_stream_frame_age.ToMilliseconds()
        return capture_pb2.CaptureWindowResponse(
            capture=capture_pb2.CapturedFrame(ref=capture_pb2.CaptureRef(capture_id="shot"))
        )

    async def GetCaptureImage(
        self, request: capture_pb2.GetCaptureImageRequest, context: aio.ServicerContext
    ) -> capture_pb2.GetCaptureImageResponse:
        self.reads += 1
        assert request.capture.capture_id == "shot"
        assert request.max_size == image_pb2.PixelSize(width=16, height=8)
        assert request.encoding == image_pb2.IMAGE_ENCODING_JPEG
        return capture_pb2.GetCaptureImageResponse(
            image=image_pb2.EncodedImage(encoding=request.encoding, data=b"payload")
        )

    async def ListDisplays(
        self, request: display_pb2.ListDisplaysRequest, context: aio.ServicerContext
    ) -> display_pb2.ListDisplaysResponse:
        return display_pb2.ListDisplaysResponse(displays=[display_pb2.Display(display_id="D")])

    async def CaptureDisplay(
        self, request: capture_pb2.CaptureDisplayRequest, context: aio.ServicerContext
    ) -> capture_pb2.CaptureDisplayResponse:
        selected = request.selector.display.display_id if request.HasField("selector") else "main"
        return capture_pb2.CaptureDisplayResponse(display=display_pb2.Display(display_id=selected))

    async def ClickPoint(
        self, request: input_pb2.ClickPointRequest, context: aio.ServicerContext
    ) -> input_pb2.ClickPointResponse:
        self.clicks += 1
        metadata = context.invocation_metadata() or ()
        assert ("auv-runner-class", "auv.core.local") in metadata
        assert ("auv-device-id", "local") in metadata
        assert ("auv-run-id", "run") in metadata
        assert 0 < context.time_remaining() < 3
        if request.window.window_id == "stale":
            await context.abort(grpc.StatusCode.FAILED_PRECONDITION, "target changed")
        assert request.window.window_id == request.position.window_id == "7"
        assert (request.position.x, request.position.y) == (20.5, 34)
        assert request.options.click.count == 1
        assert request.options.policy == input_pb2.INPUT_POLICY_BACKGROUND_ONLY
        assert request.options.window_strategy == input_pb2.WINDOW_CLICK_STRATEGY_PID_TARGETED
        path = input_pb2.INPUT_DELIVERY_PATH_WINDOW_TARGETED_MOUSE
        return input_pb2.ClickPointResponse(
            action=input_pb2.InputActionResult(
                selected_path=path, attempts=[input_pb2.InputAttempt(path=path, succeeded=True)]
            )
        )

    async def PressKeys(
        self, request: input_pb2.PressKeysRequest, context: aio.ServicerContext
    ) -> input_pb2.PressKeysResponse:
        assert request.dry_run
        assert request.policy == input_pb2.INPUT_POLICY_BACKGROUND_ONLY
        assert request.target.window.process_id == 42
        assert request.target.window.ref.window_id == "7"
        assert list(request.options.keys) == ["ctrl", "l"]
        return input_pb2.PressKeysResponse()


@pytest.fixture
async def desktop() -> AsyncIterator[tuple[Driver, Desktop]]:
    with TemporaryDirectory(dir="/tmp") as directory:
        socket = f"{directory}/test.sock"
        server = aio.server()
        service = Desktop()
        health_pb2_grpc.add_HealthServiceServicer_to_server(service, server)
        window_service_pb2_grpc.add_WindowServiceServicer_to_server(service, server)
        input_pb2_grpc.add_InputServiceServicer_to_server(service, server)
        capture_pb2_grpc.add_CaptureServiceServicer_to_server(service, server)
        display_service_pb2_grpc.add_DisplayServiceServicer_to_server(service, server)
        capture_stream_pb2_grpc.add_CaptureStreamServiceServicer_to_server(service, server)
        assert server.add_insecure_port(f"unix:{socket}")
        await server.start()
        try:
            async with Client(socket, device_id="local", run_id="run", timeout=2) as client:
                yield Driver(client), service
        finally:
            await server.stop(0)


async def test_explicit_pixel_fetch(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    windows = await driver.list_windows(exclude_minimized=True)
    shot = await driver.capture_window(windows[0].ref.window_id)
    assert shot.capture.ref.capture_id == "shot"
    assert service.reads == 0
    image = await driver.get_image(shot.capture.ref, max_size=(16, 8))
    assert image.data == b"payload" and service.reads == 1


async def test_primary_and_named_displays(desktop: tuple[Driver, Desktop]) -> None:
    driver, _ = desktop
    (display,) = await driver.list_displays()
    assert (await driver.capture_display()).display.display_id == "main"
    assert (await driver.capture_display(display.display_id)).display.display_id == "D"


async def test_receipt_and_keyboard_identity(desktop: tuple[Driver, Desktop]) -> None:
    driver, _ = desktop
    action = (await driver.click("7", 20.5, 34)).action
    assert action.selected_path == input_pb2.INPUT_DELIVERY_PATH_WINDOW_TARGETED_MOUSE
    assert action.attempts[-1].succeeded and not action.verified
    window = await driver.get_window("7")
    result = await driver.press_keys(window, ["ctrl", "l"], dry_run=True)
    assert not result.HasField("action")


async def test_invalid_requests_and_stale_target(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    with pytest.raises(ValueError, match="finite"):
        await driver.click("7", float("nan"), 0)
    with pytest.raises(ValueError, match="process ID"):
        await driver.press_keys(window_pb2.Window(), ["enter"])
    with pytest.raises(ValueError, match="sequence"):
        await driver.press_keys(await driver.get_window("7"), "enter")
    with pytest.raises(ValueError, match="bounds"):
        await driver.get_image(capture_pb2.CaptureRef(capture_id="shot"), max_size=(0, 1))
    assert not service.clicks and not service.reads
    with pytest.raises(aio.AioRpcError) as exc:
        await driver.click("stale", 20, 0)
    assert exc.value.code() == grpc.StatusCode.FAILED_PRECONDITION
    assert service.clicks == 1


async def test_frame_subscription(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    async with driver.window_frames("7", include_capture_ref=True, max_send_fps=15) as reader:
        first = await reader.latest()
        assert first.time.source_sequence == 1
        assert first.capture.ref.capture_id == "shot" and service.reads == 0
        assert reader.status and reader.status.state == streams.STREAM_STATE_LIVE
        assert (await driver.get_image(first.capture.ref, max_size=(16, 8))).data == b"payload"
        with pytest.raises(TimeoutError):
            async with asyncio.timeout(0.02):
                await reader.latest(after_sequence=1)
        service.advance.set()
        # Frame 2 reached the Runner at 24 but was composed at 20, before the input.
        frame = await reader.latest(after_ns=22)
        assert frame.time.source_sequence == 3
        assert (await reader.latest()).time.source_sequence == 3
    await asyncio.wait_for(service.released.wait(), 1)
    with pytest.raises(ConnectionError):
        await reader.latest()


async def test_metadata_only_and_reader_close(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    async with driver.window_frames("7", max_send_fps=15) as reader:
        assert not (await reader.latest()).HasField("capture")
        waiting = asyncio.create_task(reader.latest(after_sequence=1))
        await asyncio.sleep(0)
    with pytest.raises(ConnectionError):
        await waiting
    await asyncio.wait_for(service.released.wait(), 1)


async def test_stream_parameters(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    await driver.capture_window("7")
    assert service.age is None
    for age in (0, 1234):
        await driver.capture_window("7", max_stream_frame_age_ms=age)
        assert service.age == age
    with pytest.raises(ValueError):
        await driver.capture_window("7", max_stream_frame_age_ms=-1)
    with pytest.raises(ValueError):
        async with driver.window_frames("7", max_send_fps=121):
            pytest.fail("Invalid frame rate accepted")


async def test_stream_failure_is_visible(desktop: tuple[Driver, Desktop]) -> None:
    driver, _ = desktop
    async with driver.window_frames("lost", max_send_fps=15) as reader:
        with pytest.raises(aio.AioRpcError) as error:
            await reader.latest()
        assert error.value.code() == grpc.StatusCode.UNAVAILABLE


async def test_window_capture_resources(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    window = await driver.windows.get("7")
    assert window.title == "Test"
    shot = await window.capture(max_stream_frame_age_ms=0)
    assert service.age == 0 and service.reads == 0
    assert shot.ref.capture_id == "shot"
    assert shot.raw.capture == shot.capture
    assert (await shot.image(encoding="jpeg", max_size=(16, 8))).data == b"payload"
    assert (await window.screenshot(max_size=(16, 8))).data == b"payload"
    with pytest.raises(ValueError, match="encoding"):
        await shot.image(encoding="gif")  # ty: ignore[invalid-argument-type]
    assert service.reads == 2


async def test_window_frame_iterator(desktop: tuple[Driver, Desktop]) -> None:
    driver, service = desktop
    window = await driver.windows.get("7")
    async with window.frames(fps=15) as frames:
        first = await frames.latest()
        assert first.sequence == 1
        assert (await first.image(max_size=(16, 8))).data == b"payload"
        with pytest.raises(TimeoutError):
            async with asyncio.timeout(0.02):
                await frames.next()
        service.advance.set()
        async for frame in frames:
            assert frame.sequence > first.sequence
            break
    await asyncio.wait_for(service.released.wait(), 1)
    with pytest.raises(ConnectionError):
        await frames.latest()
