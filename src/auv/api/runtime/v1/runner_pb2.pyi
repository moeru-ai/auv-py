import datetime

from auv.api.daemon.v1 import resource_pb2 as _resource_pb2
from auv.api.runtime.v1 import resource_pb2 as _resource_pb2_1
from google.api import annotations_pb2 as _annotations_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class RunnerLifecycle(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RUNNER_LIFECYCLE_UNSPECIFIED: _ClassVar[RunnerLifecycle]
    RUNNER_LIFECYCLE_EPHEMERAL: _ClassVar[RunnerLifecycle]
    RUNNER_LIFECYCLE_UNLESS_IDLE: _ClassVar[RunnerLifecycle]
    RUNNER_LIFECYCLE_UNLESS_SHUTDOWN: _ClassVar[RunnerLifecycle]

class RunnerPhase(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RUNNER_PHASE_UNSPECIFIED: _ClassVar[RunnerPhase]
    RUNNER_PHASE_STARTING: _ClassVar[RunnerPhase]
    RUNNER_PHASE_READY: _ClassVar[RunnerPhase]
    RUNNER_PHASE_DRAINING: _ClassVar[RunnerPhase]
    RUNNER_PHASE_STOPPED: _ClassVar[RunnerPhase]
    RUNNER_PHASE_FAILED: _ClassVar[RunnerPhase]
RUNNER_LIFECYCLE_UNSPECIFIED: RunnerLifecycle
RUNNER_LIFECYCLE_EPHEMERAL: RunnerLifecycle
RUNNER_LIFECYCLE_UNLESS_IDLE: RunnerLifecycle
RUNNER_LIFECYCLE_UNLESS_SHUTDOWN: RunnerLifecycle
RUNNER_PHASE_UNSPECIFIED: RunnerPhase
RUNNER_PHASE_STARTING: RunnerPhase
RUNNER_PHASE_READY: RunnerPhase
RUNNER_PHASE_DRAINING: RunnerPhase
RUNNER_PHASE_STOPPED: RunnerPhase
RUNNER_PHASE_FAILED: RunnerPhase

class RunnerClass(_message.Message):
    __slots__ = ("ref", "device", "display_name", "supported_lifecycles", "available")
    REF_FIELD_NUMBER: _ClassVar[int]
    DEVICE_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    SUPPORTED_LIFECYCLES_FIELD_NUMBER: _ClassVar[int]
    AVAILABLE_FIELD_NUMBER: _ClassVar[int]
    ref: _resource_pb2_1.RunnerClassRef
    device: _resource_pb2.DeviceRef
    display_name: str
    supported_lifecycles: _containers.RepeatedScalarFieldContainer[RunnerLifecycle]
    available: bool
    def __init__(self, ref: _Optional[_Union[_resource_pb2_1.RunnerClassRef, _Mapping]] = ..., device: _Optional[_Union[_resource_pb2.DeviceRef, _Mapping]] = ..., display_name: _Optional[str] = ..., supported_lifecycles: _Optional[_Iterable[_Union[RunnerLifecycle, str]]] = ..., available: bool = ...) -> None: ...

class Runner(_message.Message):
    __slots__ = ("ref", "device", "runner_class", "labels", "lifecycle", "idle_timeout", "phase", "created_at", "process_id", "active_operations", "idle_deadline")
    class LabelsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    REF_FIELD_NUMBER: _ClassVar[int]
    DEVICE_FIELD_NUMBER: _ClassVar[int]
    RUNNER_CLASS_FIELD_NUMBER: _ClassVar[int]
    LABELS_FIELD_NUMBER: _ClassVar[int]
    LIFECYCLE_FIELD_NUMBER: _ClassVar[int]
    IDLE_TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    PROCESS_ID_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    IDLE_DEADLINE_FIELD_NUMBER: _ClassVar[int]
    ref: _resource_pb2_1.RunnerRef
    device: _resource_pb2.DeviceRef
    runner_class: _resource_pb2_1.RunnerClassRef
    labels: _containers.ScalarMap[str, str]
    lifecycle: RunnerLifecycle
    idle_timeout: _duration_pb2.Duration
    phase: RunnerPhase
    created_at: _timestamp_pb2.Timestamp
    process_id: int
    active_operations: int
    idle_deadline: _timestamp_pb2.Timestamp
    def __init__(self, ref: _Optional[_Union[_resource_pb2_1.RunnerRef, _Mapping]] = ..., device: _Optional[_Union[_resource_pb2.DeviceRef, _Mapping]] = ..., runner_class: _Optional[_Union[_resource_pb2_1.RunnerClassRef, _Mapping]] = ..., labels: _Optional[_Mapping[str, str]] = ..., lifecycle: _Optional[_Union[RunnerLifecycle, str]] = ..., idle_timeout: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., phase: _Optional[_Union[RunnerPhase, str]] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., process_id: _Optional[int] = ..., active_operations: _Optional[int] = ..., idle_deadline: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class CreateRunnerRequest(_message.Message):
    __slots__ = ("device", "runner_class", "labels", "lifecycle", "idle_timeout")
    class LabelsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    DEVICE_FIELD_NUMBER: _ClassVar[int]
    RUNNER_CLASS_FIELD_NUMBER: _ClassVar[int]
    LABELS_FIELD_NUMBER: _ClassVar[int]
    LIFECYCLE_FIELD_NUMBER: _ClassVar[int]
    IDLE_TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    device: _resource_pb2.DeviceRef
    runner_class: _resource_pb2_1.RunnerClassRef
    labels: _containers.ScalarMap[str, str]
    lifecycle: RunnerLifecycle
    idle_timeout: _duration_pb2.Duration
    def __init__(self, device: _Optional[_Union[_resource_pb2.DeviceRef, _Mapping]] = ..., runner_class: _Optional[_Union[_resource_pb2_1.RunnerClassRef, _Mapping]] = ..., labels: _Optional[_Mapping[str, str]] = ..., lifecycle: _Optional[_Union[RunnerLifecycle, str]] = ..., idle_timeout: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class CreateRunnerResponse(_message.Message):
    __slots__ = ("runner",)
    RUNNER_FIELD_NUMBER: _ClassVar[int]
    runner: Runner
    def __init__(self, runner: _Optional[_Union[Runner, _Mapping]] = ...) -> None: ...

class ListRunnersRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ListRunnersResponse(_message.Message):
    __slots__ = ("runners",)
    RUNNERS_FIELD_NUMBER: _ClassVar[int]
    runners: _containers.RepeatedCompositeFieldContainer[Runner]
    def __init__(self, runners: _Optional[_Iterable[_Union[Runner, _Mapping]]] = ...) -> None: ...

class GetRunnerRequest(_message.Message):
    __slots__ = ("runner",)
    RUNNER_FIELD_NUMBER: _ClassVar[int]
    runner: _resource_pb2_1.RunnerRef
    def __init__(self, runner: _Optional[_Union[_resource_pb2_1.RunnerRef, _Mapping]] = ...) -> None: ...

class GetRunnerResponse(_message.Message):
    __slots__ = ("runner",)
    RUNNER_FIELD_NUMBER: _ClassVar[int]
    runner: Runner
    def __init__(self, runner: _Optional[_Union[Runner, _Mapping]] = ...) -> None: ...

class DeleteRunnerRequest(_message.Message):
    __slots__ = ("runner", "grace_period", "force")
    RUNNER_FIELD_NUMBER: _ClassVar[int]
    GRACE_PERIOD_FIELD_NUMBER: _ClassVar[int]
    FORCE_FIELD_NUMBER: _ClassVar[int]
    runner: _resource_pb2_1.RunnerRef
    grace_period: _duration_pb2.Duration
    force: bool
    def __init__(self, runner: _Optional[_Union[_resource_pb2_1.RunnerRef, _Mapping]] = ..., grace_period: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., force: bool = ...) -> None: ...

class DeleteRunnerResponse(_message.Message):
    __slots__ = ("runner",)
    RUNNER_FIELD_NUMBER: _ClassVar[int]
    runner: Runner
    def __init__(self, runner: _Optional[_Union[Runner, _Mapping]] = ...) -> None: ...

class ListRunnerClassesRequest(_message.Message):
    __slots__ = ("device",)
    DEVICE_FIELD_NUMBER: _ClassVar[int]
    device: _resource_pb2.DeviceRef
    def __init__(self, device: _Optional[_Union[_resource_pb2.DeviceRef, _Mapping]] = ...) -> None: ...

class ListRunnerClassesResponse(_message.Message):
    __slots__ = ("runner_classes",)
    RUNNER_CLASSES_FIELD_NUMBER: _ClassVar[int]
    runner_classes: _containers.RepeatedCompositeFieldContainer[RunnerClass]
    def __init__(self, runner_classes: _Optional[_Iterable[_Union[RunnerClass, _Mapping]]] = ...) -> None: ...

class GetRunnerClassRequest(_message.Message):
    __slots__ = ("device", "runner_class")
    DEVICE_FIELD_NUMBER: _ClassVar[int]
    RUNNER_CLASS_FIELD_NUMBER: _ClassVar[int]
    device: _resource_pb2.DeviceRef
    runner_class: _resource_pb2_1.RunnerClassRef
    def __init__(self, device: _Optional[_Union[_resource_pb2.DeviceRef, _Mapping]] = ..., runner_class: _Optional[_Union[_resource_pb2_1.RunnerClassRef, _Mapping]] = ...) -> None: ...

class GetRunnerClassResponse(_message.Message):
    __slots__ = ("runner_class",)
    RUNNER_CLASS_FIELD_NUMBER: _ClassVar[int]
    runner_class: RunnerClass
    def __init__(self, runner_class: _Optional[_Union[RunnerClass, _Mapping]] = ...) -> None: ...
