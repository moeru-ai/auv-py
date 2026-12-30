import datetime

from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import window_pb2 as _window_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ApplicationIdKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    APPLICATION_ID_KIND_UNSPECIFIED: _ClassVar[ApplicationIdKind]
    APPLICATION_ID_KIND_BUNDLE_ID: _ClassVar[ApplicationIdKind]
    APPLICATION_ID_KIND_PROCESS_NAME: _ClassVar[ApplicationIdKind]
    APPLICATION_ID_KIND_DESKTOP_APP_ID: _ClassVar[ApplicationIdKind]

class ApplicationActivationMethod(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    APPLICATION_ACTIVATION_METHOD_UNSPECIFIED: _ClassVar[ApplicationActivationMethod]
    APPLICATION_ACTIVATION_METHOD_APPLE_SCRIPT_ACTIVATE: _ClassVar[ApplicationActivationMethod]
    APPLICATION_ACTIVATION_METHOD_FOREGROUND_WINDOW: _ClassVar[ApplicationActivationMethod]
APPLICATION_ID_KIND_UNSPECIFIED: ApplicationIdKind
APPLICATION_ID_KIND_BUNDLE_ID: ApplicationIdKind
APPLICATION_ID_KIND_PROCESS_NAME: ApplicationIdKind
APPLICATION_ID_KIND_DESKTOP_APP_ID: ApplicationIdKind
APPLICATION_ACTIVATION_METHOD_UNSPECIFIED: ApplicationActivationMethod
APPLICATION_ACTIVATION_METHOD_APPLE_SCRIPT_ACTIVATE: ApplicationActivationMethod
APPLICATION_ACTIVATION_METHOD_FOREGROUND_WINDOW: ApplicationActivationMethod

class ActivateApplicationRequest(_message.Message):
    __slots__ = ("application_id", "settle")
    APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    application_id: str
    settle: _duration_pb2.Duration
    def __init__(self, application_id: _Optional[str] = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class ActivateApplicationResponse(_message.Message):
    __slots__ = ("requested_application_id", "application_id_kind", "method", "activated_window", "verification", "window_observation")
    REQUESTED_APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_ID_KIND_FIELD_NUMBER: _ClassVar[int]
    METHOD_FIELD_NUMBER: _ClassVar[int]
    ACTIVATED_WINDOW_FIELD_NUMBER: _ClassVar[int]
    VERIFICATION_FIELD_NUMBER: _ClassVar[int]
    WINDOW_OBSERVATION_FIELD_NUMBER: _ClassVar[int]
    requested_application_id: str
    application_id_kind: ApplicationIdKind
    method: ApplicationActivationMethod
    activated_window: _window_pb2.WindowRef
    verification: ApplicationActivationVerification
    window_observation: ActivationWindowObservation
    def __init__(self, requested_application_id: _Optional[str] = ..., application_id_kind: _Optional[_Union[ApplicationIdKind, str]] = ..., method: _Optional[_Union[ApplicationActivationMethod, str]] = ..., activated_window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., verification: _Optional[_Union[ApplicationActivationVerification, _Mapping]] = ..., window_observation: _Optional[_Union[ActivationWindowObservation, _Mapping]] = ...) -> None: ...

class ApplicationActivationVerification(_message.Message):
    __slots__ = ("verified_foreground", "foreground_mismatch", "unavailable")
    VERIFIED_FOREGROUND_FIELD_NUMBER: _ClassVar[int]
    FOREGROUND_MISMATCH_FIELD_NUMBER: _ClassVar[int]
    UNAVAILABLE_FIELD_NUMBER: _ClassVar[int]
    verified_foreground: VerifiedForeground
    foreground_mismatch: ForegroundMismatch
    unavailable: VerificationUnavailable
    def __init__(self, verified_foreground: _Optional[_Union[VerifiedForeground, _Mapping]] = ..., foreground_mismatch: _Optional[_Union[ForegroundMismatch, _Mapping]] = ..., unavailable: _Optional[_Union[VerificationUnavailable, _Mapping]] = ...) -> None: ...

class VerifiedForeground(_message.Message):
    __slots__ = ("observed_application_id",)
    OBSERVED_APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    observed_application_id: str
    def __init__(self, observed_application_id: _Optional[str] = ...) -> None: ...

class ForegroundMismatch(_message.Message):
    __slots__ = ("observed_application_id",)
    OBSERVED_APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    observed_application_id: str
    def __init__(self, observed_application_id: _Optional[str] = ...) -> None: ...

class VerificationUnavailable(_message.Message):
    __slots__ = ("reason",)
    REASON_FIELD_NUMBER: _ClassVar[int]
    reason: str
    def __init__(self, reason: _Optional[str] = ...) -> None: ...

class ActivationWindowObservation(_message.Message):
    __slots__ = ("present", "absent", "unknown")
    PRESENT_FIELD_NUMBER: _ClassVar[int]
    ABSENT_FIELD_NUMBER: _ClassVar[int]
    UNKNOWN_FIELD_NUMBER: _ClassVar[int]
    present: WindowPresent
    absent: WindowAbsent
    unknown: ObservationUnavailable
    def __init__(self, present: _Optional[_Union[WindowPresent, _Mapping]] = ..., absent: _Optional[_Union[WindowAbsent, _Mapping]] = ..., unknown: _Optional[_Union[ObservationUnavailable, _Mapping]] = ...) -> None: ...

class WindowPresent(_message.Message):
    __slots__ = ("reference",)
    REFERENCE_FIELD_NUMBER: _ClassVar[int]
    reference: _window_pb2.WindowRef
    def __init__(self, reference: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ...) -> None: ...

class WindowAbsent(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ObservationUnavailable(_message.Message):
    __slots__ = ("reason",)
    REASON_FIELD_NUMBER: _ClassVar[int]
    reason: str
    def __init__(self, reason: _Optional[str] = ...) -> None: ...
