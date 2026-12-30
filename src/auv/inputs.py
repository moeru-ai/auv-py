"""Keyboard and mouse actions bound to one desktop or window."""

from __future__ import annotations

import asyncio
import math
from collections.abc import Sequence
from typing import TYPE_CHECKING, Literal, TypeAlias

from .api.driver.v1 import geometry_pb2 as geo
from .api.driver.v1 import input_pb2 as pb
from .input_helpers import split_key_combination

if TYPE_CHECKING:
    from .driver import Driver
    from .windows import WindowClient


Policy: TypeAlias = (
    Literal["background_only", "background_preferred", "foreground_preferred"] | pb.InputPolicy
)
_POLICIES = {
    "background_only": pb.INPUT_POLICY_BACKGROUND_ONLY,
    "background_preferred": pb.INPUT_POLICY_BACKGROUND_PREFERRED,
    "foreground_preferred": pb.INPUT_POLICY_FOREGROUND_PREFERRED,
}


def _policy(value: Policy) -> pb.InputPolicy:
    if isinstance(value, str):
        try:
            return _POLICIES[value]
        except KeyError as exc:
            raise ValueError(f"Unknown input policy {value!r}") from exc
    if value not in _POLICIES.values():
        raise ValueError(f"Unknown input policy {value!r}")
    return value


class Keyboard:
    """Use the foreground control on a desktop, or target the bound window.

    Window actions prefer foreground delivery and can change focus. Use
    "background_only" to disallow foreground fallback. Returned
    receipts describe delivery, not the application's resulting state.
    """

    def __init__(self, driver: Driver, window: WindowClient | None = None) -> None:
        self._driver = driver
        self._window = window

    def _keyboard_policy(self, value: Policy) -> pb.InputPolicy:
        policy = _policy(value)
        if self._window is None and policy != pb.INPUT_POLICY_FOREGROUND_PREFERRED:
            raise ValueError("Background keyboard delivery requires a target window")
        return policy

    async def press(
        self,
        keys: str | Sequence[str],
        *,
        count: int = 1,
        interval_ms: int = 0,
        policy: Policy = "foreground_preferred",
    ) -> pb.InputActionResult:
        """Press a chord such as 'cmd+l'. Repeats require a positive interval_ms."""
        policy = self._keyboard_policy(policy)
        if not 1 <= count <= 255:
            raise ValueError("count must be between 1 and 255")
        if (count == 1 and interval_ms != 0) or (count > 1 and interval_ms <= 0):
            raise ValueError("interval_ms must be positive for repeats and zero otherwise")
        chord = split_key_combination(keys) if isinstance(keys, str) else list(keys)
        if not chord or any(not key.strip() for key in chord):
            raise ValueError("A key combination cannot be empty")
        options = pb.PressKeysOptions(count=count)
        if interval_ms:
            options.interval.FromMilliseconds(interval_ms)
        if self._window is not None:
            return await self._window.press_keys(chord, options, policy=policy)
        options.keys.extend(chord)
        response = await self._driver.input.press_keys(
            pb.PressKeysRequest(
                options=options, policy=policy, target=pb.InputTarget(foreground=True)
            )
        )
        if not response.HasField("action"):
            raise ValueError("PressKeys omitted delivery receipt")
        return response.action

    async def write(
        self,
        text: str,
        *,
        replace_existing: bool = False,
        policy: Policy = "foreground_preferred",
    ) -> pb.InputActionResult:
        """Type text without requesting a clipboard fallback."""
        policy = self._keyboard_policy(policy)
        options = pb.TypeTextOptions(replace_existing=replace_existing, policy=policy)
        if self._window is not None:
            return await self._window.type_text(text, options)
        response = await self._driver.input.type_text(text, options)
        if not response.HasField("action"):
            raise ValueError("TypeText omitted delivery receipt")
        return response.action

    async def paste(
        self,
        text: str,
        *,
        replace_existing: bool = False,
        policy: Policy = "foreground_preferred",
    ) -> pb.InputActionResult:
        """Paste via the clipboard, optionally replacing the existing content."""
        policy = self._keyboard_policy(policy)
        options = pb.PasteTextOptions(replace_existing=replace_existing)
        if self._window is not None:
            return await self._window.paste_text(text, options, policy=policy)
        response = await self._driver.input.paste_text(text, options)
        if not response.HasField("action"):
            raise ValueError("PasteText omitted delivery receipt")
        return response.action


_BUTTONS = {
    "left": pb.MOUSE_BUTTON_LEFT,
    "middle": pb.MOUSE_BUTTON_MIDDLE,
    "right": pb.MOUSE_BUTTON_RIGHT,
}


class Mouse:
    """Coordinates are logical points relative to the desktop or bound window."""

    def __init__(self, driver: Driver, window: WindowClient | None = None) -> None:
        self._driver = driver
        self._window = window

    async def click(
        self,
        x: float,
        y: float,
        *,
        button: Literal["left", "middle", "right"] = "left",
        count: int = 1,
        policy: Policy | None = None,
    ) -> pb.ClickPointResponse:
        """Click in the foreground globally. Window clicks prefer background delivery."""
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Coordinates must be finite")
        if not 1 <= count <= 255:
            raise ValueError("count must be between 1 and 255")
        if button not in _BUTTONS:
            raise ValueError("Expected left, middle or right mouse button")
        options = pb.ClickOptions(
            button=_BUTTONS[button],
            click=pb.Click(count=count),
            policy=_policy(policy) if policy is not None else None,
        )
        if self._window is not None:
            return await self._window._click_at((x, y), options)
        if policy is not None:
            raise ValueError("Click policy requires a target window")
        return await self._driver.input.click((x, y), options)

    async def move(self, x: float, y: float) -> pb.MouseMotionCompleted:
        """Move directly to a point and wait for the Runner's completion event."""
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Coordinates must be finite")
        target = pb.InputTarget(foreground=True)
        if self._window is not None:
            # MoveMouse always consumes screen points. Re-read the origin and ensure
            # the observed window ID has not been recycled by another process.
            current = await self._window.refresh()
            pid = self._window.process_id
            if (
                current.ref.window_id != self._window.id
                or not current.process_id
                or (pid and pid != current.process_id)
            ):
                raise RuntimeError("Window identity changed before mouse movement")
            if not (0 <= x < current.frame.width and 0 <= y < current.frame.height):
                raise ValueError("Point outside window frame")
            x, y = x + current.frame.x, y + current.frame.y
            target.window.CopyFrom(current)
        # Match auv_driver::MoveMouseRequest::direct with a zero-segment path.
        request = pb.MoveMouseRequest(
            target=target,
            start=pb.MouseStart(point=geo.ScreenPoint(x=x, y=y)),
            curve=pb.MouseCurve(start=pb.MouseCurvePoint()),
            mapping=pb.MouseCurveMapping(width=1, height=1),
            options=pb.MouseMotionOptions(),
        )
        call = self._driver.input.move_mouse(request)
        try:
            # This is a one-shot action over a streaming RPC. Consume trailers before
            # returning so a late non-OK status is still visible to the caller.
            result = None
            async with asyncio.timeout(self._driver._client.timeout):
                async for event in call:
                    if event.HasField("completed"):
                        result = event.completed
            if result is None:
                raise ValueError("MoveMouse ended without a completion event")
            return result
        finally:
            call.cancel()
