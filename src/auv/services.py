"""Runner-bound operations. Long-lived streams stay open until cancelled or closed."""

from __future__ import annotations

from typing import TYPE_CHECKING

from grpc import aio

from .api.driver.macos.v1 import media_control_pb2, permission_pb2
from .api.driver.macos.v1.media_control_pb2_grpc import MediaServiceStub
from .api.driver.macos.v1.permission_pb2_grpc import PermissionServiceStub
from .api.driver.v1 import (
    accessibility_pb2,
    application_pb2,
    capture_stream_pb2,
    input_pb2,
    overlay_pb2,
    recent_frames_pb2,
)
from .api.driver.v1.accessibility_pb2_grpc import AccessibilityServiceStub
from .api.driver.v1.application_pb2_grpc import ApplicationServiceStub
from .api.driver.v1.capture_stream_pb2_grpc import CaptureStreamServiceStub
from .api.driver.v1.input_pb2_grpc import InputServiceStub
from .api.driver.v1.overlay_pb2_grpc import OverlayServiceStub
from .api.driver.v1.recent_frames_pb2_grpc import FrameBufferServiceStub
from .input_helpers import split_key_combination
from .windows import PointTarget, position_of

if TYPE_CHECKING:
    from .client import RunnerConnection


class _Service:
    def __init__(self, client: RunnerConnection) -> None:
        self._client = client


class Accessibility(_Service):
    async def focus_text(
        self, request: accessibility_pb2.FocusTextRequest
    ) -> accessibility_pb2.FocusTextResponse:
        client = self._client
        return await AccessibilityServiceStub(client.channel).FocusText(
            request, metadata=client.metadata, timeout=client.timeout
        )


class Application(_Service):
    async def activate(
        self, request: application_pb2.ActivateApplicationRequest
    ) -> application_pb2.ActivateApplicationResponse:
        client = self._client
        return await ApplicationServiceStub(client.channel).ActivateApplication(
            request, metadata=client.metadata, timeout=client.timeout
        )


