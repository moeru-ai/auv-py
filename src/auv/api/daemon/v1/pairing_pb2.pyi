import datetime

from google.api import annotations_pb2 as _annotations_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class CreatePairingTokenRequest(_message.Message):
    __slots__ = ("ttl",)
    TTL_FIELD_NUMBER: _ClassVar[int]
    ttl: _duration_pb2.Duration
    def __init__(self, ttl: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class CreatePairingTokenResponse(_message.Message):
    __slots__ = ("token", "expires_at")
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    token: str
    expires_at: _timestamp_pb2.Timestamp
    def __init__(self, token: _Optional[str] = ..., expires_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class PairDeviceRequest(_message.Message):
    __slots__ = ("token", "device_id", "label")
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    DEVICE_ID_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    token: str
    device_id: str
    label: str
    def __init__(self, token: _Optional[str] = ..., device_id: _Optional[str] = ..., label: _Optional[str] = ...) -> None: ...

class PairDeviceResponse(_message.Message):
    __slots__ = ("device_id", "device_credential")
    DEVICE_ID_FIELD_NUMBER: _ClassVar[int]
    DEVICE_CREDENTIAL_FIELD_NUMBER: _ClassVar[int]
    device_id: str
    device_credential: str
    def __init__(self, device_id: _Optional[str] = ..., device_credential: _Optional[str] = ...) -> None: ...

class RevokeDeviceCredentialRequest(_message.Message):
    __slots__ = ("device_id",)
    DEVICE_ID_FIELD_NUMBER: _ClassVar[int]
    device_id: str
    def __init__(self, device_id: _Optional[str] = ...) -> None: ...

class RevokeDeviceCredentialResponse(_message.Message):
    __slots__ = ("revoked",)
    REVOKED_FIELD_NUMBER: _ClassVar[int]
    revoked: bool
    def __init__(self, revoked: bool = ...) -> None: ...

class SetPairedDeviceEnabledRequest(_message.Message):
    __slots__ = ("device_selector", "enabled")
    DEVICE_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    ENABLED_FIELD_NUMBER: _ClassVar[int]
    device_selector: str
    enabled: bool
    def __init__(self, device_selector: _Optional[str] = ..., enabled: bool = ...) -> None: ...

class SetPairedDeviceEnabledResponse(_message.Message):
    __slots__ = ("changed",)
    CHANGED_FIELD_NUMBER: _ClassVar[int]
    changed: bool
    def __init__(self, changed: bool = ...) -> None: ...

class UnpairDeviceRequest(_message.Message):
    __slots__ = ("device_selector",)
    DEVICE_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    device_selector: str
    def __init__(self, device_selector: _Optional[str] = ...) -> None: ...

class UnpairDeviceResponse(_message.Message):
    __slots__ = ("removed",)
    REMOVED_FIELD_NUMBER: _ClassVar[int]
    removed: bool
    def __init__(self, removed: bool = ...) -> None: ...
