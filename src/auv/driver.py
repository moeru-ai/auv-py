"""Typed desktop operations on a routed AUV Runner."""

from __future__ import annotations

import asyncio
import math
from collections.abc import AsyncGenerator, Sequence
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Unpack

from . import services, windows
from .api.driver.v1 import (
    capture_pb2,
    capture_stream_pb2,
    display_pb2,
    geometry_pb2,
    input_pb2,
    window_pb2,
)
from .api.driver.v1 import text_recognition_pb2 as text
from .api.driver.v1.capture_pb2_grpc import CaptureServiceStub
from .api.driver.v1.capture_stream_pb2_grpc import CaptureStreamServiceStub
from .api.driver.v1.display_service_pb2_grpc import DisplayServiceStub
from .api.driver.v1.input_pb2_grpc import InputServiceStub
from .api.driver.v1.text_recognition_pb2_grpc import TextServiceStub
from .api.driver.v1.window_service_pb2_grpc import WindowServiceStub
from .api.image.v1 import image_pb2, region_pb2
from .captures import CaptureTarget, TextOptions, capture_ref_of
from .discovery import DiscoveredRunner, discover_runner
from .frames import WindowFrames
from .inputs import Keyboard, Mouse
from .invoke import Invoke

if TYPE_CHECKING:
    from .client import Route, RunnerConnection


def _window_ref(window_id: str) -> window_pb2.WindowRef:
    if not window_id:
        raise ValueError("A window ID is required")
    return window_pb2.WindowRef(window_id=window_id)


