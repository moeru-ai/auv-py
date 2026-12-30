from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Display(_message.Message):
    __slots__ = ("display_id", "name", "frame", "scale_factor", "primary", "builtin")
    DISPLAY_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    FRAME_FIELD_NUMBER: _ClassVar[int]
    SCALE_FACTOR_FIELD_NUMBER: _ClassVar[int]
    PRIMARY_FIELD_NUMBER: _ClassVar[int]
    BUILTIN_FIELD_NUMBER: _ClassVar[int]
    display_id: str
    name: str
    frame: _geometry_pb2.ScreenRect
    scale_factor: float
    primary: bool
    builtin: bool
    def __init__(self, display_id: _Optional[str] = ..., name: _Optional[str] = ..., frame: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., scale_factor: _Optional[float] = ..., primary: bool = ..., builtin: bool = ...) -> None: ...

class DisplayRef(_message.Message):
    __slots__ = ("display_id",)
    DISPLAY_ID_FIELD_NUMBER: _ClassVar[int]
    display_id: str
    def __init__(self, display_id: _Optional[str] = ...) -> None: ...

class DisplaySelector(_message.Message):
    __slots__ = ("display", "name")
    DISPLAY_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    display: DisplayRef
    name: str
    def __init__(self, display: _Optional[_Union[DisplayRef, _Mapping]] = ..., name: _Optional[str] = ...) -> None: ...

class ListDisplaysRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ListDisplaysResponse(_message.Message):
    __slots__ = ("displays",)
    DISPLAYS_FIELD_NUMBER: _ClassVar[int]
    displays: _containers.RepeatedCompositeFieldContainer[Display]
    def __init__(self, displays: _Optional[_Iterable[_Union[Display, _Mapping]]] = ...) -> None: ...
