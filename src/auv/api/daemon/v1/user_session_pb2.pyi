from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class UserSessionLockState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    USER_SESSION_LOCK_STATE_UNSPECIFIED: _ClassVar[UserSessionLockState]
    USER_SESSION_LOCK_STATE_LOCKED: _ClassVar[UserSessionLockState]
    USER_SESSION_LOCK_STATE_USABLE: _ClassVar[UserSessionLockState]
    USER_SESSION_LOCK_STATE_UNKNOWN: _ClassVar[UserSessionLockState]

class UserSessionConnectionKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    USER_SESSION_CONNECTION_KIND_UNSPECIFIED: _ClassVar[UserSessionConnectionKind]
    USER_SESSION_CONNECTION_KIND_PHYSICAL: _ClassVar[UserSessionConnectionKind]
    USER_SESSION_CONNECTION_KIND_REMOTE: _ClassVar[UserSessionConnectionKind]

class DeviceEntryEffectKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    DEVICE_ENTRY_EFFECT_KIND_UNSPECIFIED: _ClassVar[DeviceEntryEffectKind]
    DEVICE_ENTRY_EFFECT_KIND_ALREADY_USABLE: _ClassVar[DeviceEntryEffectKind]
    DEVICE_ENTRY_EFFECT_KIND_UNLOCKED_EXISTING_SESSION: _ClassVar[DeviceEntryEffectKind]
    DEVICE_ENTRY_EFFECT_KIND_SIGNED_IN_NEW_SESSION: _ClassVar[DeviceEntryEffectKind]

class DeviceEntryErrorReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    DEVICE_ENTRY_ERROR_REASON_UNSPECIFIED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_DISABLED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_UNENROLLED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_SUSPENDED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_AMBIGUOUS_USER: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_STALE_SESSION: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_OCCUPIED_DESKTOP: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_UNSUPPORTED_OS_STATE: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_SERVICE_UNAVAILABLE: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_CREDENTIAL_REJECTED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_OUTCOME_UNVERIFIED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_AUDIT_UNAVAILABLE: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_UNAUTHORIZED: _ClassVar[DeviceEntryErrorReason]
    DEVICE_ENTRY_ERROR_REASON_HOST_INCOMPATIBLE: _ClassVar[DeviceEntryErrorReason]

class DeviceLockEffectKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    DEVICE_LOCK_EFFECT_KIND_UNSPECIFIED: _ClassVar[DeviceLockEffectKind]
    DEVICE_LOCK_EFFECT_KIND_ALREADY_LOCKED: _ClassVar[DeviceLockEffectKind]
    DEVICE_LOCK_EFFECT_KIND_LOCKED_EXISTING_SESSION: _ClassVar[DeviceLockEffectKind]
USER_SESSION_LOCK_STATE_UNSPECIFIED: UserSessionLockState
USER_SESSION_LOCK_STATE_LOCKED: UserSessionLockState
USER_SESSION_LOCK_STATE_USABLE: UserSessionLockState
USER_SESSION_LOCK_STATE_UNKNOWN: UserSessionLockState
USER_SESSION_CONNECTION_KIND_UNSPECIFIED: UserSessionConnectionKind
USER_SESSION_CONNECTION_KIND_PHYSICAL: UserSessionConnectionKind
USER_SESSION_CONNECTION_KIND_REMOTE: UserSessionConnectionKind
DEVICE_ENTRY_EFFECT_KIND_UNSPECIFIED: DeviceEntryEffectKind
DEVICE_ENTRY_EFFECT_KIND_ALREADY_USABLE: DeviceEntryEffectKind
DEVICE_ENTRY_EFFECT_KIND_UNLOCKED_EXISTING_SESSION: DeviceEntryEffectKind
DEVICE_ENTRY_EFFECT_KIND_SIGNED_IN_NEW_SESSION: DeviceEntryEffectKind
DEVICE_ENTRY_ERROR_REASON_UNSPECIFIED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_DISABLED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_UNENROLLED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_SUSPENDED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_AMBIGUOUS_USER: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_STALE_SESSION: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_OCCUPIED_DESKTOP: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_UNSUPPORTED_OS_STATE: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_SERVICE_UNAVAILABLE: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_CREDENTIAL_REJECTED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_OUTCOME_UNVERIFIED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_AUDIT_UNAVAILABLE: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_UNAUTHORIZED: DeviceEntryErrorReason
DEVICE_ENTRY_ERROR_REASON_HOST_INCOMPATIBLE: DeviceEntryErrorReason
DEVICE_LOCK_EFFECT_KIND_UNSPECIFIED: DeviceLockEffectKind
DEVICE_LOCK_EFFECT_KIND_ALREADY_LOCKED: DeviceLockEffectKind
DEVICE_LOCK_EFFECT_KIND_LOCKED_EXISTING_SESSION: DeviceLockEffectKind

