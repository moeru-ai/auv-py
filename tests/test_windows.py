"""Window operations against a routed fake desktop."""

import asyncio
from collections.abc import AsyncIterator

import pytest
from grpc import aio

from auv import Client
from auv.api.driver.v1 import geometry_pb2 as geo
from auv.api.driver.v1 import input_pb2 as inputs
from auv.api.driver.v1 import input_pb2_grpc, text_recognition_pb2_grpc, window_service_pb2_grpc
from auv.api.driver.v1 import text_recognition_pb2 as text
from auv.api.driver.v1 import window_pb2 as win
from auv.api.driver.v1 import window_service_pb2 as service
from auv.mock import create_mock_transport
from auv.windows import ScrollStep


class Desktop(
    window_service_pb2_grpc.WindowServiceServicer,
    input_pb2_grpc.InputServiceServicer,
    text_recognition_pb2_grpc.TextServiceServicer,
):
    def __init__(self) -> None:
        self.window = win.Window(ref=win.WindowRef(window_id="7"), process_id=99)
        self.states: list[win.WindowStateTarget] = []
        self.velocities: list[float] = []
        self.lookups = 0

    async def ResolveWindow(
        self, request: win.ResolveWindowRequest, context: aio.ServicerContext
    ) -> win.ResolveWindowResponse:
        assert request.selector == win.WindowSelector(application_name="Notes", main_visible=True)
        return win.ResolveWindowResponse(window=self.window)

    async def GetWindow(
        self, request: win.GetWindowRequest, context: aio.ServicerContext
    ) -> win.GetWindowResponse:
        assert request.window == self.window.ref
        self.lookups += 1
        return win.GetWindowResponse(window=self.window)

    async def SetWindowState(
        self, request: service.SetWindowStateRequest, context: aio.ServicerContext
    ) -> service.SetWindowStateResponse:
        assert request.window == self.window.ref
        before = win.WindowState(is_maximized=not self.states, is_minimized=bool(self.states))
        self.states.append(request.state)
        return service.SetWindowStateResponse(
            result=service.WindowMutationResult(before_state=before)
        )

    async def PerformKeyboardInputs(
        self, request: inputs.PerformKeyboardInputsRequest, context: aio.ServicerContext
    ) -> inputs.PerformKeyboardInputsResponse:
        assert request.target.window == self.window
        press = request.inputs[0].press
        assert press.policy == inputs.INPUT_POLICY_FOREGROUND_PREFERRED
        assert list(press.options.keys) == ["cmd", "+"]
        return inputs.PerformKeyboardInputsResponse(actions=[inputs.InputActionResult()])

    async def ClickPoint(
        self, request: inputs.ClickPointRequest, context: aio.ServicerContext
    ) -> inputs.ClickPointResponse:
        assert request.position == geo.Position(screen=True, x=15, y=20)
        assert request.window == self.window.ref
        return inputs.ClickPointResponse()

    async def RecognizeText(
        self, request: text.RecognizeTextRequest, context: aio.ServicerContext
    ) -> text.RecognizeTextResponse:
        assert request.capture_ref.capture_id == "frame1"
        assert request.recognition_languages == ["en"]
        return text.RecognizeTextResponse(text="Notes")

    async def ScrollWindowUntil(
        self,
        request_iterator: AsyncIterator[inputs.ScrollWindowUntilRequest],
        context: aio.ServicerContext,
    ) -> AsyncIterator[inputs.ScrollWindowUntilResponse]:
        begin = (await anext(request_iterator)).begin
        assert begin.point == geo.Position(window_id="7", x=1, y=2)
        assert begin.window == self.window.ref and begin.HasField("end") and begin.await_decisions
        for i in range(1, 3):
            yield inputs.ScrollWindowUntilResponse(
                update=inputs.ScrollUntilUpdate(steps=i, awaiting_decision=True)
            )
            if (await anext(request_iterator)).decision.stop:
                yield inputs.ScrollWindowUntilResponse(
                    completed=inputs.ScrollUntilCompleted(steps=i)
                )
                return

    async def StreamWindowScroll(
        self,
        request_iterator: AsyncIterator[inputs.StreamWindowScrollRequest],
        context: aio.ServicerContext,
    ) -> AsyncIterator[inputs.StreamWindowScrollResponse]:
        begin = (await anext(request_iterator)).begin
        assert begin.point.window_id == "7"
        if begin.point.y == -1:
            yield inputs.StreamWindowScrollResponse(
                completed=inputs.StreamScrollCompleted(
                    reason=inputs.SCROLL_STREAM_STOP_REASON_LEASE_EXPIRED
                )
            )
            return
        async for request in request_iterator:
            if request.HasField("set_velocity"):
                self.velocities.append(request.set_velocity.velocity.delta_y_per_second)
            elif request.HasField("stop"):
                yield inputs.StreamWindowScrollResponse(
                    completed=inputs.StreamScrollCompleted(
                        reason=inputs.SCROLL_STREAM_STOP_REASON_STOPPED
                    )
                )
                return


