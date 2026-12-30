"""Window-bound operations, displays and text recognition."""

from __future__ import annotations

import asyncio
import builtins
import inspect
import math
from collections.abc import (
    AsyncGenerator,
    AsyncIterable,
    AsyncIterator,
    Awaitable,
    Callable,
    Iterable,
    Sequence,
)
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, Unpack, overload

from grpc import aio

from .api.driver.v1 import capture_pb2 as cap
from .api.driver.v1 import display_pb2 as display
from .api.driver.v1 import geometry_pb2 as geo
from .api.driver.v1 import input_pb2 as inputs
from .api.driver.v1 import text_recognition_pb2 as text
from .api.driver.v1 import window_pb2 as win
from .api.driver.v1 import window_service_pb2 as service
from .api.driver.v1.display_service_pb2_grpc import DisplayServiceStub
from .api.driver.v1.input_pb2_grpc import InputServiceStub
from .api.driver.v1.window_service_pb2_grpc import WindowServiceStub
from .api.image.v1 import image_pb2
from .captures import Capture, Encoding, TextOptions, WindowCapture
from .frames import Frames
from .geometry import PointLike, Position, center
from .input_helpers import split_key_combination
from .inputs import Keyboard, Mouse, Policy
from .video import VideoStream, stream_video

if TYPE_CHECKING:
    from .driver import Driver


@dataclass(frozen=True, slots=True)
class Display:
    """A display snapshot with operations bound to its device-local ID."""

    _driver: Driver
    raw: display.Display

    @property
    def display_id(self) -> str:
        return self.raw.display_id

    @property
    def name(self) -> str:
        return self.raw.name

    async def capture(
        self, *, resolution: cap.CaptureResolution = cap.CAPTURE_RESOLUTION_NATIVE
    ) -> Capture[cap.CaptureDisplayResponse]:
        return Capture(
            self._driver, await self._driver.capture_display(self.display_id, resolution=resolution)
        )

    async def screenshot(
        self, *, encoding: Encoding = "jpeg", max_size: tuple[int, int] | None = None
    ) -> image_pb2.EncodedImage:
        shot = await self.capture()
        return await shot.image(encoding=encoding, max_size=max_size)

    async def find_text(
        self, query: str, **options: Unpack[TextOptions]
    ) -> text.FindDisplayTextResponse:
        selector = display.DisplaySelector(display=display.DisplayRef(display_id=self.display_id))
        return await self._driver.displays.find_text(selector, query, **options)


