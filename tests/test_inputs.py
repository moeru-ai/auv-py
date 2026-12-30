"""Exercise foreground and window targeting without any desktop input."""

from collections.abc import AsyncIterator

import pytest
from grpc import aio

from auv import Client, create_mock_transport
from auv.api.driver.v1 import geometry_pb2 as geo
from auv.api.driver.v1 import input_pb2 as pb
from auv.api.driver.v1 import input_pb2_grpc, window_service_pb2_grpc
from auv.api.driver.v1 import window_pb2 as win

RECEIPT = pb.InputActionResult(selected_path=pb.INPUT_DELIVERY_PATH_NOOP)


class Desktop(input_pb2_grpc.InputServiceServicer, window_service_pb2_grpc.WindowServiceServicer):
    def __init__(self) -> None:
        self.window = win.Window(
            ref=win.WindowRef(window_id="editor"),
            process_id=7,
            frame=geo.ScreenRect(x=100, y=-100, width=200, height=300),
        )
        self.keyboard: list[pb.KeyboardInput] = []
        self.clicks: list[pb.ClickPointRequest] = []
        self.moves: list[pb.MoveMouseRequest] = []

    async def GetWindow(
        self, request: win.GetWindowRequest, context: aio.ServicerContext
    ) -> win.GetWindowResponse:
        assert request.window == self.window.ref
        return win.GetWindowResponse(window=self.window)

    async def PerformKeyboardInputs(
        self, request: pb.PerformKeyboardInputsRequest, context: aio.ServicerContext
    ) -> pb.PerformKeyboardInputsResponse:
        assert request.target.window.ref == self.window.ref
        assert request.target.window.process_id == 7
        assert len(request.inputs) == 1
        self.keyboard.extend(request.inputs)
        return pb.PerformKeyboardInputsResponse(actions=[RECEIPT])

    async def PressKeys(
        self, request: pb.PressKeysRequest, context: aio.ServicerContext
    ) -> pb.PressKeysResponse:
        assert request.target.foreground
        assert request.policy == pb.INPUT_POLICY_FOREGROUND_PREFERRED
        assert list(request.options.keys) == ["cmd", "+"]
        return pb.PressKeysResponse(action=RECEIPT)

    async def TypeText(
        self, request: pb.TypeTextRequest, context: aio.ServicerContext
    ) -> pb.TypeTextResponse:
        assert request.options.policy == pb.INPUT_POLICY_FOREGROUND_PREFERRED
        assert request.text == "abc"
        return pb.TypeTextResponse(action=RECEIPT)

    async def PasteText(
        self, request: pb.PasteTextRequest, context: aio.ServicerContext
    ) -> pb.PasteTextResponse:
        assert request.options.replace_existing and request.text == "xyz"
        return pb.PasteTextResponse(action=RECEIPT)

    async def ClickPoint(
        self, request: pb.ClickPointRequest, context: aio.ServicerContext
    ) -> pb.ClickPointResponse:
        self.clicks.append(request)
        return pb.ClickPointResponse(action=RECEIPT)

    async def MoveMouse(
        self, request: pb.MoveMouseRequest, context: aio.ServicerContext
    ) -> AsyncIterator[pb.MoveMouseStreamResponse]:
        self.moves.append(request)
        assert request.curve.HasField("start") and request.HasField("options")
        assert request.mapping == pb.MouseCurveMapping(width=1, height=1)
        yield pb.MoveMouseStreamResponse(started=pb.MouseMotionStarted(planned_sample_count=1))
        yield pb.MoveMouseStreamResponse(
            completed=pb.MouseMotionCompleted(point=request.start.point, action=RECEIPT)
        )


async def test_desktop_input() -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop) as socket, Client(socket) as client:
        keyboard = client.keyboard
        mouse = client.mouse
        assert await keyboard.press("cmd++") == RECEIPT
        assert await keyboard.write("abc") == RECEIPT
        assert await keyboard.paste("xyz", replace_existing=True) == RECEIPT
        with pytest.raises(ValueError, match="window"):
            await keyboard.press("x", policy=pb.INPUT_POLICY_BACKGROUND_ONLY)
        with pytest.raises(ValueError, match="window"):
            await mouse.click(2, 3, policy=pb.INPUT_POLICY_BACKGROUND_ONLY)
        await mouse.click(-2, 3)
        [click] = desktop.clicks
        assert not click.HasField("window")
        assert click.position == geo.Position(screen=True, x=-2, y=3)
        assert click.options.policy == pb.INPUT_POLICY_UNSPECIFIED
        assert click.options.button == pb.MOUSE_BUTTON_LEFT
        assert (await mouse.move(-5, 3)).point == geo.ScreenPoint(x=-5, y=3)
        assert desktop.moves[0].target.foreground