class CaptureStream(_Service):
    async def open(
        self, request: capture_stream_pb2.OpenCaptureStreamRequest
    ) -> capture_stream_pb2.OpenCaptureStreamResponse:
        client = self._client
        return await CaptureStreamServiceStub(client.channel).OpenCaptureStream(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def close(
        self, request: capture_stream_pb2.CloseCaptureStreamRequest
    ) -> capture_stream_pb2.CloseCaptureStreamResponse:
        client = self._client
        return await CaptureStreamServiceStub(client.channel).CloseCaptureStream(
            request, metadata=client.metadata, timeout=client.timeout
        )

    def subscribe_frames(
        self, request: capture_stream_pb2.SubscribeFramesRequest
    ) -> aio.UnaryStreamCall[
        capture_stream_pb2.SubscribeFramesRequest, capture_stream_pb2.SubscribeFramesResponse
    ]:
        client = self._client
        return CaptureStreamServiceStub(client.channel).SubscribeFrames(
            request, metadata=client.metadata
        )

    def subscribe_video(
        self, request: capture_stream_pb2.SubscribeVideoRequest
    ) -> aio.UnaryStreamCall[
        capture_stream_pb2.SubscribeVideoRequest, capture_stream_pb2.SubscribeVideoResponse
    ]:
        client = self._client
        return CaptureStreamServiceStub(client.channel).SubscribeVideo(
            request, metadata=client.metadata
        )

    async def start_stream_recording(
        self, request: capture_stream_pb2.StartStreamRecordingRequest
    ) -> capture_stream_pb2.StartStreamRecordingResponse:
        client = self._client
        return await CaptureStreamServiceStub(client.channel).StartStreamRecording(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def stop_stream_recording(
        self, request: capture_stream_pb2.StopStreamRecordingRequest
    ) -> capture_stream_pb2.StopStreamRecordingResponse:
        client = self._client
        return await CaptureStreamServiceStub(client.channel).StopStreamRecording(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def get_stream_recording(
        self, request: capture_stream_pb2.GetStreamRecordingRequest
    ) -> capture_stream_pb2.GetStreamRecordingResponse:
        client = self._client
        return await CaptureStreamServiceStub(client.channel).GetStreamRecording(
            request, metadata=client.metadata, timeout=client.timeout
        )


class Input(_Service):
    async def get_pointer_position(self) -> input_pb2.GetPointerPositionResponse:
        client = self._client
        return await InputServiceStub(client.channel).GetPointerPosition(
            input_pb2.GetPointerPositionRequest(), metadata=client.metadata, timeout=client.timeout
        )

    async def create_mouse(
        self, request: input_pb2.CreateMouseRequest
    ) -> input_pb2.CreateMouseResponse:
        client = self._client
        return await InputServiceStub(client.channel).CreateMouse(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def remove_mouse(
        self, request: input_pb2.DeleteMouseRequest
    ) -> input_pb2.DeleteMouseResponse:
        client = self._client
        return await InputServiceStub(client.channel).DeleteMouse(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def mouse_down(self, request: input_pb2.MouseDownRequest) -> input_pb2.MouseDownResponse:
        client = self._client
        return await InputServiceStub(client.channel).MouseDown(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def mouse_up(self, request: input_pb2.MouseUpRequest) -> input_pb2.MouseUpResponse:
        client = self._client
        return await InputServiceStub(client.channel).MouseUp(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def drag_mouse(self, request: input_pb2.DragMouseRequest) -> input_pb2.DragMouseResponse:
        client = self._client
        return await InputServiceStub(client.channel).DragMouse(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def keyboard(
        self, request: input_pb2.PerformKeyboardInputsRequest
    ) -> input_pb2.PerformKeyboardInputsResponse:
        client = self._client
        return await InputServiceStub(client.channel).PerformKeyboardInputs(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def press_keys(self, request: input_pb2.PressKeysRequest) -> input_pb2.PressKeysResponse:
        client = self._client
        return await InputServiceStub(client.channel).PressKeys(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def key_down(self, request: input_pb2.KeyDownRequest) -> input_pb2.KeyDownResponse:
        client = self._client
        return await InputServiceStub(client.channel).KeyDown(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def key_up(self, request: input_pb2.KeyUpRequest) -> input_pb2.KeyUpResponse:
        client = self._client
        return await InputServiceStub(client.channel).KeyUp(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def hold_keys(self, request: input_pb2.HoldKeysRequest) -> input_pb2.HoldKeysResponse:
        client = self._client
        return await InputServiceStub(client.channel).HoldKeys(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def scroll_point(
        self, request: input_pb2.ScrollPointRequest
    ) -> input_pb2.ScrollPointResponse:
        client = self._client
        return await InputServiceStub(client.channel).ScrollPoint(
            request, metadata=client.metadata, timeout=client.timeout
        )

    def move_mouse(
        self, request: input_pb2.MoveMouseRequest
    ) -> aio.UnaryStreamCall[input_pb2.MoveMouseRequest, input_pb2.MoveMouseStreamResponse]:
        client = self._client
        return InputServiceStub(client.channel).MoveMouse(request, metadata=client.metadata)

    def stream_mouse_motion(
        self,
    ) -> aio.StreamStreamCall[
        input_pb2.StreamMouseMotionRequest, input_pb2.StreamMouseMotionResponse
    ]:
        client = self._client
        return InputServiceStub(client.channel).StreamMouseMotion(metadata=client.metadata)

    async def type_text(
        self, text: str, options: input_pb2.TypeTextOptions | None = None
    ) -> input_pb2.TypeTextResponse:
        client = self._client
        return await InputServiceStub(client.channel).TypeText(
            input_pb2.TypeTextRequest(text=text, options=options),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def paste_text(
        self, text: str, options: input_pb2.PasteTextOptions | None = None
    ) -> input_pb2.PasteTextResponse:
        client = self._client
        return await InputServiceStub(client.channel).PasteText(
            input_pb2.PasteTextRequest(text=text, options=options),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def click(
        self,
        target: PointTarget,
        options: input_pb2.ClickOptions | None = None,
    ) -> input_pb2.ClickPointResponse:
        position = position_of(target)
        client = self._client
        return await InputServiceStub(client.channel).ClickPoint(
            input_pb2.ClickPointRequest(position=position, options=options),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def press_key(
        self, combination: str, *, settle_ms: int | None = None
    ) -> input_pb2.PressKeysResponse:
        """Send a foreground shortcut. Use press_keys for explicit targeting."""
        request = input_pb2.PressKeysRequest(policy=input_pb2.INPUT_POLICY_FOREGROUND_PREFERRED)
        request.target.foreground = True
        request.options.keys.extend(split_key_combination(combination))
        if settle_ms is not None:
            if settle_ms < 0:
                raise ValueError("settle_ms cannot be negative")
            request.options.settle.FromMilliseconds(settle_ms)
        return await self.press_keys(request)


class Overlay(_Service):
    async def show(
        self, request: overlay_pb2.ShowOverlayRequest
    ) -> overlay_pb2.ShowOverlayResponse:
        client = self._client
        return await OverlayServiceStub(client.channel).ShowOverlay(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def remove(self) -> overlay_pb2.RemoveOverlayResponse:
        client = self._client
        return await OverlayServiceStub(client.channel).RemoveOverlay(
            overlay_pb2.RemoveOverlayRequest(), metadata=client.metadata, timeout=client.timeout
        )


class FrameBuffer(_Service):
    async def create(
        self, request: recent_frames_pb2.CreateFrameBufferRequest
    ) -> recent_frames_pb2.CreateFrameBufferResponse:
        client = self._client
        return await FrameBufferServiceStub(client.channel).CreateFrameBuffer(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def list_recent(
        self, request: recent_frames_pb2.ListRecentFramesRequest
    ) -> recent_frames_pb2.ListRecentFramesResponse:
        client = self._client
        return await FrameBufferServiceStub(client.channel).ListRecentFrames(
            request, metadata=client.metadata, timeout=client.timeout
        )

    async def delete(
        self, request: recent_frames_pb2.DeleteFrameBufferRequest
    ) -> recent_frames_pb2.DeleteFrameBufferResponse:
        client = self._client
        return await FrameBufferServiceStub(client.channel).DeleteFrameBuffer(
            request, metadata=client.metadata, timeout=client.timeout
        )


class Media(_Service):
    async def now_playing(self) -> media_control_pb2.GetNowPlayingResponse:
        client = self._client
        return await MediaServiceStub(client.channel).GetNowPlaying(
            media_control_pb2.GetNowPlayingRequest(),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def play(self) -> media_control_pb2.PlayMediaResponse:
        client = self._client
        return await MediaServiceStub(client.channel).PlayMedia(
            media_control_pb2.PlayMediaRequest(), metadata=client.metadata, timeout=client.timeout
        )

    async def pause(self) -> media_control_pb2.PauseMediaResponse:
        client = self._client
        return await MediaServiceStub(client.channel).PauseMedia(
            media_control_pb2.PauseMediaRequest(), metadata=client.metadata, timeout=client.timeout
        )

    async def toggle_play_pause(self) -> media_control_pb2.ToggleMediaPlaybackResponse:
        client = self._client
        return await MediaServiceStub(client.channel).ToggleMediaPlayback(
            media_control_pb2.ToggleMediaPlaybackRequest(),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def next_track(self) -> media_control_pb2.SkipToNextTrackResponse:
        client = self._client
        return await MediaServiceStub(client.channel).SkipToNextTrack(
            media_control_pb2.SkipToNextTrackRequest(),
            metadata=client.metadata,
            timeout=client.timeout,
        )

    async def previous_track(self) -> media_control_pb2.SkipToPreviousTrackResponse:
        client = self._client
        return await MediaServiceStub(client.channel).SkipToPreviousTrack(
            media_control_pb2.SkipToPreviousTrackRequest(),
            metadata=client.metadata,
            timeout=client.timeout,
        )


class Permission(_Service):
    async def probe(self) -> permission_pb2.ProbePermissionsResponse:
        client = self._client
        return await PermissionServiceStub(client.channel).ProbePermissions(
            permission_pb2.ProbePermissionsRequest(),
            metadata=client.metadata,
            timeout=client.timeout,
        )


class MacOS:
    def __init__(self, client: RunnerConnection) -> None:
        self.media = Media(client)
        self.permissions = Permission(client)