class UserSession(_message.Message):
    __slots__ = ("session_selector", "user", "lock_state", "connection_kind", "seat")
    SESSION_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    USER_FIELD_NUMBER: _ClassVar[int]
    LOCK_STATE_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_KIND_FIELD_NUMBER: _ClassVar[int]
    SEAT_FIELD_NUMBER: _ClassVar[int]
    session_selector: str
    user: str
    lock_state: UserSessionLockState
    connection_kind: UserSessionConnectionKind
    seat: str
    def __init__(self, session_selector: _Optional[str] = ..., user: _Optional[str] = ..., lock_state: _Optional[_Union[UserSessionLockState, str]] = ..., connection_kind: _Optional[_Union[UserSessionConnectionKind, str]] = ..., seat: _Optional[str] = ...) -> None: ...

class ListUserSessionsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class UserSessionList(_message.Message):
    __slots__ = ("sessions",)
    SESSIONS_FIELD_NUMBER: _ClassVar[int]
    sessions: _containers.RepeatedCompositeFieldContainer[UserSession]
    def __init__(self, sessions: _Optional[_Iterable[_Union[UserSession, _Mapping]]] = ...) -> None: ...

class ListUserSessionsResponse(_message.Message):
    __slots__ = ("list",)
    LIST_FIELD_NUMBER: _ClassVar[int]
    list: UserSessionList
    def __init__(self, list: _Optional[_Union[UserSessionList, _Mapping]] = ...) -> None: ...

class GetUserSessionRequest(_message.Message):
    __slots__ = ("session_selector",)
    SESSION_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    session_selector: str
    def __init__(self, session_selector: _Optional[str] = ...) -> None: ...

class GetUserSessionResponse(_message.Message):
    __slots__ = ("session",)
    SESSION_FIELD_NUMBER: _ClassVar[int]
    session: UserSession
    def __init__(self, session: _Optional[_Union[UserSession, _Mapping]] = ...) -> None: ...

class EnsureUserSessionUnlockedRequest(_message.Message):
    __slots__ = ("user", "session_selector")
    USER_FIELD_NUMBER: _ClassVar[int]
    SESSION_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    user: str
    session_selector: str
    def __init__(self, user: _Optional[str] = ..., session_selector: _Optional[str] = ...) -> None: ...

class EnsureUserSessionUnlockedEffect(_message.Message):
    __slots__ = ("kind", "user", "session_selector")
    KIND_FIELD_NUMBER: _ClassVar[int]
    USER_FIELD_NUMBER: _ClassVar[int]
    SESSION_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    kind: DeviceEntryEffectKind
    user: str
    session_selector: str
    def __init__(self, kind: _Optional[_Union[DeviceEntryEffectKind, str]] = ..., user: _Optional[str] = ..., session_selector: _Optional[str] = ...) -> None: ...

class DeviceEntryError(_message.Message):
    __slots__ = ("reason",)
    REASON_FIELD_NUMBER: _ClassVar[int]
    reason: DeviceEntryErrorReason
    def __init__(self, reason: _Optional[_Union[DeviceEntryErrorReason, str]] = ...) -> None: ...

class EnsureUserSessionUnlockedResponse(_message.Message):
    __slots__ = ("effect",)
    EFFECT_FIELD_NUMBER: _ClassVar[int]
    effect: EnsureUserSessionUnlockedEffect
    def __init__(self, effect: _Optional[_Union[EnsureUserSessionUnlockedEffect, _Mapping]] = ...) -> None: ...

class EnsureUserSessionLockedRequest(_message.Message):
    __slots__ = ("user", "session_selector")
    USER_FIELD_NUMBER: _ClassVar[int]
    SESSION_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    user: str
    session_selector: str
    def __init__(self, user: _Optional[str] = ..., session_selector: _Optional[str] = ...) -> None: ...

class EnsureUserSessionLockedEffect(_message.Message):
    __slots__ = ("kind", "user", "session_selector")
    KIND_FIELD_NUMBER: _ClassVar[int]
    USER_FIELD_NUMBER: _ClassVar[int]
    SESSION_SELECTOR_FIELD_NUMBER: _ClassVar[int]
    kind: DeviceLockEffectKind
    user: str
    session_selector: str
    def __init__(self, kind: _Optional[_Union[DeviceLockEffectKind, str]] = ..., user: _Optional[str] = ..., session_selector: _Optional[str] = ...) -> None: ...

class EnsureUserSessionLockedResponse(_message.Message):
    __slots__ = ("effect",)
    EFFECT_FIELD_NUMBER: _ClassVar[int]
    effect: EnsureUserSessionLockedEffect
    def __init__(self, effect: _Optional[_Union[EnsureUserSessionLockedEffect, _Mapping]] = ...) -> None: ...
