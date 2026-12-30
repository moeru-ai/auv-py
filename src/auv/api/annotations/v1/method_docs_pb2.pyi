from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class GetMethodDocsRequest(_message.Message):
    __slots__ = ("method",)
    METHOD_FIELD_NUMBER: _ClassVar[int]
    method: str
    def __init__(self, method: _Optional[str] = ...) -> None: ...

class GetMethodDocsResponse(_message.Message):
    __slots__ = ("markdown", "examples")
    MARKDOWN_FIELD_NUMBER: _ClassVar[int]
    EXAMPLES_FIELD_NUMBER: _ClassVar[int]
    markdown: str
    examples: _containers.RepeatedCompositeFieldContainer[MethodExample]
    def __init__(self, markdown: _Optional[str] = ..., examples: _Optional[_Iterable[_Union[MethodExample, _Mapping]]] = ...) -> None: ...

class MethodExample(_message.Message):
    __slots__ = ("title", "language", "code")
    TITLE_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    CODE_FIELD_NUMBER: _ClassVar[int]
    title: str
    language: str
    code: str
    def __init__(self, title: _Optional[str] = ..., language: _Optional[str] = ..., code: _Optional[str] = ...) -> None: ...