async def test_window_input() -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop) as socket, Client(socket) as client:
        window = client.driver.windows.from_target("editor")
        keyboard = window.keyboard
        mouse = window.mouse
        assert await keyboard.press(["cmd", "l"], count=2, interval_ms=50) == RECEIPT
        assert await keyboard.write("abc", policy="background_only") == RECEIPT
        assert await keyboard.paste("xyz", replace_existing=True) == RECEIPT
        press, write, paste = desktop.keyboard
        assert press.press.options.count == 2
        assert press.press.options.interval.ToMilliseconds() == 50
        assert list(press.press.options.keys) == ["cmd", "l"]
        assert press.press.policy == pb.INPUT_POLICY_FOREGROUND_PREFERRED
        assert write.type_text.text == "abc"
        assert write.type_text.options.policy == pb.INPUT_POLICY_BACKGROUND_ONLY
        assert paste.paste_text.text == "xyz" and paste.paste_text.options.replace_existing
        await mouse.click(1, 2, button="right", count=2, policy=pb.INPUT_POLICY_BACKGROUND_ONLY)
        [click] = desktop.clicks
        assert click.position == geo.Position(window_id="editor", x=1, y=2)
        assert click.window == desktop.window.ref
        assert click.options.button == pb.MOUSE_BUTTON_RIGHT and click.options.click.count == 2
        assert click.options.policy == pb.INPUT_POLICY_BACKGROUND_ONLY
        assert (await mouse.move(2, 5)).point == geo.ScreenPoint(x=102, y=-95)
        assert desktop.moves[0].target.window == desktop.window


async def test_invalid_input_never_dispatched() -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop) as socket, Client(socket) as client:
        window = await client.driver.windows.get("editor")
        keyboard = window.keyboard
        mouse = window.mouse
        with pytest.raises(ValueError, match="interval"):
            await keyboard.press("a", count=2)
        with pytest.raises(ValueError, match="policy"):
            await keyboard.press("a", policy=pb.INPUT_POLICY_UNSPECIFIED)
        with pytest.raises(ValueError, match="count"):
            await mouse.click(1, 2, count=0)
        with pytest.raises(ValueError, match="outside"):
            await mouse.move(200, 0)
        desktop.window.process_id = 8
        with pytest.raises(RuntimeError, match="identity"):
            await mouse.move(5, 5)
        assert not desktop.keyboard and not desktop.clicks and not desktop.moves


async def test_window_shortcuts_use_window_coordinates_and_recipient() -> None:
    desktop = Desktop()
    async with create_mock_transport(desktop) as socket, Client(socket) as client:
        window = await client.windows.get("editor")
        await window.click(10, 20)
        [click] = desktop.clicks
        assert click.position == geo.Position(window_id="editor", x=10, y=20)
        assert click.window == desktop.window.ref
        assert await window.press("cmd+l", policy="background_only") == RECEIPT
        [action] = desktop.keyboard
        assert action.press.policy == pb.INPUT_POLICY_BACKGROUND_ONLY
        assert list(action.press.options.keys) == ["cmd", "l"]


async def test_move_does_not_hide_late_rpc_failures() -> None:
    import grpc

    class FailingMouse(input_pb2_grpc.InputServiceServicer):
        async def MoveMouse(
            self, request: pb.MoveMouseRequest, context: aio.ServicerContext
        ) -> AsyncIterator[pb.MoveMouseStreamResponse]:
            yield pb.MoveMouseStreamResponse(completed=pb.MouseMotionCompleted(action=RECEIPT))
            await context.abort(grpc.StatusCode.UNAVAILABLE, "connection lost")

    async with create_mock_transport(FailingMouse()) as socket, Client(socket) as client:
        with pytest.raises(aio.AioRpcError) as failure:
            await client.mouse.move(1, 2)
        assert failure.value.code() == grpc.StatusCode.UNAVAILABLE
