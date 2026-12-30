"""Runner RPC contract checks on a private Unix socket. No desktop or daemon required."""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from datetime import timedelta

import grpc
from google.protobuf.message import Message
from grpc import aio

from auv.api.driver.macos.v1 import media_control_pb2 as media
from auv.api.driver.macos.v1 import permission_pb2 as perms
from auv.api.driver.v1 import accessibility_pb2 as ax
from auv.api.driver.v1 import application_pb2 as app
from auv.api.driver.v1 import capture_stream_pb2 as stream
from auv.api.driver.v1 import input_pb2 as inputs
from auv.api.driver.v1 import overlay_pb2 as overlay
from auv.api.driver.v1 import recent_frames_pb2 as frames
from auv.api.driver.v1.capture_stream_pb2_grpc import CaptureStreamServiceServicer
from auv.api.driver.v1.input_pb2_grpc import InputServiceServicer
from auv.client import Client
from auv.driver import Driver
from auv.geometry import Position, ScreenPoint
from auv.mock import MockRouter, create_mock_transport


def _check_route(context: aio.ServicerContext, *, streaming: bool) -> None:
    metadata = context.invocation_metadata() or ()
    assert ("auv-device-id", "desktop") in metadata
    assert ("auv-run-id", "run") in metadata
    assert ("auv-runner-class", "auv.core.local") in metadata
    remaining = context.time_remaining()
    if streaming:
        assert remaining is None
    else:
        assert remaining is not None and 0 < remaining < 6


class Unary:
    """Register one expected method per request type and check both protobuf codecs."""

    def __init__(self) -> None:
        self.router = MockRouter()
        self.received: list[str] = []
        self.calls: list[tuple[Callable[[Driver], Awaitable[Message]], Message]] = []

    def expect(
        self, operation: Callable[[Driver], Awaitable[Message]], request: Message, reply: Message
    ) -> None:
        # Each generated unary method has its own request type, including parameterless calls.
        descriptor = request.DESCRIPTOR
        method = next(
            m
            for service in descriptor.file.services_by_name.values()
            for m in service.methods
            if m.input_type == descriptor
        )
        assert method.output_type == reply.DESCRIPTOR

        async def receive(actual: Message, context: aio.ServicerContext) -> Message:
            _check_route(context, streaming=False)
            self.received.append(method.full_name)
            assert actual == request
            return reply

        handler = grpc.unary_unary_rpc_method_handler(
            receive,
            request_deserializer=type(request).FromString,
            response_serializer=type(reply).SerializeToString,
        )
        self.router.server.add_generic_rpc_handlers(
            (
                grpc.method_handlers_generic_handler(
                    method.containing_service.full_name, {method.name: handler}
                ),
            )
        )
        self.calls.append((operation, reply))

    async def run(self) -> None:
        async with (
            create_mock_transport(router=self.router) as path,
            Client(path, device_id="desktop", run_id="run", timeout=5) as connected,
        ):
            for index, (operation, reply) in enumerate(self.calls, start=1):
                assert await operation(connected.driver) == reply
                assert len(self.received) == index


async def test_services() -> None:
    rpc = Unary()
    focus = ax.FocusTextRequest(query="search")
    rpc.expect(lambda d: d.accessibility.focus_text(focus), focus, ax.FocusTextResponse())
    activation = app.ActivateApplicationRequest(application_id="demo")
    rpc.expect(
        lambda d: d.applications.activate(activation),
        activation,
        app.ActivateApplicationResponse(requested_application_id="demo"),
    )
    show = overlay.ShowOverlayRequest(options=overlay.ShowOptions())
    rpc.expect(lambda d: d.overlay.show(show), show, overlay.ShowOverlayResponse())
    rpc.expect(
        lambda d: d.overlay.remove(),
        overlay.RemoveOverlayRequest(),
        overlay.RemoveOverlayResponse(),
    )
    rpc.expect(
        lambda d: d.macos.permissions.probe(),
        perms.ProbePermissionsRequest(),
        perms.ProbePermissionsResponse(),
    )
    rpc.expect(
        lambda d: d.macos.media.now_playing(),
        media.GetNowPlayingRequest(),
        media.GetNowPlayingResponse(),
    )
    rpc.expect(lambda d: d.macos.media.play(), media.PlayMediaRequest(), media.PlayMediaResponse())
    rpc.expect(
        lambda d: d.macos.media.pause(), media.PauseMediaRequest(), media.PauseMediaResponse()
    )
    rpc.expect(
        lambda d: d.macos.media.toggle_play_pause(),
        media.ToggleMediaPlaybackRequest(),
        media.ToggleMediaPlaybackResponse(),
    )
    rpc.expect(
        lambda d: d.macos.media.next_track(),
        media.SkipToNextTrackRequest(),
        media.SkipToNextTrackResponse(),
    )
    rpc.expect(
        lambda d: d.macos.media.previous_track(),
        media.SkipToPreviousTrackRequest(),
        media.SkipToPreviousTrackResponse(),
    )
    await rpc.run()


