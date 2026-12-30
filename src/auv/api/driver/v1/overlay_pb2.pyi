import datetime

from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class BuiltInCursor(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    BUILT_IN_CURSOR_UNSPECIFIED: _ClassVar[BuiltInCursor]
    BUILT_IN_CURSOR_AUV: _ClassVar[BuiltInCursor]
    BUILT_IN_CURSOR_AUV_CLICK: _ClassVar[BuiltInCursor]
    BUILT_IN_CURSOR_YOU: _ClassVar[BuiltInCursor]

class Easing(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    EASING_UNSPECIFIED: _ClassVar[Easing]
    EASING_EASE_IN_OUT_EXPO: _ClassVar[Easing]
BUILT_IN_CURSOR_UNSPECIFIED: BuiltInCursor
BUILT_IN_CURSOR_AUV: BuiltInCursor
BUILT_IN_CURSOR_AUV_CLICK: BuiltInCursor
BUILT_IN_CURSOR_YOU: BuiltInCursor
EASING_UNSPECIFIED: Easing
EASING_EASE_IN_OUT_EXPO: Easing

class ShowOverlayRequest(_message.Message):
    __slots__ = ("overlay", "options")
    OVERLAY_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    overlay: Overlay
    options: ShowOptions
    def __init__(self, overlay: _Optional[_Union[Overlay, _Mapping]] = ..., options: _Optional[_Union[ShowOptions, _Mapping]] = ...) -> None: ...

class ShowOverlayResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class RemoveOverlayRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class RemoveOverlayResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class Overlay(_message.Message):
    __slots__ = ("layers",)
    LAYERS_FIELD_NUMBER: _ClassVar[int]
    layers: _containers.RepeatedCompositeFieldContainer[OverlayLayer]
    def __init__(self, layers: _Optional[_Iterable[_Union[OverlayLayer, _Mapping]]] = ...) -> None: ...

class OverlayLayer(_message.Message):
    __slots__ = ("cursor", "outline", "status")
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    OUTLINE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    cursor: Cursor
    outline: Outline
    status: Status
    def __init__(self, cursor: _Optional[_Union[Cursor, _Mapping]] = ..., outline: _Optional[_Union[Outline, _Mapping]] = ..., status: _Optional[_Union[Status, _Mapping]] = ...) -> None: ...

class Cursor(_message.Message):
    __slots__ = ("point", "label", "label_visible", "image", "style")
    POINT_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    LABEL_VISIBLE_FIELD_NUMBER: _ClassVar[int]
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    STYLE_FIELD_NUMBER: _ClassVar[int]
    point: _geometry_pb2.ScreenPoint
    label: str
    label_visible: bool
    image: CursorImage
    style: CursorStyle
    def __init__(self, point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., label: _Optional[str] = ..., label_visible: bool = ..., image: _Optional[_Union[CursorImage, _Mapping]] = ..., style: _Optional[_Union[CursorStyle, _Mapping]] = ...) -> None: ...

class CursorImage(_message.Message):
    __slots__ = ("built_in", "svg")
    BUILT_IN_FIELD_NUMBER: _ClassVar[int]
    SVG_FIELD_NUMBER: _ClassVar[int]
    built_in: BuiltInCursor
    svg: str
    def __init__(self, built_in: _Optional[_Union[BuiltInCursor, str]] = ..., svg: _Optional[str] = ...) -> None: ...

class Outline(_message.Message):
    __slots__ = ("rect", "label", "label_visible", "style")
    RECT_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    LABEL_VISIBLE_FIELD_NUMBER: _ClassVar[int]
    STYLE_FIELD_NUMBER: _ClassVar[int]
    rect: _geometry_pb2.ScreenRect
    label: str
    label_visible: bool
    style: OutlineStyle
    def __init__(self, rect: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., label: _Optional[str] = ..., label_visible: bool = ..., style: _Optional[_Union[OutlineStyle, _Mapping]] = ...) -> None: ...

class Status(_message.Message):
    __slots__ = ("point", "text", "style")
    POINT_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    STYLE_FIELD_NUMBER: _ClassVar[int]
    point: _geometry_pb2.ScreenPoint
    text: str
    style: StatusStyle
    def __init__(self, point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., text: _Optional[str] = ..., style: _Optional[_Union[StatusStyle, _Mapping]] = ...) -> None: ...

class Color(_message.Message):
    __slots__ = ("red", "green", "blue", "alpha")
    RED_FIELD_NUMBER: _ClassVar[int]
    GREEN_FIELD_NUMBER: _ClassVar[int]
    BLUE_FIELD_NUMBER: _ClassVar[int]
    ALPHA_FIELD_NUMBER: _ClassVar[int]
    red: float
    green: float
    blue: float
    alpha: float
    def __init__(self, red: _Optional[float] = ..., green: _Optional[float] = ..., blue: _Optional[float] = ..., alpha: _Optional[float] = ...) -> None: ...

class Insets(_message.Message):
    __slots__ = ("top", "right", "bottom", "left")
    TOP_FIELD_NUMBER: _ClassVar[int]
    RIGHT_FIELD_NUMBER: _ClassVar[int]
    BOTTOM_FIELD_NUMBER: _ClassVar[int]
    LEFT_FIELD_NUMBER: _ClassVar[int]
    top: float
    right: float
    bottom: float
    left: float
    def __init__(self, top: _Optional[float] = ..., right: _Optional[float] = ..., bottom: _Optional[float] = ..., left: _Optional[float] = ...) -> None: ...

class Stroke(_message.Message):
    __slots__ = ("color", "width")
    COLOR_FIELD_NUMBER: _ClassVar[int]
    WIDTH_FIELD_NUMBER: _ClassVar[int]
    color: Color
    width: float
    def __init__(self, color: _Optional[_Union[Color, _Mapping]] = ..., width: _Optional[float] = ...) -> None: ...

class OutlineStyle(_message.Message):
    __slots__ = ("stroke", "padding", "corner_radius")
    STROKE_FIELD_NUMBER: _ClassVar[int]
    PADDING_FIELD_NUMBER: _ClassVar[int]
    CORNER_RADIUS_FIELD_NUMBER: _ClassVar[int]
    stroke: Stroke
    padding: Insets
    corner_radius: float
    def __init__(self, stroke: _Optional[_Union[Stroke, _Mapping]] = ..., padding: _Optional[_Union[Insets, _Mapping]] = ..., corner_radius: _Optional[float] = ...) -> None: ...

class Shadow(_message.Message):
    __slots__ = ("color", "blur_radius", "offset_x", "offset_y")
    COLOR_FIELD_NUMBER: _ClassVar[int]
    BLUR_RADIUS_FIELD_NUMBER: _ClassVar[int]
    OFFSET_X_FIELD_NUMBER: _ClassVar[int]
    OFFSET_Y_FIELD_NUMBER: _ClassVar[int]
    color: Color
    blur_radius: float
    offset_x: float
    offset_y: float
    def __init__(self, color: _Optional[_Union[Color, _Mapping]] = ..., blur_radius: _Optional[float] = ..., offset_x: _Optional[float] = ..., offset_y: _Optional[float] = ...) -> None: ...

class CursorStyle(_message.Message):
    __slots__ = ("label_foreground", "label_background", "label_padding", "label_corner_radius", "sprite_size", "label_gap", "shadow")
    LABEL_FOREGROUND_FIELD_NUMBER: _ClassVar[int]
    LABEL_BACKGROUND_FIELD_NUMBER: _ClassVar[int]
    LABEL_PADDING_FIELD_NUMBER: _ClassVar[int]
    LABEL_CORNER_RADIUS_FIELD_NUMBER: _ClassVar[int]
    SPRITE_SIZE_FIELD_NUMBER: _ClassVar[int]
    LABEL_GAP_FIELD_NUMBER: _ClassVar[int]
    SHADOW_FIELD_NUMBER: _ClassVar[int]
    label_foreground: Color
    label_background: Color
    label_padding: Insets
    label_corner_radius: float
    sprite_size: float
    label_gap: float
    shadow: Shadow
    def __init__(self, label_foreground: _Optional[_Union[Color, _Mapping]] = ..., label_background: _Optional[_Union[Color, _Mapping]] = ..., label_padding: _Optional[_Union[Insets, _Mapping]] = ..., label_corner_radius: _Optional[float] = ..., sprite_size: _Optional[float] = ..., label_gap: _Optional[float] = ..., shadow: _Optional[_Union[Shadow, _Mapping]] = ...) -> None: ...

class StatusStyle(_message.Message):
    __slots__ = ("foreground", "background", "padding", "corner_radius")
    FOREGROUND_FIELD_NUMBER: _ClassVar[int]
    BACKGROUND_FIELD_NUMBER: _ClassVar[int]
    PADDING_FIELD_NUMBER: _ClassVar[int]
    CORNER_RADIUS_FIELD_NUMBER: _ClassVar[int]
    foreground: Color
    background: Color
    padding: Insets
    corner_radius: float
    def __init__(self, foreground: _Optional[_Union[Color, _Mapping]] = ..., background: _Optional[_Union[Color, _Mapping]] = ..., padding: _Optional[_Union[Insets, _Mapping]] = ..., corner_radius: _Optional[float] = ...) -> None: ...

class MotionOptions(_message.Message):
    __slots__ = ("duration", "easing")
    DURATION_FIELD_NUMBER: _ClassVar[int]
    EASING_FIELD_NUMBER: _ClassVar[int]
    duration: _duration_pb2.Duration
    easing: Easing
    def __init__(self, duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., easing: _Optional[_Union[Easing, str]] = ...) -> None: ...

class LifecycleOptions(_message.Message):
    __slots__ = ("manual", "auto_after")
    MANUAL_FIELD_NUMBER: _ClassVar[int]
    AUTO_AFTER_FIELD_NUMBER: _ClassVar[int]
    manual: _empty_pb2.Empty
    auto_after: _duration_pb2.Duration
    def __init__(self, manual: _Optional[_Union[_empty_pb2.Empty, _Mapping]] = ..., auto_after: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class ShowOptions(_message.Message):
    __slots__ = ("motion", "lifecycle")
    MOTION_FIELD_NUMBER: _ClassVar[int]
    LIFECYCLE_FIELD_NUMBER: _ClassVar[int]
    motion: MotionOptions
    lifecycle: LifecycleOptions
    def __init__(self, motion: _Optional[_Union[MotionOptions, _Mapping]] = ..., lifecycle: _Optional[_Union[LifecycleOptions, _Mapping]] = ...) -> None: ...
