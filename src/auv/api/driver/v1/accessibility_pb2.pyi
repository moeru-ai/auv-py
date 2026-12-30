from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import input_pb2 as _input_pb2
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class FocusTextRequest(_message.Message):
    __slots__ = ("application", "query", "path", "expected_role")
    APPLICATION_FIELD_NUMBER: _ClassVar[int]
    QUERY_FIELD_NUMBER: _ClassVar[int]
    PATH_FIELD_NUMBER: _ClassVar[int]
    EXPECTED_ROLE_FIELD_NUMBER: _ClassVar[int]
    application: str
    query: str
    path: str
    expected_role: str
    def __init__(self, application: _Optional[str] = ..., query: _Optional[str] = ..., path: _Optional[str] = ..., expected_role: _Optional[str] = ...) -> None: ...

class FocusTextResponse(_message.Message):
    __slots__ = ("result",)
    RESULT_FIELD_NUMBER: _ClassVar[int]
    result: AxFocusResult
    def __init__(self, result: _Optional[_Union[AxFocusResult, _Mapping]] = ...) -> None: ...

class AxFocusResult(_message.Message):
    __slots__ = ("app", "pid", "path", "role", "title", "value", "query", "action")
    APP_FIELD_NUMBER: _ClassVar[int]
    PID_FIELD_NUMBER: _ClassVar[int]
    PATH_FIELD_NUMBER: _ClassVar[int]
    ROLE_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    QUERY_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    app: str
    pid: int
    path: str
    role: str
    title: str
    value: str
    query: str
    action: _input_pb2.InputActionResult
    def __init__(self, app: _Optional[str] = ..., pid: _Optional[int] = ..., path: _Optional[str] = ..., role: _Optional[str] = ..., title: _Optional[str] = ..., value: _Optional[str] = ..., query: _Optional[str] = ..., action: _Optional[_Union[_input_pb2.InputActionResult, _Mapping]] = ...) -> None: ...