async def test_recording_and_buffers() -> None:
    rpc = Unary()
    lease = stream.StreamLeaseRef(lease_id="live")
    recording = stream.StreamRecordingRef(stream_recording_id="movie")
    opening = stream.OpenCaptureStreamRequest(profile=stream.StreamProfile(max_fps=24))
    rpc.expect(
        lambda d: d.capture_streams.open(opening),
        opening,
        stream.OpenCaptureStreamResponse(lease=lease),
    )
    start = stream.StartStreamRecordingRequest(stream=stream.StreamSelector(lease=lease))
    rpc.expect(
        lambda d: d.capture_streams.start_stream_recording(start),
        start,
        stream.StartStreamRecordingResponse(recording=recording),
    )
    get = stream.GetStreamRecordingRequest(recording=recording)
    rpc.expect(
        lambda d: d.capture_streams.get_stream_recording(get),
        get,
        stream.GetStreamRecordingResponse(),
    )
    stop = stream.StopStreamRecordingRequest(recording=recording)
    rpc.expect(
        lambda d: d.capture_streams.stop_stream_recording(stop),
        stop,
        stream.StopStreamRecordingResponse(),
    )
    close = stream.CloseCaptureStreamRequest(lease=lease)
    rpc.expect(lambda d: d.capture_streams.close(close), close, stream.CloseCaptureStreamResponse())
    ref = frames.FrameBufferRef(frame_buffer_id="history")
    create = frames.CreateFrameBufferRequest(target_fps=7, frame_capacity=16)
    rpc.expect(
        lambda d: d.frame_buffers.create(create),
        create,
        frames.CreateFrameBufferResponse(frame_buffer=ref),
    )
    recent = frames.ListRecentFramesRequest(frame_buffer=ref, after_sequence=9)
    rpc.expect(
        lambda d: d.frame_buffers.list_recent(recent),
        recent,
        frames.ListRecentFramesResponse(latest_sequence=10),
    )
    delete = frames.DeleteFrameBufferRequest(frame_buffer=ref)
    rpc.expect(lambda d: d.frame_buffers.delete(delete), delete, frames.DeleteFrameBufferResponse())
    await rpc.run()


