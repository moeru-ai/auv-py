from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import capture_pb2 as _capture_pb2
from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from auv.api.driver.v1 import input_pb2 as _input_pb2
from auv.api.driver.v1 import text_recognition_pb2 as _text_recognition_pb2
from auv.api.driver.v1 import window_pb2 as _window_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class WindowMutationPath(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    WINDOW_MUTATION_PATH_UNSPECIFIED: _ClassVar[WindowMutationPath]
    WINDOW_MUTATION_PATH_AX_WINDOW_ATTRIBUTE: _ClassVar[WindowMutationPath]
    WINDOW_MUTATION_PATH_AX_WINDOW_ACTION: _ClassVar[WindowMutationPath]
    WINDOW_MUTATION_PATH_PLATFORM_NATIVE: _ClassVar[WindowMutationPath]
    WINDOW_MUTATION_PATH_FOREGROUND_SYSTEM_EVENTS: _ClassVar[WindowMutationPath]
    WINDOW_MUTATION_PATH_UNSUPPORTED: _ClassVar[WindowMutationPath]
WINDOW_MUTATION_PATH_UNSPECIFIED: WindowMutationPath
WINDOW_MUTATION_PATH_AX_WINDOW_ATTRIBUTE: WindowMutationPath
WINDOW_MUTATION_PATH_AX_WINDOW_ACTION: WindowMutationPath
WINDOW_MUTATION_PATH_PLATFORM_NATIVE: WindowMutationPath
WINDOW_MUTATION_PATH_FOREGROUND_SYSTEM_EVENTS: WindowMutationPath
WINDOW_MUTATION_PATH_UNSUPPORTED: WindowMutationPath

class SetWindowFrameRequest(_message.Message):
    __slots__ = ("window", "origin", "size")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    ORIGIN_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    origin: _geometry_pb2.ScreenPoint
    size: _geometry_pb2.LogicalSize
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., origin: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., size: _Optional[_Union[_geometry_pb2.LogicalSize, _Mapping]] = ...) -> None: ...

class SetWindowFrameResponse(_message.Message):
    __slots__ = ("result",)
    RESULT_FIELD_NUMBER: _ClassVar[int]
    result: WindowMutationResult
    def __init__(self, result: _Optional[_Union[WindowMutationResult, _Mapping]] = ...) -> None: ...

class SetWindowStateRequest(_message.Message):
    __slots__ = ("window", "state")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    state: _window_pb2.WindowStateTarget
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., state: _Optional[_Union[_window_pb2.WindowStateTarget, str]] = ...) -> None: ...

class SetWindowStateResponse(_message.Message):
    __slots__ = ("result",)
    RESULT_FIELD_NUMBER: _ClassVar[int]
    result: WindowMutationResult
    def __init__(self, result: _Optional[_Union[WindowMutationResult, _Mapping]] = ...) -> None: ...

class FocusWindowRequest(_message.Message):
    __slots__ = ("window",)
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ...) -> None: ...

class FocusWindowResponse(_message.Message):
    __slots__ = ("result",)
    RESULT_FIELD_NUMBER: _ClassVar[int]
    result: WindowMutationResult
    def __init__(self, result: _Optional[_Union[WindowMutationResult, _Mapping]] = ...) -> None: ...

class WindowMutationAttempt(_message.Message):
    __slots__ = ("path", "succeeded", "message")
    PATH_FIELD_NUMBER: _ClassVar[int]
    SUCCEEDED_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    path: WindowMutationPath
    succeeded: bool
    message: str
    def __init__(self, path: _Optional[_Union[WindowMutationPath, str]] = ..., succeeded: bool = ..., message: _Optional[str] = ...) -> None: ...

class WindowMutationResult(_message.Message):
    __slots__ = ("selected_path", "attempts", "before_frame", "after_frame", "before_state", "after_state", "adjusted_by_app", "focus_disturbance", "mouse_disturbance")
    SELECTED_PATH_FIELD_NUMBER: _ClassVar[int]
    ATTEMPTS_FIELD_NUMBER: _ClassVar[int]
    BEFORE_FRAME_FIELD_NUMBER: _ClassVar[int]
    AFTER_FRAME_FIELD_NUMBER: _ClassVar[int]
    BEFORE_STATE_FIELD_NUMBER: _ClassVar[int]
    AFTER_STATE_FIELD_NUMBER: _ClassVar[int]
    ADJUSTED_BY_APP_FIELD_NUMBER: _ClassVar[int]
    FOCUS_DISTURBANCE_FIELD_NUMBER: _ClassVar[int]
    MOUSE_DISTURBANCE_FIELD_NUMBER: _ClassVar[int]
    selected_path: WindowMutationPath
    attempts: _containers.RepeatedCompositeFieldContainer[WindowMutationAttempt]
    before_frame: _geometry_pb2.ScreenRect
    after_frame: _geometry_pb2.ScreenRect
    before_state: _window_pb2.WindowState
    after_state: _window_pb2.WindowState
    adjusted_by_app: bool
    focus_disturbance: _input_pb2.DisturbanceLevel
    mouse_disturbance: _input_pb2.DisturbanceLevel
    def __init__(self, selected_path: _Optional[_Union[WindowMutationPath, str]] = ..., attempts: _Optional[_Iterable[_Union[WindowMutationAttempt, _Mapping]]] = ..., before_frame: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., after_frame: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., before_state: _Optional[_Union[_window_pb2.WindowState, _Mapping]] = ..., after_state: _Optional[_Union[_window_pb2.WindowState, _Mapping]] = ..., adjusted_by_app: bool = ..., focus_disturbance: _Optional[_Union[_input_pb2.DisturbanceLevel, str]] = ..., mouse_disturbance: _Optional[_Union[_input_pb2.DisturbanceLevel, str]] = ...) -> None: ...