class Driver:
    """Use an open client for each operation. Input receipts describe delivery only."""

    def __init__(self, client: RunnerConnection) -> None:
        self._client = client
        self.invoke = Invoke(client)
        self.windows = windows.Windows(self)
        self.displays = windows.Displays(self)
        self.accessibility = services.Accessibility(client)
        self.applications = services.Application(client)
        self.input = services.Input(client)
        self.keyboard = Keyboard(self)
        self.mouse = Mouse(self)
        self.overlay = services.Overlay(client)
        self.capture_streams = services.CaptureStream(client)
        self.frame_buffers = services.FrameBuffer(client)
        self.macos = services.MacOS(client)
        self.captures = Captures(self)

    @property
    def route(self) -> Route:
        return self._client.route

    async def recognize_text(
        self,
        source: CaptureTarget | capture_pb2.ImageFrame,
        **options: Unpack[TextOptions],
    ) -> text.RecognizeTextResponse:
        client = self._client
        request = text.RecognizeTextRequest(**options)
        if isinstance(source, capture_pb2.ImageFrame):
            request.image.CopyFrom(source)
        else:
            request.capture_ref.CopyFrom(capture_ref_of(source))
        return await TextServiceStub(client.channel).RecognizeText(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def discover(self) -> DiscoveredRunner:
        return await discover_runner(self._client)

    async def list_windows(
        self, *, exclude_minimized: bool = False, exclude_other_desktops: bool = False
    ) -> list[window_pb2.Window]:
        """List windows on the selected device, retaining optional platform state."""
        client = self._client
        request = window_pb2.ListWindowsRequest(
            exclude_minimized=exclude_minimized, exclude_other_desktops=exclude_other_desktops
        )
        response = await WindowServiceStub(client.channel).ListWindows(
            request, metadata=client.metadata, timeout=client.timeout
        )
        return list(response.windows)

    async def get_window(self, window_id: str) -> window_pb2.Window:
        """Refresh a window by its device-local identifier."""
        client = self._client
        request = window_pb2.GetWindowRequest(window=_window_ref(window_id))
        response = await WindowServiceStub(client.channel).GetWindow(
            request, metadata=client.metadata, timeout=client.timeout
        )
        if not response.HasField("window"):
            raise ValueError("GetWindow returned no window")
        return response.window

    async def list_displays(self) -> list[display_pb2.Display]:
        """List the selected device's displays and their logical frames."""
        client = self._client
        response = await DisplayServiceStub(client.channel).ListDisplays(
            display_pb2.ListDisplaysRequest(), metadata=client.metadata, timeout=client.timeout
        )
        return list(response.displays)

    @asynccontextmanager
    async def window_frames(
        self,
        window_id: str,
        *,
        include_capture_ref: bool = False,
        max_send_fps: int = 0,
        resolution: capture_pb2.CaptureResolution = capture_pb2.CAPTURE_RESOLUTION_NATIVE,
    ) -> AsyncGenerator[WindowFrames]:
        """Subscribe to a window. Exiting cancels the RPC and releases its lease.

        The Runner sends metadata by default. Opt into stored references to use get_image.
        """
        if not 0 <= max_send_fps <= 120:
            raise ValueError("max_send_fps must be in 0..120")
        client = self._client
        request = capture_stream_pb2.SubscribeFramesRequest(
            max_send_fps=max_send_fps,
            include_capture_ref=include_capture_ref,
        )
        request.profile.resolution = resolution
        request.stream.target.window.CopyFrom(_window_ref(window_id))
        call = CaptureStreamServiceStub(client.channel).SubscribeFrames(
            request, metadata=client.metadata
        )
        reader = WindowFrames(window_id, client.timeout)
        task = asyncio.create_task(reader._receive(call))
        try:
            yield reader
        finally:
            call.cancel()
            task.cancel()
            reader._finish()
            await asyncio.gather(task, return_exceptions=True)

    async def capture_window(
        self,
        window_id: str,
        *,
        resolution: capture_pb2.CaptureResolution = capture_pb2.CAPTURE_RESOLUTION_NATIVE,
        max_stream_frame_age_ms: int | None = None,
    ) -> capture_pb2.CaptureWindowResponse:
        """Capture a window. Pass response.capture.ref to get_image to fetch pixels."""
        client = self._client
        request = capture_pb2.CaptureWindowRequest(
            window=_window_ref(window_id), resolution=resolution
        )
        if max_stream_frame_age_ms is not None:
            if max_stream_frame_age_ms < 0:
                raise ValueError("Max frame age cannot be negative")
            request.max_stream_frame_age.FromMilliseconds(max_stream_frame_age_ms)
        return await WindowServiceStub(client.channel).CaptureWindow(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def capture_display(
        self,
        display_id: str | None = None,
        *,
        resolution: capture_pb2.CaptureResolution = capture_pb2.CAPTURE_RESOLUTION_NATIVE,
    ) -> capture_pb2.CaptureDisplayResponse:
        """Capture a display by ID, defaulting to the primary display."""
        client = self._client
        request = capture_pb2.CaptureDisplayRequest(resolution=resolution)
        if display_id is not None:
            if not display_id:
                raise ValueError("A display ID cannot be empty")
            request.selector.display.display_id = display_id
        return await DisplayServiceStub(client.channel).CaptureDisplay(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def get_image(
        self,
        ref: capture_pb2.CaptureRef,
        *,
        encoding: image_pb2.ImageEncoding = image_pb2.IMAGE_ENCODING_JPEG,
        max_size: tuple[int, int] | None = None,
        region: region_pb2.RelativeRect | None = None,
        screen_region: geometry_pb2.ScreenRect | None = None,
    ) -> image_pb2.EncodedImage:
        """Fetch capture bytes from this Runner, optionally fitting inside (width, height)."""
        if not ref.capture_id:
            raise ValueError("A capture ID is required")
        client = self._client
        if region is not None and screen_region is not None:
            raise ValueError("Choose either region or screen_region")
        request = capture_pb2.GetCaptureImageRequest(
            capture=ref, encoding=encoding, region=region, screen_region=screen_region
        )
        if max_size is not None:
            width, height = max_size
            if width <= 0 or height <= 0:
                raise ValueError("Image bounds must be positive")
            request.max_size.width = width
            request.max_size.height = height
        response = await CaptureServiceStub(client.channel).GetCaptureImage(
            request, metadata=client.metadata, timeout=client.timeout
        )
        if not response.HasField("image"):
            raise ValueError("GetCaptureImage returned no image")
        return response.image

    async def click(
        self,
        window_id: str,
        x: float,
        y: float,
        *,
        count: int = 1,
        policy: input_pb2.InputPolicy = input_pb2.INPUT_POLICY_BACKGROUND_ONLY,
        strategy: input_pb2.WindowClickStrategy = input_pb2.WINDOW_CLICK_STRATEGY_PID_TARGETED,
    ) -> input_pb2.ClickPointResponse:
        """Left-click in logical window points. Defaults to macOS PID-targeted background input."""
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Click coordinates must be finite")
        if not 1 <= count <= 255:
            raise ValueError("Click count must be between 1 and 255")
        client = self._client
        request = input_pb2.ClickPointRequest(
            window=_window_ref(window_id),
            position=geometry_pb2.Position(window_id=window_id, x=x, y=y),
            options=input_pb2.ClickOptions(
                button=input_pb2.MOUSE_BUTTON_LEFT,
                click=input_pb2.Click(count=count),
                policy=policy,
                window_strategy=strategy,
            ),
        )
        return await InputServiceStub(client.channel).ClickPoint(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def press_keys(
        self,
        window: window_pb2.Window,
        keys: Sequence[str],
        *,
        policy: input_pb2.InputPolicy = input_pb2.INPUT_POLICY_BACKGROUND_ONLY,
        dry_run: bool = False,
    ) -> input_pb2.PressKeysResponse:
        """Press one chord, e.g. ['ctrl', 'l'], against the observed window owner."""
        if not window.process_id:
            raise ValueError("An observed window with a process ID is required")
        if isinstance(keys, str) or not keys or any(not key.strip() for key in keys):
            raise ValueError("Pass one key combination as a non-empty sequence of key names")
        client = self._client
        # The Runner uses both identities to reject window IDs recycled by another process.
        recipient = window_pb2.Window(
            ref=_window_ref(window.ref.window_id), process_id=window.process_id
        )
        request = input_pb2.PressKeysRequest(
            target=input_pb2.InputTarget(window=recipient),
            options=input_pb2.PressKeysOptions(keys=keys),
            policy=policy,
            dry_run=dry_run,
        )
        return await InputServiceStub(client.channel).PressKeys(
            request, metadata=client.metadata, timeout=client.timeout
        )


class Captures:
    def __init__(self, driver: Driver) -> None:
        self._driver = driver

    async def image(
        self,
        capture: CaptureTarget,
        *,
        encoding: image_pb2.ImageEncoding = image_pb2.IMAGE_ENCODING_RGBA,
        max_size: tuple[int, int] | None = None,
        region: region_pb2.RelativeRect | None = None,
        screen_region: geometry_pb2.ScreenRect | None = None,
    ) -> image_pb2.EncodedImage:
        return await self._driver.get_image(
            capture_ref_of(capture),
            encoding=encoding,
            max_size=max_size,
            region=region,
            screen_region=screen_region,
        )
