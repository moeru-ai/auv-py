import datetime

from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import display_pb2 as _display_pb2
from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from auv.api.driver.v1 import window_pb2 as _window_pb2
from auv.api.image.v1 import image_pb2 as _image_pb2
from auv.api.image.v1 import region_pb2 as _region_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class CaptureSource(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CAPTURE_SOURCE_UNSPECIFIED: _ClassVar[CaptureSource]
    CAPTURE_SOURCE_ONE_SHOT: _ClassVar[CaptureSource]
    CAPTURE_SOURCE_STREAM: _ClassVar[CaptureSource]

class StreamFallbackCause(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    STREAM_FALLBACK_CAUSE_UNSPECIFIED: _ClassVar[StreamFallbackCause]
    STREAM_FALLBACK_CAUSE_TARGET_UNRESOLVED: _ClassVar[StreamFallbackCause]
    STREAM_FALLBACK_CAUSE_NO_FRAME: _ClassVar[StreamFallbackCause]
    STREAM_FALLBACK_CAUSE_STALE_FRAME: _ClassVar[StreamFallbackCause]
    STREAM_FALLBACK_CAUSE_SUSPENDED: _ClassVar[StreamFallbackCause]
    STREAM_FALLBACK_CAUSE_LOST: _ClassVar[StreamFallbackCause]
    STREAM_FALLBACK_CAUSE_READ_FAILED: _ClassVar[StreamFallbackCause]

class SourceTimeKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SOURCE_TIME_KIND_UNSPECIFIED: _ClassVar[SourceTimeKind]
    SOURCE_TIME_KIND_PRESENT_TARGET: _ClassVar[SourceTimeKind]
    SOURCE_TIME_KIND_COMPOSITE: _ClassVar[SourceTimeKind]
    SOURCE_TIME_KIND_CAPTURE: _ClassVar[SourceTimeKind]

class CaptureResolution(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CAPTURE_RESOLUTION_UNSPECIFIED: _ClassVar[CaptureResolution]
    CAPTURE_RESOLUTION_NATIVE: _ClassVar[CaptureResolution]
    CAPTURE_RESOLUTION_LOGICAL: _ClassVar[CaptureResolution]
CAPTURE_SOURCE_UNSPECIFIED: CaptureSource
CAPTURE_SOURCE_ONE_SHOT: CaptureSource
CAPTURE_SOURCE_STREAM: CaptureSource
STREAM_FALLBACK_CAUSE_UNSPECIFIED: StreamFallbackCause
STREAM_FALLBACK_CAUSE_TARGET_UNRESOLVED: StreamFallbackCause
STREAM_FALLBACK_CAUSE_NO_FRAME: StreamFallbackCause
STREAM_FALLBACK_CAUSE_STALE_FRAME: StreamFallbackCause
STREAM_FALLBACK_CAUSE_SUSPENDED: StreamFallbackCause
STREAM_FALLBACK_CAUSE_LOST: StreamFallbackCause
STREAM_FALLBACK_CAUSE_READ_FAILED: StreamFallbackCause
SOURCE_TIME_KIND_UNSPECIFIED: SourceTimeKind
SOURCE_TIME_KIND_PRESENT_TARGET: SourceTimeKind
SOURCE_TIME_KIND_COMPOSITE: SourceTimeKind
SOURCE_TIME_KIND_CAPTURE: SourceTimeKind
CAPTURE_RESOLUTION_UNSPECIFIED: CaptureResolution
CAPTURE_RESOLUTION_NATIVE: CaptureResolution
CAPTURE_RESOLUTION_LOGICAL: CaptureResolution

class CaptureRef(_message.Message):
    __slots__ = ("capture_id",)
    CAPTURE_ID_FIELD_NUMBER: _ClassVar[int]
    capture_id: str
    def __init__(self, capture_id: _Optional[str] = ...) -> None: ...

class CapturedFrame(_message.Message):
    __slots__ = ("bounds", "scale_factor", "backend", "fallback_reason", "origin", "ref", "pixel_size", "thumbhash", "source", "frame_time", "stream", "stream_fallback")
    BOUNDS_FIELD_NUMBER: _ClassVar[int]
    SCALE_FACTOR_FIELD_NUMBER: _ClassVar[int]
    BACKEND_FIELD_NUMBER: _ClassVar[int]
    FALLBACK_REASON_FIELD_NUMBER: _ClassVar[int]
    ORIGIN_FIELD_NUMBER: _ClassVar[int]
    REF_FIELD_NUMBER: _ClassVar[int]
    PIXEL_SIZE_FIELD_NUMBER: _ClassVar[int]
    THUMBHASH_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    FRAME_TIME_FIELD_NUMBER: _ClassVar[int]
    STREAM_FIELD_NUMBER: _ClassVar[int]
    STREAM_FALLBACK_FIELD_NUMBER: _ClassVar[int]
    bounds: _geometry_pb2.ScreenRect
    scale_factor: float
    backend: str
    fallback_reason: str
    origin: _geometry_pb2.Position
    ref: CaptureRef
    pixel_size: _image_pb2.PixelSize
    thumbhash: bytes
    source: CaptureSource
    frame_time: FrameTime
    stream: CaptureStreamRef
    stream_fallback: StreamFallback
    def __init__(self, bounds: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., scale_factor: _Optional[float] = ..., backend: _Optional[str] = ..., fallback_reason: _Optional[str] = ..., origin: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., ref: _Optional[_Union[CaptureRef, _Mapping]] = ..., pixel_size: _Optional[_Union[_image_pb2.PixelSize, _Mapping]] = ..., thumbhash: _Optional[bytes] = ..., source: _Optional[_Union[CaptureSource, str]] = ..., frame_time: _Optional[_Union[FrameTime, _Mapping]] = ..., stream: _Optional[_Union[CaptureStreamRef, _Mapping]] = ..., stream_fallback: _Optional[_Union[StreamFallback, _Mapping]] = ...) -> None: ...

class StreamFallback(_message.Message):
    __slots__ = ("cause", "detail")
    CAUSE_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    cause: StreamFallbackCause
    detail: str
    def __init__(self, cause: _Optional[_Union[StreamFallbackCause, str]] = ..., detail: _Optional[str] = ...) -> None: ...

class CaptureStreamRef(_message.Message):
    __slots__ = ("stream_id",)
    STREAM_ID_FIELD_NUMBER: _ClassVar[int]
    stream_id: str
    def __init__(self, stream_id: _Optional[str] = ...) -> None: ...

class FrameTime(_message.Message):
    __slots__ = ("source_time_ns", "source_kind", "arrival_time_ns", "source_sequence")
    SOURCE_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_KIND_FIELD_NUMBER: _ClassVar[int]
    ARRIVAL_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    source_time_ns: int
    source_kind: SourceTimeKind
    arrival_time_ns: int
    source_sequence: int
    def __init__(self, source_time_ns: _Optional[int] = ..., source_kind: _Optional[_Union[SourceTimeKind, str]] = ..., arrival_time_ns: _Optional[int] = ..., source_sequence: _Optional[int] = ...) -> None: ...

class ImageFrame(_message.Message):
    __slots__ = ("image", "bounds", "scale_factor", "backend", "fallback_reason", "origin")
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    BOUNDS_FIELD_NUMBER: _ClassVar[int]
    SCALE_FACTOR_FIELD_NUMBER: _ClassVar[int]
    BACKEND_FIELD_NUMBER: _ClassVar[int]
    FALLBACK_REASON_FIELD_NUMBER: _ClassVar[int]
    ORIGIN_FIELD_NUMBER: _ClassVar[int]
    image: _image_pb2.RgbaFrame
    bounds: _geometry_pb2.ScreenRect
    scale_factor: float
    backend: str
    fallback_reason: str
    origin: _geometry_pb2.Position
    def __init__(self, image: _Optional[_Union[_image_pb2.RgbaFrame, _Mapping]] = ..., bounds: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., scale_factor: _Optional[float] = ..., backend: _Optional[str] = ..., fallback_reason: _Optional[str] = ..., origin: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ...) -> None: ...

class GetCaptureImageRequest(_message.Message):
    __slots__ = ("capture", "region", "screen_region", "max_size", "encoding")
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    SCREEN_REGION_FIELD_NUMBER: _ClassVar[int]
    MAX_SIZE_FIELD_NUMBER: _ClassVar[int]
    ENCODING_FIELD_NUMBER: _ClassVar[int]
    capture: CaptureRef
    region: _region_pb2.RelativeRect
    screen_region: _geometry_pb2.ScreenRect
    max_size: _image_pb2.PixelSize
    encoding: _image_pb2.ImageEncoding
    def __init__(self, capture: _Optional[_Union[CaptureRef, _Mapping]] = ..., region: _Optional[_Union[_region_pb2.RelativeRect, _Mapping]] = ..., screen_region: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., max_size: _Optional[_Union[_image_pb2.PixelSize, _Mapping]] = ..., encoding: _Optional[_Union[_image_pb2.ImageEncoding, str]] = ...) -> None: ...

class GetCaptureImageResponse(_message.Message):
    __slots__ = ("image",)
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    image: _image_pb2.EncodedImage
    def __init__(self, image: _Optional[_Union[_image_pb2.EncodedImage, _Mapping]] = ...) -> None: ...

class CaptureWindowRequest(_message.Message):
    __slots__ = ("window", "resolution", "max_stream_frame_age")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    MAX_STREAM_FRAME_AGE_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    resolution: CaptureResolution
    max_stream_frame_age: _duration_pb2.Duration
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., resolution: _Optional[_Union[CaptureResolution, str]] = ..., max_stream_frame_age: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class CaptureWindowResponse(_message.Message):
    __slots__ = ("window", "capture")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    capture: CapturedFrame
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., capture: _Optional[_Union[CapturedFrame, _Mapping]] = ...) -> None: ...

class CaptureDisplayRequest(_message.Message):
    __slots__ = ("selector", "resolution", "max_stream_frame_age")
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    MAX_STREAM_FRAME_AGE_FIELD_NUMBER: _ClassVar[int]
    selector: _display_pb2.DisplaySelector
    resolution: CaptureResolution
    max_stream_frame_age: _duration_pb2.Duration
    def __init__(self, selector: _Optional[_Union[_display_pb2.DisplaySelector, _Mapping]] = ..., resolution: _Optional[_Union[CaptureResolution, str]] = ..., max_stream_frame_age: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class CaptureDisplayResponse(_message.Message):
    __slots__ = ("display", "capture")
    DISPLAY_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    display: _display_pb2.Display
    capture: CapturedFrame
    def __init__(self, display: _Optional[_Union[_display_pb2.Display, _Mapping]] = ..., capture: _Optional[_Union[CapturedFrame, _Mapping]] = ...) -> None: ...

class CaptureDisplayRegionRequest(_message.Message):
    __slots__ = ("region", "selector", "resolution")
    REGION_FIELD_NUMBER: _ClassVar[int]
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    region: _geometry_pb2.ScreenRect
    selector: _display_pb2.DisplaySelector
    resolution: CaptureResolution
    def __init__(self, region: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., selector: _Optional[_Union[_display_pb2.DisplaySelector, _Mapping]] = ..., resolution: _Optional[_Union[CaptureResolution, str]] = ...) -> None: ...

class CaptureDisplayRegionResponse(_message.Message):
    __slots__ = ("display", "capture")
    DISPLAY_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    display: _display_pb2.Display
    capture: CapturedFrame
    def __init__(self, display: _Optional[_Union[_display_pb2.Display, _Mapping]] = ..., capture: _Optional[_Union[CapturedFrame, _Mapping]] = ...) -> None: ...
