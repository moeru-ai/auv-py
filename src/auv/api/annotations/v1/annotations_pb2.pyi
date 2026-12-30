from google.protobuf import descriptor_pb2 as _descriptor_pb2
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class MethodEffect(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    METHOD_EFFECT_UNSPECIFIED: _ClassVar[MethodEffect]
    METHOD_EFFECT_READ_ONLY: _ClassVar[MethodEffect]
    METHOD_EFFECT_MUTATION: _ClassVar[MethodEffect]
    METHOD_EFFECT_INPUT: _ClassVar[MethodEffect]
    METHOD_EFFECT_ADMINISTRATION: _ClassVar[MethodEffect]
METHOD_EFFECT_UNSPECIFIED: MethodEffect
METHOD_EFFECT_READ_ONLY: MethodEffect
METHOD_EFFECT_MUTATION: MethodEffect
METHOD_EFFECT_INPUT: MethodEffect
METHOD_EFFECT_ADMINISTRATION: MethodEffect
DISCOVERABLE_FIELD_NUMBER: _ClassVar[int]
discoverable: _descriptor.FieldDescriptor
EFFECT_FIELD_NUMBER: _ClassVar[int]
effect: _descriptor.FieldDescriptor
PRESENTATION_FIELD_NUMBER: _ClassVar[int]
presentation: _descriptor.FieldDescriptor

class MethodPresentation(_message.Message):
    __slots__ = ("name", "title", "description")
    NAME_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    name: str
    title: str
    description: str
    def __init__(self, name: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ...) -> None: ...