async def test_input() -> None:
    rpc = Unary()
    point = ScreenPoint(x=10, y=32)
    rpc.expect(
        lambda d: d.input.get_pointer_position(),
        inputs.GetPointerPositionRequest(),
        inputs.GetPointerPositionResponse(point=point),
    )
    rpc.expect(
        lambda d: d.input.create_mouse(inputs.CreateMouseRequest()),
        inputs.CreateMouseRequest(),
        inputs.CreateMouseResponse(mouse=3),
    )
    down = inputs.MouseDownRequest(mouse=3, point=point)
    rpc.expect(lambda d: d.input.mouse_down(down), down, inputs.MouseDownResponse())
    drag = inputs.DragMouseRequest(movement=inputs.MoveMouseRequest(mouse=3))
    rpc.expect(lambda d: d.input.drag_mouse(drag), drag, inputs.DragMouseResponse(point=point))
    up = inputs.MouseUpRequest(mouse=3)
    rpc.expect(lambda d: d.input.mouse_up(up), up, inputs.MouseUpResponse())
    delete = inputs.DeleteMouseRequest(mouse=3)
    rpc.expect(lambda d: d.input.remove_mouse(delete), delete, inputs.DeleteMouseResponse())
    keys = inputs.PerformKeyboardInputsRequest(dry_run=True)
    rpc.expect(lambda d: d.input.keyboard(keys), keys, inputs.PerformKeyboardInputsResponse())
    keydown = inputs.KeyDownRequest(keys=["Shift"])
    rpc.expect(lambda d: d.input.key_down(keydown), keydown, inputs.KeyDownResponse(hold_id=4))
    keyup = inputs.KeyUpRequest(hold_id=4)
    rpc.expect(lambda d: d.input.key_up(keyup), keyup, inputs.KeyUpResponse())
    hold = inputs.HoldKeysRequest(keys=["A"], duration=timedelta(milliseconds=20))
    rpc.expect(lambda d: d.input.hold_keys(hold), hold, inputs.HoldKeysResponse())
    scroll = inputs.ScrollPointRequest(position=Position.window("window", 2, 3))
    rpc.expect(
        lambda d: d.input.scroll_point(scroll),
        scroll,
        inputs.ScrollPointResponse(screen_point=point),
    )
    typing = inputs.TypeTextOptions(replace_existing=True)
    rpc.expect(
        lambda d: d.input.type_text("你好", typing),
        inputs.TypeTextRequest(text="你好", options=typing),
        inputs.TypeTextResponse(),
    )
    paste = inputs.PasteTextOptions(replace_existing=True)
    rpc.expect(
        lambda d: d.input.paste_text("paste", paste),
        inputs.PasteTextRequest(text="paste", options=paste),
        inputs.PasteTextResponse(),
    )
    rpc.expect(
        lambda d: d.input.click(point),
        inputs.ClickPointRequest(position=Position.screen(10, 32)),
        inputs.ClickPointResponse(screen_point=point),
    )
    rpc.expect(
        lambda d: d.input.press_key("cmd++", settle_ms=75),
        inputs.PressKeysRequest(
            target=inputs.InputTarget(foreground=True),
            policy=inputs.INPUT_POLICY_FOREGROUND_PREFERRED,
            options=inputs.PressKeysOptions(keys=["cmd", "+"], settle=timedelta(milliseconds=75)),
        ),
        inputs.PressKeysResponse(),
    )
    await rpc.run()


async def test_explicit_targeting() -> None:
    rpc = Unary()
    keys = inputs.PressKeysRequest(dry_run=True, options=inputs.PressKeysOptions(keys=["Tab"]))
    rpc.expect(lambda d: d.input.press_keys(keys), keys, inputs.PressKeysResponse())
    target = Position.window("demo", 7, 8)
    options = inputs.ClickOptions(policy=inputs.INPUT_POLICY_FOREGROUND_PREFERRED)
    rpc.expect(
        lambda d: d.input.click(target, options),
        inputs.ClickPointRequest(position=target, options=options),
        inputs.ClickPointResponse(),
    )
    await rpc.run()