class Displays:
    def __init__(self, driver: Driver) -> None:
        self._driver = driver

    async def __aiter__(self) -> AsyncIterator[Display]:
        """Bind every display from one snapshot to this Runner."""
        for item in await self.list():
            yield Display(self._driver, item)

    async def get(self, display_id: str | None = None) -> Display:
        """Bind a display by ID, defaulting to the primary display."""
        for item in await self.list():
            matches = item.primary if display_id is None else item.display_id == display_id
            if matches:
                return Display(self._driver, item)
        raise LookupError(f"Display not found: {display_id or 'primary'}")

    async def list(self) -> builtins.list[display.Display]:
        return await self._driver.list_displays()

    async def capture(
        self,
        selector: display.DisplaySelector | None = None,
        *,
        resolution: cap.CaptureResolution = cap.CAPTURE_RESOLUTION_NATIVE,
        max_stream_frame_age_ms: int | None = None,
    ) -> cap.CaptureDisplayResponse:
        client = self._driver._client
        request = cap.CaptureDisplayRequest(selector=selector, resolution=resolution)
        if max_stream_frame_age_ms is not None:
            if max_stream_frame_age_ms < 0:
                raise ValueError("Max frame age cannot be negative")
            request.max_stream_frame_age.FromMilliseconds(max_stream_frame_age_ms)
        return await DisplayServiceStub(client.channel).CaptureDisplay(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def capture_region(
        self,
        region: geo.ScreenRect,
        selector: display.DisplaySelector | None = None,
        *,
        resolution: cap.CaptureResolution = cap.CAPTURE_RESOLUTION_NATIVE,
    ) -> cap.CaptureDisplayRegionResponse:
        client = self._driver._client
        return await DisplayServiceStub(client.channel).CaptureDisplayRegion(
            cap.CaptureDisplayRegionRequest(
                region=region, selector=selector, resolution=resolution
            ),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def find_text(
        self, selector: display.DisplaySelector | None, query: str, **options: Unpack[TextOptions]
    ) -> text.FindDisplayTextResponse:
        client = self._driver._client
        return await DisplayServiceStub(client.channel).FindDisplayText(
            text.FindDisplayTextRequest(selector=selector, query=query, **options),
            metadata=client.metadata,
            timeout=client.timeout,
        )


class Windows:
    def __init__(self, driver: Driver) -> None:
        self._driver = driver
        self._before_minimize: dict[str, win.WindowStateTarget] = {}

    async def __aiter__(self) -> AsyncIterator[WindowClient]:
        """Iterate a single snapshot of windows."""
        for window in await self.list():
            yield window

    def from_target(self, target: str | win.WindowRef | win.Window | WindowClient) -> WindowClient:
        if isinstance(target, WindowClient):
            target = target.window
        if isinstance(target, str):
            target = win.WindowRef(window_id=target)
        if isinstance(target, win.WindowRef):
            target = win.Window(ref=target)
        return WindowClient(self._driver, target)

    async def get(self, target: str | win.WindowRef | win.Window | WindowClient) -> WindowClient:
        return self.from_target(await self.from_target(target).refresh())

    async def list(
        self, *, exclude_minimized: bool = False, exclude_other_desktops: bool = False
    ) -> builtins.list[WindowClient]:
        windows = await self._driver.list_windows(
            exclude_minimized=exclude_minimized, exclude_other_desktops=exclude_other_desktops
        )
        return [self.from_target(w) for w in windows]

    async def resolve(
        self,
        selector: win.WindowSelector | None = None,
        *,
        application_id: str | None = None,
        app_name: str | None = None,
        pid: int | None = None,
        frontmost: bool = False,
        title: str | None = None,
        title_contains: str | None = None,
    ) -> WindowClient:
        apps = sum(x is not None for x in (application_id, app_name, pid)) + frontmost
        titles = sum(x is not None for x in (title, title_contains))
        if apps > 1 or titles > 1 or (selector is not None and (apps or titles)):
            raise ValueError("Provide a selector or at most one app and one title criterion")
        if selector is None:
            selector = win.WindowSelector(
                application_id=application_id,
                application_name=app_name,
                process_id=pid,
                title_exact=title,
                title_contains=title_contains,
            )
            if frontmost or not apps:
                selector.frontmost_application = True
            if not titles:
                selector.main_visible = True
        client = self._driver._client
        response = await WindowServiceStub(client.channel).ResolveWindow(
            win.ResolveWindowRequest(selector=selector),
            metadata=client.metadata,
            timeout=client.timeout,
        )
        return self.from_target(response.window)


@dataclass(frozen=True)
class ScrollStep:
    velocity_x: float = 0
    velocity_y: float = 0
    hold_ms: float = 100


class ScrollStream:
    """Consume events until completion. Use aclose if leaving early."""

    def __init__(self, call: aio.StreamStreamCall) -> None:
        self._call = call
        self.events: AsyncIterator[inputs.StreamWindowScrollResponse] = call.__aiter__()

    async def set_velocity(self, velocity: inputs.ScrollVelocity) -> None:
        await self._call.write(
            inputs.StreamWindowScrollRequest(
                set_velocity=inputs.StreamScrollSetVelocity(velocity=velocity)
            )
        )

    async def stop(self) -> None:
        await self._call.write(inputs.StreamWindowScrollRequest(stop=inputs.StreamScrollStop()))

    async def cancel(self) -> None:
        await self._call.write(inputs.StreamWindowScrollRequest(cancel=inputs.StreamScrollCancel()))

    async def aclose(self) -> None:
        self._call.cancel()

    async def _completion(self) -> inputs.StreamScrollCompleted:
        async for response in self.events:
            if response.HasField("completed"):
                return response.completed
        raise ValueError("StreamWindowScroll ended without completion")


async def _steps(
    steps: Iterable[ScrollStep] | AsyncIterable[ScrollStep],
) -> AsyncIterator[ScrollStep]:
    if isinstance(steps, AsyncIterable):
        async for step in steps:
            yield step
    else:
        for step in steps:
            yield step


PointTarget = (
    PointLike
    | geo.Position
    | geo.WindowPoint
    | geo.ScreenPoint
    | tuple[float, float]
    | text.TextMatch
    | text.RecognizedText
    | inputs.ScrollUntilTextMatch
)


def position_of(point: PointTarget, window_id: str | None = None) -> geo.Position:
    """Explicit spaces take precedence. OCR bounds always refer to the screen."""
    if isinstance(point, geo.Position) and point.WhichOneof("coordinate_space"):
        return point
    if isinstance(point, (text.TextMatch, text.RecognizedText, inputs.ScrollUntilTextMatch)):
        if not point.HasField("bounds"):
            raise ValueError("Missing point target bounds")
        point = center(point.bounds)
    x, y = point if isinstance(point, tuple) else (point.x, point.y)
    if window_id is None or isinstance(point, geo.ScreenPoint):
        return Position.screen(x, y)
    return Position.window(window_id, x, y)


def _mutation(
    response: service.SetWindowStateResponse
    | service.SetWindowFrameResponse
    | service.FocusWindowResponse,
) -> service.WindowMutationResult:
    if not response.HasField("result"):
        raise ValueError(f"{type(response).__name__} omitted result")
    return response.result


SCROLL_UNTIL_DEFAULTS = {"max_steps": 50, "no_motion_confirmations": 2, "settle_ms": 400}


class WindowClient:
    def __init__(self, driver: Driver, window: win.Window) -> None:
        self._driver = driver
        self._client = driver._client
        self.window = window
        self.id = window.ref.window_id
        if not self.id:
            raise ValueError("Window omitted ref.window_id")
        self._ref = win.WindowRef(window_id=self.id)
        self.mouse = Mouse(driver, self)
        self.keyboard = Keyboard(driver, self)

    @property
    def raw(self) -> win.Window:
        """Original window snapshot. Use refresh() to request a new one."""
        return self.window

    @property
    def title(self) -> str:
        return self.window.title

    @property
    def application_name(self) -> str:
        return self.window.application_name

    @property
    def process_id(self) -> int:
        return self.window.process_id

    @asynccontextmanager
    async def frames(
        self, *, fps: int = 0, resolution: cap.CaptureResolution = cap.CAPTURE_RESOLUTION_NATIVE
    ) -> AsyncGenerator[Frames]:
        """Subscribe to frame references. Fetch pixels explicitly with frame.image()."""
        async with self._driver.window_frames(
            self.id, include_capture_ref=True, max_send_fps=fps, resolution=resolution
        ) as reader:
            yield Frames(self._driver, reader)

    def stream_video(
        self,
        *,
        codec: Literal["h264"] = "h264",
        max_size: tuple[int, int] | None = None,
        bitrate: int | None = None,
        fps: int | None = None,
        keyframe_interval: float | None = None,
    ) -> AbstractAsyncContextManager[VideoStream]:
        """Stream H.264 chunks. Bitrate uses kbps and keyframe_interval uses seconds."""
        return stream_video(
            self,
            codec=codec,
            max_size=max_size,
            bitrate=bitrate,
            fps=fps,
            keyframe_interval=keyframe_interval,
        )

    async def screenshot(
        self,
        *,
        encoding: Encoding = "jpeg",
        max_size: tuple[int, int] | None = None,
        resolution: cap.CaptureResolution = cap.CAPTURE_RESOLUTION_NATIVE,
        max_stream_frame_age_ms: int | None = None,
    ) -> image_pb2.EncodedImage:
        """Capture and explicitly fetch the encoded image in one call."""
        shot = await self.capture(
            resolution=resolution, max_stream_frame_age_ms=max_stream_frame_age_ms
        )
        return await shot.image(encoding=encoding, max_size=max_size)

    async def refresh(self) -> win.Window:
        return await self._driver.get_window(self.id)

    async def capture(
        self,
        *,
        resolution: cap.CaptureResolution = cap.CAPTURE_RESOLUTION_NATIVE,
        max_stream_frame_age_ms: int | None = None,
    ) -> WindowCapture:
        """Return a Runner-held capture. Use .raw for the original protobuf response."""
        raw = await self._driver.capture_window(
            self.id, resolution=resolution, max_stream_frame_age_ms=max_stream_frame_age_ms
        )
        return WindowCapture(self._driver, raw)

    async def find_text(
        self, query: str, **options: Unpack[TextOptions]
    ) -> text.FindWindowTextResponse:
        client = self._client
        return await WindowServiceStub(client.channel).FindWindowText(
            text.FindWindowTextRequest(window=self._ref, query=query, **options),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def set_frame(
        self, *, origin: geo.ScreenPoint | None = None, size: geo.LogicalSize | None = None
    ) -> service.WindowMutationResult:
        if origin is None and size is None:
            raise ValueError("Provide origin or size")
        client = self._client
        return _mutation(
            await WindowServiceStub(client.channel).SetWindowFrame(
                service.SetWindowFrameRequest(window=self._ref, origin=origin, size=size),
                metadata=client.metadata,
                timeout=client.timeout,
            )
        )

    async def set_position(self, origin: geo.ScreenPoint) -> service.WindowMutationResult:
        return await self.set_frame(origin=origin)

    async def set_size(self, size: geo.LogicalSize) -> service.WindowMutationResult:
        return await self.set_frame(size=size)

    async def focus(self) -> service.WindowMutationResult:
        """Request focus for this window."""
        return await self.set_focus()

    async def press(
        self,
        keys: str | Sequence[str],
        *,
        policy: Policy = "foreground_preferred",
    ) -> inputs.InputActionResult:
        """Press a single chord. The default may move focus to the window."""
        return await self.keyboard.press(keys, policy=policy)

    async def set_focus(self) -> service.WindowMutationResult:
        client = self._client
        return _mutation(
            await WindowServiceStub(client.channel).FocusWindow(
                service.FocusWindowRequest(window=self._ref),
                metadata=client.metadata,
                timeout=client.timeout,
            )
        )

    async def set_state(self, state: win.WindowStateTarget) -> service.WindowMutationResult:
        client = self._client
        return _mutation(
            await WindowServiceStub(client.channel).SetWindowState(
                service.SetWindowStateRequest(window=self._ref, state=state),
                metadata=client.metadata,
                timeout=client.timeout,
            )
        )

    async def maximize(self) -> service.WindowMutationResult:
        return await self.set_state(win.WINDOW_STATE_TARGET_MAXIMIZED)

    async def unmaximize(self) -> service.WindowMutationResult:
        return await self.set_state(win.WINDOW_STATE_TARGET_NORMAL)

    async def minimize(self) -> service.WindowMutationResult:
        result = await self.set_state(win.WINDOW_STATE_TARGET_MINIMIZED)
        if not result.before_state.is_minimized:
            self._driver.windows._before_minimize[self.id] = (
                win.WINDOW_STATE_TARGET_MAXIMIZED
                if result.before_state.is_maximized
                else win.WINDOW_STATE_TARGET_NORMAL
            )
        return result

    async def unminimize(self) -> service.WindowMutationResult:
        states = self._driver.windows._before_minimize
        result = await self.set_state(states.get(self.id, win.WINDOW_STATE_TARGET_NORMAL))
        states.pop(self.id, None)
        return result

    @overload
    async def click(
        self, target: PointTarget, *, options: inputs.ClickOptions | None = None
    ) -> inputs.ClickPointResponse: ...

    @overload
    async def click(
        self, target: PointTarget, options: inputs.ClickOptions | None, /
    ) -> inputs.ClickPointResponse: ...

    @overload
    async def click(
        self, x: float, y: float, /, *, options: inputs.ClickOptions | None = None
    ) -> inputs.ClickPointResponse: ...

    async def click(
        self,
        target: PointTarget | float,
        y: float | inputs.ClickOptions | None = None,
        *,
        options: inputs.ClickOptions | None = None,
    ) -> inputs.ClickPointResponse:
        """Click at (x, y) in logical window points or use an explicit point target."""
        if isinstance(target, (int, float)):
            if not isinstance(y, (int, float)):
                raise TypeError("Expected x and y coordinates")
            if options is None:
                return await self.mouse.click(target, y)
            target = (target, y)
        elif isinstance(y, inputs.ClickOptions) and options is None:
            options = y
        elif y is not None:
            raise TypeError("Expected a point and optional ClickOptions")
        return await self._click_at(target, options)

    async def _click_at(
        self, target: PointTarget, options: inputs.ClickOptions | None
    ) -> inputs.ClickPointResponse:
        client = self._client
        return await InputServiceStub(client.channel).ClickPoint(
            inputs.ClickPointRequest(
                window=self._ref, position=position_of(target, self.id), options=options
            ),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def _keyboard(self, action: inputs.KeyboardInput) -> inputs.InputActionResult:
        # Keep a known process identity so the Runner can reject reused window IDs.
        recipient = self.window if self.window.process_id else await self.refresh()
        client = self._client
        response = await InputServiceStub(client.channel).PerformKeyboardInputs(
            inputs.PerformKeyboardInputsRequest(
                target=inputs.InputTarget(window=recipient), inputs=[action]
            ),
            metadata=client.metadata,
            timeout=client.timeout,
        )
        if not response.actions:
            raise ValueError("PerformKeyboardInputs omitted action")
        return response.actions[0]

    async def press_keys(
        self,
        keys: str | Sequence[str],
        options: inputs.PressKeysOptions | None = None,
        *,
        policy: inputs.InputPolicy = inputs.INPUT_POLICY_FOREGROUND_PREFERRED,
    ) -> inputs.InputActionResult:
        press = inputs.KeyboardPress(
            options=options, policy=policy or inputs.INPUT_POLICY_FOREGROUND_PREFERRED
        )
        press.options.keys[:] = split_key_combination(keys) if isinstance(keys, str) else list(keys)
        return await self._keyboard(inputs.KeyboardInput(press=press))

    async def type_text(
        self, value: str, options: inputs.TypeTextOptions | None = None
    ) -> inputs.InputActionResult:
        request = inputs.TypeTextRequest(text=value, options=options)
        if not request.options.policy:
            request.options.policy = inputs.INPUT_POLICY_FOREGROUND_PREFERRED
        return await self._keyboard(inputs.KeyboardInput(type_text=request))

    async def paste_text(
        self,
        value: str,
        options: inputs.PasteTextOptions | None = None,
        *,
        policy: inputs.InputPolicy = inputs.INPUT_POLICY_FOREGROUND_PREFERRED,
    ) -> inputs.InputActionResult:
        paste = inputs.KeyboardPaste(
            text=value, options=options, policy=policy or inputs.INPUT_POLICY_FOREGROUND_PREFERRED
        )
        return await self._keyboard(inputs.KeyboardInput(paste_text=paste))

    async def scroll(
        self, point: PointTarget, scroll: inputs.Scroll, options: inputs.ScrollOptions | None = None
    ) -> inputs.ScrollWindowResponse:
        client = self._client
        return await WindowServiceStub(client.channel).ScrollWindow(
            inputs.ScrollWindowRequest(
                window=self._ref, point=position_of(point, self.id), scroll=scroll, options=options
            ),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def scroll_motion(
        self,
        point: PointTarget,
        motion: inputs.ScrollMotion,
        options: inputs.ScrollOptions | None = None,
    ) -> AsyncIterator[inputs.ScrollWindowWithMotionResponse]:
        client = self._client
        call = WindowServiceStub(client.channel).ScrollWindowWithMotion(
            inputs.ScrollWindowWithMotionRequest(
                window=self._ref, point=position_of(point, self.id), motion=motion, options=options
            ),
            metadata=client.metadata,
        )
        try:
            async for event in call:
                yield event
        finally:
            call.cancel()

    async def scroll_stream(self, begin: inputs.StreamScrollBegin) -> ScrollStream:
        client = self._client
        request = inputs.StreamWindowScrollRequest(begin=begin)
        request.begin.window.CopyFrom(self._ref)
        request.begin.point.CopyFrom(position_of(begin.point, self.id))
        call = WindowServiceStub(client.channel).StreamWindowScroll(metadata=client.metadata)
        try:
            await call.write(request)
            return ScrollStream(call)
        except BaseException:
            call.cancel()
            raise

    async def scroll_with(
        self,
        steps: Iterable[ScrollStep] | AsyncIterable[ScrollStep],
        begin: inputs.StreamScrollBegin,
    ) -> inputs.StreamScrollCompleted:
        stream = await self.scroll_stream(begin)

        async def send_steps() -> None:
            renew = max(begin.lease.ToNanoseconds() / 2e9, 0.001)
            async for step in _steps(steps):
                velocity = inputs.ScrollVelocity(
                    delta_x_per_second=step.velocity_x, delta_y_per_second=step.velocity_y
                )
                if not math.isfinite(step.hold_ms) or step.hold_ms < 0:
                    raise ValueError("hold_ms must be finite and non-negative")
                remaining = step.hold_ms / 1000
                while True:
                    await stream.set_velocity(velocity)
                    wait = min(remaining, renew)
                    await asyncio.sleep(wait)
                    remaining -= wait
                    if remaining <= 0:
                        break
            await stream.stop()

        # The Runner may end a lease while an async producer is awaiting its next step.
        completion = asyncio.create_task(stream._completion())
        sender = asyncio.create_task(send_steps())
        try:
            await asyncio.wait((completion, sender), return_when=asyncio.FIRST_COMPLETED)
            if completion.done():
                return completion.result()
            await sender
            return await completion
        finally:
            await stream.aclose()
            completion.cancel()
            sender.cancel()
            await asyncio.gather(completion, sender, return_exceptions=True)

    async def scroll_until(
        self,
        point: PointTarget,
        request: inputs.ScrollUntilBegin,
        *,
        on_update: Callable[[inputs.ScrollUntilUpdate], Awaitable[None] | None] | None = None,
        until: Callable[[inputs.ScrollUntilUpdate], Awaitable[bool] | bool] | None = None,
    ) -> inputs.ScrollUntilCompleted:
        client = self._client
        start = inputs.ScrollWindowUntilRequest(begin=request)
        start.begin.window.CopyFrom(self._ref)
        start.begin.point.CopyFrom(position_of(point, self.id))
        start.begin.await_decisions = until is not None
        if not start.begin.WhichOneof("condition"):
            start.begin.end.SetInParent()
        call = WindowServiceStub(client.channel).ScrollWindowUntil(metadata=client.metadata)
        try:
            await call.write(start)
            async for response in call:
                if response.HasField("completed"):
                    return response.completed
                if not response.HasField("update"):
                    continue
                update = response.update
                if on_update is not None:
                    result = on_update(update)
                    if inspect.isawaitable(result):
                        await result
                if update.awaiting_decision:
                    stop = until(update) if until is not None else True
                    if inspect.isawaitable(stop):
                        stop = await stop
                    await call.write(
                        inputs.ScrollWindowUntilRequest(
                            decision=inputs.ScrollUntilDecision(stop=stop)
                        )
                    )
            raise ValueError("ScrollWindowUntil ended without completion")
        finally:
            call.cancel()
