from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class PermissionStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PERMISSION_STATUS_UNSPECIFIED: _ClassVar[PermissionStatus]
    PERMISSION_STATUS_GRANTED: _ClassVar[PermissionStatus]
    PERMISSION_STATUS_MISSING: _ClassVar[PermissionStatus]
    PERMISSION_STATUS_UNKNOWN: _ClassVar[PermissionStatus]
PERMISSION_STATUS_UNSPECIFIED: PermissionStatus
PERMISSION_STATUS_GRANTED: PermissionStatus
PERMISSION_STATUS_MISSING: PermissionStatus
PERMISSION_STATUS_UNKNOWN: PermissionStatus

class ProbePermissionsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ProbePermissionsResponse(_message.Message):
    __slots__ = ("screen_recording", "screen_capture_kit", "accessibility", "automation_to_system_events")
    SCREEN_RECORDING_FIELD_NUMBER: _ClassVar[int]
    SCREEN_CAPTURE_KIT_FIELD_NUMBER: _ClassVar[int]
    ACCESSIBILITY_FIELD_NUMBER: _ClassVar[int]
    AUTOMATION_TO_SYSTEM_EVENTS_FIELD_NUMBER: _ClassVar[int]
    screen_recording: PermissionStatus
    screen_capture_kit: PermissionStatus
    accessibility: PermissionStatus
    automation_to_system_events: PermissionStatus
    def __init__(self, screen_recording: _Optional[_Union[PermissionStatus, str]] = ..., screen_capture_kit: _Optional[_Union[PermissionStatus, str]] = ..., accessibility: _Optional[_Union[PermissionStatus, str]] = ..., automation_to_system_events: _Optional[_Union[PermissionStatus, str]] = ...) -> None: ...