class Streams(CaptureStreamServiceServicer, InputServiceServicer):
    async def SubscribeFrames(
        self, request: stream.SubscribeFramesRequest, context: aio.ServicerContext
    ) -> AsyncIterator[stream.SubscribeFramesResponse]:
        _check_route(context, streaming=True)
        assert request.stream.lease.lease_id == "live"
        assert request.max_send_fps == 12 and request.include_capture_ref
        for skipped in (1, 3):
            yield stream.SubscribeFramesResponse(
                frame=stream.StreamFrame(skipped_since_last=skipped)
            )

    async def SubscribeVideo(
        self, request: stream.SubscribeVideoRequest, context: aio.ServicerContext
    ) -> AsyncIterator[stream.SubscribeVideoResponse]:
        _check_route(context, streaming=True)
        assert request.stream.lease.lease_id == "live"
        assert request.video.target_bitrate_kbps == 1500
        yield stream.SubscribeVideoResponse(
            config=stream.VideoConfig(coded_width=640, coded_height=480)
        )
        yield stream.SubscribeVideoResponse(
            chunk=stream.VideoChunk(timestamp_us=10, key=True, data=b"keyframe")
        )
        yield stream.SubscribeVideoResponse(chunk=stream.VideoChunk(timestamp_us=20, data=b"delta"))

    async def MoveMouse(
        self, request: inputs.MoveMouseRequest, context: aio.ServicerContext
    ) -> AsyncIterator[inputs.MoveMouseStreamResponse]:
        _check_route(context, streaming=True)
        assert request.mouse == 3
        yield inputs.MoveMouseStreamResponse(
            started=inputs.MouseMotionStarted(planned_sample_count=8)
        )
        yield inputs.MoveMouseStreamResponse(progress=inputs.MouseMotionProgress(sample_index=4))
        yield inputs.MoveMouseStreamResponse(
            completed=inputs.MouseMotionCompleted(point=ScreenPoint(x=5, y=7))
        )

    async def StreamMouseMotion(
        self,
        request_iterator: AsyncIterator[inputs.StreamMouseMotionRequest],
        context: aio.ServicerContext,
    ) -> AsyncIterator[inputs.StreamMouseMotionResponse]:
        _check_route(context, streaming=True)
        begin = await anext(request_iterator)
        assert begin.begin.mouse == 9
        yield inputs.StreamMouseMotionResponse(
            accepted=inputs.StreamMouseMotionAccepted(next_sequence=1)
        )
        append = await anext(request_iterator)
        assert append.append.sequence == 1
        yield inputs.StreamMouseMotionResponse(progress=inputs.MouseMotionProgress(sample_index=7))
        finish = await anext(request_iterator)
        assert finish.HasField("finish")
        assert await anext(request_iterator, None) is None
        yield inputs.StreamMouseMotionResponse(
            completed=inputs.MouseMotionCompleted(point=ScreenPoint(x=6, y=7))
        )


async def test_subscriptions() -> None:
    async with (
        asyncio.timeout(5),
        create_mock_transport(Streams()) as path,
        Client(path, device_id="desktop", run_id="run") as client,
    ):
        capture = client.driver.capture_streams
        selector = stream.StreamSelector(lease=stream.StreamLeaseRef(lease_id="live"))
        frames_call = capture.subscribe_frames(
            stream.SubscribeFramesRequest(
                stream=selector, max_send_fps=12, include_capture_ref=True
            )
        )
        assert [message.frame.skipped_since_last async for message in frames_call] == [1, 3]
        video_call = capture.subscribe_video(
            stream.SubscribeVideoRequest(
                stream=selector, video=stream.VideoProfile(target_bitrate_kbps=1500)
            )
        )
        config, first, second = [message async for message in video_call]
        assert (config.config.coded_width, config.config.coded_height) == (640, 480)
        assert first.chunk.key and first.chunk.data == b"keyframe"
        assert not second.chunk.key and second.chunk.data == b"delta"
        assert first.chunk.timestamp_us < second.chunk.timestamp_us


async def test_mouse_streaming() -> None:
    async with (
        asyncio.timeout(5),
        create_mock_transport(Streams()) as path,
        Client(path, device_id="desktop", run_id="run") as client,
    ):
        device = client.driver.input
        movement = device.move_mouse(inputs.MoveMouseRequest(mouse=3))
        begin, progress, end = [update async for update in movement]
        assert begin.started.planned_sample_count == 8
        assert progress.progress.sample_index == 4
        assert end.completed.point == ScreenPoint(x=5, y=7)

        duplex = device.stream_mouse_motion()
        await duplex.write(
            inputs.StreamMouseMotionRequest(begin=inputs.StreamMouseMotionBegin(mouse=9))
        )
        # Reading before the next write catches implementations buffering until half-close.
        assert (await duplex.read()).accepted.next_sequence == 1
        await duplex.write(
            inputs.StreamMouseMotionRequest(append=inputs.StreamMouseMotionAppend(sequence=1))
        )
        assert (await duplex.read()).progress.sample_index == 7
        await duplex.write(inputs.StreamMouseMotionRequest(finish=inputs.StreamMouseMotionFinish()))
        await duplex.done_writing()
        assert (await duplex.read()).completed.point == ScreenPoint(x=6, y=7)
        assert await duplex.read() is aio.EOF
