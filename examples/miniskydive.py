"""MiniSkydive ea82529 adapter for one explicit macOS window.

Run in MiniSkydive's environment with auv-py installed. The sync provider
requires an initial await capture() and returns the last captured frame.
Use capture as the async fresh_frame_provider. No desktop fallback.
"""

import asyncio
import time

from grpc import aio
from skydive_agent.types import (  # ty: ignore[import-not-found]
    ActionCommand,
    ActionResult,
    ScreenFrame,
)

from auv import Driver, Frames
from auv.api.driver.v1 import capture_pb2, input_pb2, window_pb2
from auv.frames import WindowFrames


class WindowExecutor:
    def __init__(
        self, driver: Driver, window: window_pb2.Window, frames: Frames | WindowFrames | None = None
    ) -> None:
        if not window.ref.window_id or not window.process_id:
            raise ValueError("Select a window with a known owner")
        if frames and frames.window_id != window.ref.window_id:
            raise ValueError("Wrong stream target")
        self.frames = frames
        self.timings: list[dict[str, object]] = []
        self._sequence = 0
        self.driver = driver
        self.window_id = window.ref.window_id
        self.pid = window.process_id
        self._latest: ScreenFrame | None = None
        self._size = (0.0, 0.0)
        self.last_action: input_pb2.InputActionResult | None = None

    def current(self, seq: int) -> ScreenFrame:
        """Read a cached frame without blocking the runtime's event loop."""
        if self._latest is None:
            raise RuntimeError("Await capture(0) before starting the runtime")
        return self._latest

    async def capture(self, seq: int, *, verify: bool = False) -> ScreenFrame:
        """Fetch one bounded JPEG. A post-action request must not reuse an old frame."""
        started = time.monotonic_ns()
        record: dict[str, object] = {"seq": seq}
        ref = None
        if self.frames and not verify:
            try:
                # This example runs the daemon locally. On macOS both monotonic clocks
                # use mach_absolute_time. Static windows may produce no new frames.
                async with asyncio.timeout(None if self._latest is None else 0.12):
                    frame = await self.frames.latest(
                        after_sequence=self._sequence,
                        after_ns=started if self._latest is not None else None,
                    )
                if not frame.capture.ref.capture_id:
                    raise ValueError("Subscribe with include_capture_ref=True")
                self._sequence = frame.time.source_sequence
                stamp = frame.time
                source = (
                    stamp.source_time_ns
                    if stamp.HasField("source_time_ns")
                    else stamp.arrival_time_ns
                )
                timestamp = time.time() - (time.monotonic_ns() - source) / 1e9
                ref = frame.capture.ref
                self._size = (frame.capture.bounds.width, frame.capture.bounds.height)
                record.update(
                    source="stream", sequence=self._sequence, arrival_ns=stamp.arrival_time_ns
                )
            except TimeoutError:
                # Opening may itself be blocked in ScreenCaptureKit. Never start a
                # competing screenshot while waiting for the first stream frame.
                if self._latest is None:
                    raise
                record["fallback"] = "no fresh frame within 120 ms"
        if ref is None:
            shot = await self.driver.capture_window(self.window_id, max_stream_frame_age_ms=0)
            if shot.window.process_id != self.pid or shot.window.ref.window_id != self.window_id:
                raise RuntimeError("Capture target changed")
            if shot.capture.source != capture_pb2.CAPTURE_SOURCE_ONE_SHOT:
                raise RuntimeError("Expected an independent screenshot")
            ref = shot.capture.ref
            self._size = (shot.window.frame.width, shot.window.frame.height)
            timestamp = time.time()
            record["source"] = "verification" if verify else "one-shot"
        ready = time.monotonic_ns()
        image = await self.driver.get_image(ref, max_size=(1280, 800))
        record.update(
            capture_ms=(ready - started) / 1e6, image_ms=(time.monotonic_ns() - ready) / 1e6
        )
        self.timings.append(record)
        self._latest = ScreenFrame(image.data, image.width, image.height, seq=seq, ts=timestamp)
        return self._latest

    async def execute(self, cmd: ActionCommand, frame: ScreenFrame | None) -> ActionResult:
        self.last_action = None
        if cmd.verb in {"noop", "done", "say", "escalate"}:
            return ActionResult(cmd, simulated=True)
        if cmd.verb != "click" or cmd.args.get("button", "left") != "left":
            return ActionResult(cmd, ok=False, error="Only single left clicks are enabled")
        x, y = cmd.args.get("x"), cmd.args.get("y")
        # HistoryStore.save_frame wraps the same pixels in a new frame with a saved path.
        latest = self._latest
        if not (
            frame is not None
            and latest is not None
            and frame.ts == latest.ts
            and frame.jpeg_bytes is latest.jpeg_bytes
            and (frame.width, frame.height) == (latest.width, latest.height)
            and type(x) in (int, float)
            and type(y) in (int, float)
            and 0 <= x < frame.width
            and 0 <= y < frame.height
        ):
            return ActionResult(
                cmd, ok=False, error="Expected pixels from the current window frame"
            )
        start = time.perf_counter()
        try:
            target = await self.driver.get_window(self.window_id)
            size = (target.frame.width, target.frame.height)
            if target.process_id != self.pid or size != self._size or latest is not self._latest:
                return ActionResult(cmd, ok=False, error="Window or frame changed")
            checked = time.perf_counter()
            reply = await self.driver.click(
                self.window_id, x * size[0] / frame.width, y * size[1] / frame.height
            )
        except aio.AioRpcError as exc:
            return ActionResult(cmd, ok=False, error=f"Delivery unknown: {exc.code().name}")
        self.timings.append(
            {
                "get_window_ms": (checked - start) * 1000,
                "click_ms": (time.perf_counter() - checked) * 1000,
            }
        )
        action = self.last_action = reply.action
        ok = bool(
            action.attempts
            and action.attempts[-1].succeeded
            and action.attempts[-1].path
            == action.selected_path
            == input_pb2.INPUT_DELIVERY_PATH_WINDOW_TARGETED_MOUSE
        )
        return ActionResult(
            cmd,
            ok=ok,
            error=None if ok else "Missing successful window input receipt",
            elapsed_ms=(time.perf_counter() - start) * 1000,
        )
