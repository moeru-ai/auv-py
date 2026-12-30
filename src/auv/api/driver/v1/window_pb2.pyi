from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class WindowStateTarget(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    WINDOW_STATE_TARGET_UNSPECIFIED: _ClassVar[WindowStateTarget]
    WINDOW_STATE_TARGET_NORMAL: _ClassVar[WindowStateTarget]
    WINDOW_STATE_TARGET_MINIMIZED: _ClassVar[WindowStateTarget]
    WINDOW_STATE_TARGET_MAXIMIZED: _ClassVar[WindowStateTarget]
WINDOW_STATE_TARGET_UNSPECIFIED: WindowStateTarget
WINDOW_STATE_TARGET_NORMAL: WindowStateTarget
WINDOW_STATE_TARGET_MINIMIZED: WindowStateTarget
WINDOW_STATE_TARGET_MAXIMIZED: WindowStateTarget

class WindowRef(_message.Message):
    __slots__ = ("window_id",)
    WINDOW_ID_FIELD_NUMBER: _ClassVar[int]
    window_id: str
    def __init__(self, window_id: _Optional[str] = ...) -> None: ...

class WindowSelector(_message.Message):
    __slots__ = ("application_id", "application_name", "process_id", "frontmost_application", "title_exact", "title_contains", "main_visible")
    APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_NAME_FIELD_NUMBER: _ClassVar[int]
    PROCESS_ID_FIELD_NUMBER: _ClassVar[int]
    FRONTMOST_APPLICATION_FIELD_NUMBER: _ClassVar[int]
    TITLE_EXACT_FIELD_NUMBER: _ClassVar[int]
    TITLE_CONTAINS_FIELD_NUMBER: _ClassVar[int]
    MAIN_VISIBLE_FIELD_NUMBER: _ClassVar[int]
    application_id: str
    application_name: str
    process_id: int
    frontmost_application: bool
    title_exact: str
    title_contains: str
    main_visible: bool
    def __init__(self, application_id: _Optional[str] = ..., application_name: _Optional[str] = ..., process_id: _Optional[int] = ..., frontmost_application: bool = ..., title_exact: _Optional[str] = ..., title_contains: _Optional[str] = ..., main_visible: bool = ...) -> None: ...

class Window(_message.Message):
    __slots__ = ("ref", "title", "application_name", "application_id", "process_id", "frame", "is_main", "is_visible", "state")
    REF_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_NAME_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    PROCESS_ID_FIELD_NUMBER: _ClassVar[int]
    FRAME_FIELD_NUMBER: _ClassVar[int]
    IS_MAIN_FIELD_NUMBER: _ClassVar[int]
    IS_VISIBLE_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    ref: WindowRef
    title: str
    application_name: str
    application_id: str
    process_id: int
    frame: _geometry_pb2.ScreenRect
    is_main: bool
    is_visible: bool
    state: WindowState
    def __init__(self, ref: _Optional[_Union[WindowRef, _Mapping]] = ..., title: _Optional[str] = ..., application_name: _Optional[str] = ..., application_id: _Optional[str] = ..., process_id: _Optional[int] = ..., frame: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., is_main: bool = ..., is_visible: bool = ..., state: _Optional[_Union[WindowState, _Mapping]] = ...) -> None: ...

class WindowState(_message.Message):
    __slots__ = ("is_minimized", "is_maximized", "is_fullscreen", "is_visible", "is_focused", "is_always_on_top", "stack_index", "desktop")
    IS_MINIMIZED_FIELD_NUMBER: _ClassVar[int]
    IS_MAXIMIZED_FIELD_NUMBER: _ClassVar[int]
    IS_FULLSCREEN_FIELD_NUMBER: _ClassVar[int]
    IS_VISIBLE_FIELD_NUMBER: _ClassVar[int]
    IS_FOCUSED_FIELD_NUMBER: _ClassVar[int]
    IS_ALWAYS_ON_TOP_FIELD_NUMBER: _ClassVar[int]
    STACK_INDEX_FIELD_NUMBER: _ClassVar[int]
    DESKTOP_FIELD_NUMBER: _ClassVar[int]
    is_minimized: bool
    is_maximized: bool
    is_fullscreen: bool
    is_visible: bool
    is_focused: bool
    is_always_on_top: bool
    stack_index: int
    desktop: WindowDesktop
    def __init__(self, is_minimized: bool = ..., is_maximized: bool = ..., is_fullscreen: bool = ..., is_visible: bool = ..., is_focused: bool = ..., is_always_on_top: bool = ..., stack_index: _Optional[int] = ..., desktop: _Optional[_Union[WindowDesktop, _Mapping]] = ...) -> None: ...

class WindowDesktop(_message.Message):
    __slots__ = ("id", "is_current")
    ID_FIELD_NUMBER: _ClassVar[int]
    IS_CURRENT_FIELD_NUMBER: _ClassVar[int]
    id: str
    is_current: bool
    def __init__(self, id: _Optional[str] = ..., is_current: bool = ...) -> None: ...

class ListWindowsRequest(_message.Message):
    __slots__ = ("exclude_minimized", "exclude_other_desktops")
    EXCLUDE_MINIMIZED_FIELD_NUMBER: _ClassVar[int]
    EXCLUDE_OTHER_DESKTOPS_FIELD_NUMBER: _ClassVar[int]
    exclude_minimized: bool
    exclude_other_desktops: bool
    def __init__(self, exclude_minimized: bool = ..., exclude_other_desktops: bool = ...) -> None: ...

class ListWindowsResponse(_message.Message):
    __slots__ = ("windows",)
    WINDOWS_FIELD_NUMBER: _ClassVar[int]
    windows: _containers.RepeatedCompositeFieldContainer[Window]
    def __init__(self, windows: _Optional[_Iterable[_Union[Window, _Mapping]]] = ...) -> None: ...

class ResolveWindowRequest(_message.Message):
    __slots__ = ("selector",)
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    selector: WindowSelector
    def __init__(self, selector: _Optional[_Union[WindowSelector, _Mapping]] = ...) -> None: ...

class ResolveWindowResponse(_message.Message):
    __slots__ = ("window",)
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    window: Window
    def __init__(self, window: _Optional[_Union[Window, _Mapping]] = ...) -> None: ...

class GetWindowRequest(_message.Message):
    __slots__ = ("window",)
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    window: WindowRef
    def __init__(self, window: _Optional[_Union[WindowRef, _Mapping]] = ...) -> None: ...

class GetWindowResponse(_message.Message):
    __slots__ = ("window",)
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    window: Window
    def __init__(self, window: _Optional[_Union[Window, _Mapping]] = ...) -> None: ...
