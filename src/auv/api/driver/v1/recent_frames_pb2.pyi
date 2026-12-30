import datetime

from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import capture_pb2 as _capture_pb2
from auv.api.driver.v1 import display_pb2 as _display_pb2
from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from auv.api.driver.v1 import window_pb2 as _window_pb2
from auv.api.image.v1 import image_pb2 as _image_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class FrameBufferRef(_message.Message):
    __slots__ = ("frame_buffer_id",)
    FRAME_BUFFER_ID_FIELD_NUMBER: _ClassVar[int]
    frame_buffer_id: str
    def __init__(self, frame_buffer_id: _Optional[str] = ...) -> None: ...

class DisplayCaptureTarget(_message.Message):
    __slots__ = ("selector",)
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    selector: _display_pb2.DisplaySelector
    def __init__(self, selector: _Optional[_Union[_display_pb2.DisplaySelector, _Mapping]] = ...) -> None: ...

class RegionCaptureTarget(_message.Message):
    __slots__ = ("region", "selector")
    REGION_FIELD_NUMBER: _ClassVar[int]
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    region: _geometry_pb2.ScreenRect
    selector: _display_pb2.DisplaySelector
    def __init__(self, region: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., selector: _Optional[_Union[_display_pb2.DisplaySelector, _Mapping]] = ...) -> None: ...

class CaptureTarget(_message.Message):
    __slots__ = ("window", "display", "region")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    display: DisplayCaptureTarget
    region: RegionCaptureTarget
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., display: _Optional[_Union[DisplayCaptureTarget, _Mapping]] = ..., region: _Optional[_Union[RegionCaptureTarget, _Mapping]] = ...) -> None: ...

class CreateFrameBufferRequest(_message.Message):
    __slots__ = ("target", "target_fps", "frame_capacity", "output_size")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    TARGET_FPS_FIELD_NUMBER: _ClassVar[int]
    FRAME_CAPACITY_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_SIZE_FIELD_NUMBER: _ClassVar[int]
    target: CaptureTarget
    target_fps: int
    frame_capacity: int
    output_size: _image_pb2.PixelSize
    def __init__(self, target: _Optional[_Union[CaptureTarget, _Mapping]] = ..., target_fps: _Optional[int] = ..., frame_capacity: _Optional[int] = ..., output_size: _Optional[_Union[_image_pb2.PixelSize, _Mapping]] = ...) -> None: ...

class CreateFrameBufferResponse(_message.Message):
    __slots__ = ("frame_buffer",)
    FRAME_BUFFER_FIELD_NUMBER: _ClassVar[int]
    frame_buffer: FrameBufferRef
    def __init__(self, frame_buffer: _Optional[_Union[FrameBufferRef, _Mapping]] = ...) -> None: ...

class RecentFrame(_message.Message):
    __slots__ = ("sequence", "frame")
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    FRAME_FIELD_NUMBER: _ClassVar[int]
    sequence: int
    frame: _capture_pb2.ImageFrame
    def __init__(self, sequence: _Optional[int] = ..., frame: _Optional[_Union[_capture_pb2.ImageFrame, _Mapping]] = ...) -> None: ...

class ListRecentFramesRequest(_message.Message):
    __slots__ = ("frame_buffer", "after_sequence")
    FRAME_BUFFER_FIELD_NUMBER: _ClassVar[int]
    AFTER_SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    frame_buffer: FrameBufferRef
    after_sequence: int
    def __init__(self, frame_buffer: _Optional[_Union[FrameBufferRef, _Mapping]] = ..., after_sequence: _Optional[int] = ...) -> None: ...

class ListRecentFramesResponse(_message.Message):
    __slots__ = ("frames", "latest_sequence", "dropped_frames", "pause")
    FRAMES_FIELD_NUMBER: _ClassVar[int]
    LATEST_SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    DROPPED_FRAMES_FIELD_NUMBER: _ClassVar[int]
    PAUSE_FIELD_NUMBER: _ClassVar[int]
    frames: _containers.RepeatedCompositeFieldContainer[RecentFrame]
    latest_sequence: int
    dropped_frames: int
    pause: FrameBufferPause
    def __init__(self, frames: _Optional[_Iterable[_Union[RecentFrame, _Mapping]]] = ..., latest_sequence: _Optional[int] = ..., dropped_frames: _Optional[int] = ..., pause: _Optional[_Union[FrameBufferPause, _Mapping]] = ...) -> None: ...

class FrameBufferPause(_message.Message):
    __slots__ = ("reason", "skipped_captures", "since")
    REASON_FIELD_NUMBER: _ClassVar[int]
    SKIPPED_CAPTURES_FIELD_NUMBER: _ClassVar[int]
    SINCE_FIELD_NUMBER: _ClassVar[int]
    reason: str
    skipped_captures: int
    since: _timestamp_pb2.Timestamp
    def __init__(self, reason: _Optional[str] = ..., skipped_captures: _Optional[int] = ..., since: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class DeleteFrameBufferRequest(_message.Message):
    __slots__ = ("frame_buffer",)
    FRAME_BUFFER_FIELD_NUMBER: _ClassVar[int]
    frame_buffer: FrameBufferRef
    def __init__(self, frame_buffer: _Optional[_Union[FrameBufferRef, _Mapping]] = ...) -> None: ...

class DeleteFrameBufferResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...