async def test_window_identity_mutation_and_text() -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop) as socket, Client(socket) as client:
        windows = client.driver.windows
        with pytest.raises(ValueError, match="selector"):
            await windows.resolve(pid=1, app_name="Notes")
        window = await windows.resolve(app_name="Notes")
        with pytest.raises(ValueError, match="origin"):
            await window.set_frame()
        await window.minimize()
        bare = windows.from_target("7")
        await bare.minimize()
        await bare.unminimize()
        assert desktop.states == [
            win.WINDOW_STATE_TARGET_MINIMIZED,
            win.WINDOW_STATE_TARGET_MINIMIZED,
            win.WINDOW_STATE_TARGET_MAXIMIZED,
        ]
        await window.press_keys("cmd++")
        assert desktop.lookups == 0
        await bare.press_keys("cmd++")
        assert desktop.lookups == 1
        await window.click(text.TextMatch(bounds=geo.ScreenRect(x=10, y=10, width=10, height=20)))
        result = await client.driver.recognize_text("frame1", recognition_languages=["en"])
        assert result.text == "Notes"


async def test_scroll_decisions_and_velocity_renewal() -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop) as socket, Client(socket) as client:
        window = client.driver.windows.from_target("7")
        updates: list[inputs.ScrollUntilUpdate] = []
        begin = inputs.ScrollUntilBegin()
        result = await window.scroll_until(
            (1, 2), begin, on_update=updates.append, until=lambda u: u.steps == 2
        )
        assert result.steps == 2 and [u.steps for u in updates] == [1, 2]
        assert not begin.HasField("window")
        stream = inputs.StreamScrollBegin(point=geo.Position(x=1, y=2))
        stream.lease.FromMilliseconds(20)
        completed = await window.scroll_with([ScrollStep(velocity_y=50, hold_ms=25)], stream)
        assert completed.reason == inputs.SCROLL_STREAM_STOP_REASON_STOPPED
        assert desktop.velocities == [50, 50, 50]


async def test_lease_expiry_interrupts_waiting_step_producer() -> None:
    async def steps() -> AsyncIterator[ScrollStep]:
        await asyncio.Event().wait()
        yield ScrollStep()

    async with create_mock_transport(Desktop()) as socket, Client(socket) as client:
        window = client.driver.windows.from_target("7")
        stream = inputs.StreamScrollBegin(point=geo.Position(y=-1))
        async with asyncio.timeout(3):
            completed = await window.scroll_with(steps(), stream)
        assert completed.reason == inputs.SCROLL_STREAM_STOP_REASON_LEASE_EXPIRED


async def test_explicit_frontmost_matches_default() -> None:
    class Frontmost(window_service_pb2_grpc.WindowServiceServicer):
        async def ResolveWindow(
            self, request: win.ResolveWindowRequest, context: aio.ServicerContext
        ) -> win.ResolveWindowResponse:
            assert request.selector == win.WindowSelector(
                frontmost_application=True, main_visible=True
            )
            return win.ResolveWindowResponse(window=win.Window(ref=win.WindowRef(window_id="1")))

    async with create_mock_transport(Frontmost()) as socket, Client(socket) as client:
        assert (await client.driver.windows.resolve()).id == "1"
        assert (await client.driver.windows.resolve(frontmost=True)).id == "1"
