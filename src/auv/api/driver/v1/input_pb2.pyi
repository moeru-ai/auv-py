import datetime

from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import capture_pb2 as _capture_pb2
from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from auv.api.driver.v1 import text_recognition_pb2 as _text_recognition_pb2
from auv.api.driver.v1 import window_pb2 as _window_pb2
from auv.api.image.v1 import region_pb2 as _region_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class InputPolicy(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    INPUT_POLICY_UNSPECIFIED: _ClassVar[InputPolicy]
    INPUT_POLICY_BACKGROUND_ONLY: _ClassVar[InputPolicy]
    INPUT_POLICY_BACKGROUND_PREFERRED: _ClassVar[InputPolicy]
    INPUT_POLICY_FOREGROUND_PREFERRED: _ClassVar[InputPolicy]

class WindowClickStrategy(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    WINDOW_CLICK_STRATEGY_UNSPECIFIED: _ClassVar[WindowClickStrategy]
    WINDOW_CLICK_STRATEGY_CHROMIUM_COMPATIBLE: _ClassVar[WindowClickStrategy]
    WINDOW_CLICK_STRATEGY_PID_TARGETED: _ClassVar[WindowClickStrategy]

class TextSubmit(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    TEXT_SUBMIT_UNSPECIFIED: _ClassVar[TextSubmit]
    TEXT_SUBMIT_NONE: _ClassVar[TextSubmit]
    TEXT_SUBMIT_RETURN: _ClassVar[TextSubmit]
    TEXT_SUBMIT_SEARCH: _ClassVar[TextSubmit]
    TEXT_SUBMIT_DONE: _ClassVar[TextSubmit]
    TEXT_SUBMIT_GO: _ClassVar[TextSubmit]

class InputDeliveryPath(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    INPUT_DELIVERY_PATH_UNSPECIFIED: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_NOOP: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_AX_PRESS: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_AX_FOCUS: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_AX_SET_VALUE: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_AX_SCROLL: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_AX_SELECTED_TEXT: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_WINDOW_TARGETED_MOUSE: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_WINDOW_TARGETED_WHEEL: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_WINDOW_TARGETED_KEYBOARD: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_WINDOW_TARGETED_KEYBOARD_SCROLL: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_CLIPBOARD_PASTE: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_FOREGROUND_SYSTEM_EVENTS: _ClassVar[InputDeliveryPath]
    INPUT_DELIVERY_PATH_UNSUPPORTED: _ClassVar[InputDeliveryPath]

class DisturbanceLevel(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    DISTURBANCE_LEVEL_UNSPECIFIED: _ClassVar[DisturbanceLevel]
    DISTURBANCE_LEVEL_NONE: _ClassVar[DisturbanceLevel]
    DISTURBANCE_LEVEL_TEMPORARY: _ClassVar[DisturbanceLevel]
    DISTURBANCE_LEVEL_FOREGROUND: _ClassVar[DisturbanceLevel]
    DISTURBANCE_LEVEL_UNKNOWN: _ClassVar[DisturbanceLevel]

class MouseButton(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    MOUSE_BUTTON_UNSPECIFIED: _ClassVar[MouseButton]
    MOUSE_BUTTON_LEFT: _ClassVar[MouseButton]
    MOUSE_BUTTON_RIGHT: _ClassVar[MouseButton]
    MOUSE_BUTTON_MIDDLE: _ClassVar[MouseButton]

class ScrollDeliveryCandidate(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SCROLL_DELIVERY_CANDIDATE_UNSPECIFIED: _ClassVar[ScrollDeliveryCandidate]
    SCROLL_DELIVERY_CANDIDATE_AX_SCROLL: _ClassVar[ScrollDeliveryCandidate]
    SCROLL_DELIVERY_CANDIDATE_WINDOW_TARGETED_WHEEL: _ClassVar[ScrollDeliveryCandidate]
    SCROLL_DELIVERY_CANDIDATE_WINDOW_TARGETED_KEYBOARD_SCROLL: _ClassVar[ScrollDeliveryCandidate]
    SCROLL_DELIVERY_CANDIDATE_FOREGROUND_HID: _ClassVar[ScrollDeliveryCandidate]

class StandardMotionTimingFunction(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    STANDARD_MOTION_TIMING_FUNCTION_UNSPECIFIED: _ClassVar[StandardMotionTimingFunction]
    STANDARD_MOTION_TIMING_FUNCTION_LINEAR: _ClassVar[StandardMotionTimingFunction]
    STANDARD_MOTION_TIMING_FUNCTION_EASE_IN_CUBIC: _ClassVar[StandardMotionTimingFunction]
    STANDARD_MOTION_TIMING_FUNCTION_EASE_OUT_CUBIC: _ClassVar[StandardMotionTimingFunction]
    STANDARD_MOTION_TIMING_FUNCTION_EASE_IN_OUT_CUBIC: _ClassVar[StandardMotionTimingFunction]

class ScrollStreamStopReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SCROLL_STREAM_STOP_REASON_UNSPECIFIED: _ClassVar[ScrollStreamStopReason]
    SCROLL_STREAM_STOP_REASON_STOPPED: _ClassVar[ScrollStreamStopReason]
    SCROLL_STREAM_STOP_REASON_CANCELLED: _ClassVar[ScrollStreamStopReason]
    SCROLL_STREAM_STOP_REASON_LEASE_EXPIRED: _ClassVar[ScrollStreamStopReason]

class ScrollUntilStopReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SCROLL_UNTIL_STOP_REASON_UNSPECIFIED: _ClassVar[ScrollUntilStopReason]
    SCROLL_UNTIL_STOP_REASON_END_BY_NO_VISUAL_PROGRESS: _ClassVar[ScrollUntilStopReason]
    SCROLL_UNTIL_STOP_REASON_TEXT_VISIBLE: _ClassVar[ScrollUntilStopReason]
    SCROLL_UNTIL_STOP_REASON_BUDGET_EXHAUSTED: _ClassVar[ScrollUntilStopReason]
    SCROLL_UNTIL_STOP_REASON_PREDICATE_SATISFIED: _ClassVar[ScrollUntilStopReason]
    SCROLL_UNTIL_STOP_REASON_NO_VISUAL_PROGRESS_FROM_START: _ClassVar[ScrollUntilStopReason]
INPUT_POLICY_UNSPECIFIED: InputPolicy
INPUT_POLICY_BACKGROUND_ONLY: InputPolicy
INPUT_POLICY_BACKGROUND_PREFERRED: InputPolicy
INPUT_POLICY_FOREGROUND_PREFERRED: InputPolicy
WINDOW_CLICK_STRATEGY_UNSPECIFIED: WindowClickStrategy
WINDOW_CLICK_STRATEGY_CHROMIUM_COMPATIBLE: WindowClickStrategy
WINDOW_CLICK_STRATEGY_PID_TARGETED: WindowClickStrategy
TEXT_SUBMIT_UNSPECIFIED: TextSubmit
TEXT_SUBMIT_NONE: TextSubmit
TEXT_SUBMIT_RETURN: TextSubmit
TEXT_SUBMIT_SEARCH: TextSubmit
TEXT_SUBMIT_DONE: TextSubmit
TEXT_SUBMIT_GO: TextSubmit
INPUT_DELIVERY_PATH_UNSPECIFIED: InputDeliveryPath
INPUT_DELIVERY_PATH_NOOP: InputDeliveryPath
INPUT_DELIVERY_PATH_AX_PRESS: InputDeliveryPath
INPUT_DELIVERY_PATH_AX_FOCUS: InputDeliveryPath
INPUT_DELIVERY_PATH_AX_SET_VALUE: InputDeliveryPath
INPUT_DELIVERY_PATH_AX_SCROLL: InputDeliveryPath
INPUT_DELIVERY_PATH_AX_SELECTED_TEXT: InputDeliveryPath
INPUT_DELIVERY_PATH_WINDOW_TARGETED_MOUSE: InputDeliveryPath
INPUT_DELIVERY_PATH_WINDOW_TARGETED_WHEEL: InputDeliveryPath
INPUT_DELIVERY_PATH_WINDOW_TARGETED_KEYBOARD: InputDeliveryPath
INPUT_DELIVERY_PATH_WINDOW_TARGETED_KEYBOARD_SCROLL: InputDeliveryPath
INPUT_DELIVERY_PATH_CLIPBOARD_PASTE: InputDeliveryPath
INPUT_DELIVERY_PATH_FOREGROUND_SYSTEM_EVENTS: InputDeliveryPath
INPUT_DELIVERY_PATH_UNSUPPORTED: InputDeliveryPath
DISTURBANCE_LEVEL_UNSPECIFIED: DisturbanceLevel
DISTURBANCE_LEVEL_NONE: DisturbanceLevel
DISTURBANCE_LEVEL_TEMPORARY: DisturbanceLevel
DISTURBANCE_LEVEL_FOREGROUND: DisturbanceLevel
DISTURBANCE_LEVEL_UNKNOWN: DisturbanceLevel
MOUSE_BUTTON_UNSPECIFIED: MouseButton
MOUSE_BUTTON_LEFT: MouseButton
MOUSE_BUTTON_RIGHT: MouseButton
MOUSE_BUTTON_MIDDLE: MouseButton
SCROLL_DELIVERY_CANDIDATE_UNSPECIFIED: ScrollDeliveryCandidate
SCROLL_DELIVERY_CANDIDATE_AX_SCROLL: ScrollDeliveryCandidate
SCROLL_DELIVERY_CANDIDATE_WINDOW_TARGETED_WHEEL: ScrollDeliveryCandidate
SCROLL_DELIVERY_CANDIDATE_WINDOW_TARGETED_KEYBOARD_SCROLL: ScrollDeliveryCandidate
SCROLL_DELIVERY_CANDIDATE_FOREGROUND_HID: ScrollDeliveryCandidate
STANDARD_MOTION_TIMING_FUNCTION_UNSPECIFIED: StandardMotionTimingFunction
STANDARD_MOTION_TIMING_FUNCTION_LINEAR: StandardMotionTimingFunction
STANDARD_MOTION_TIMING_FUNCTION_EASE_IN_CUBIC: StandardMotionTimingFunction
STANDARD_MOTION_TIMING_FUNCTION_EASE_OUT_CUBIC: StandardMotionTimingFunction
STANDARD_MOTION_TIMING_FUNCTION_EASE_IN_OUT_CUBIC: StandardMotionTimingFunction
SCROLL_STREAM_STOP_REASON_UNSPECIFIED: ScrollStreamStopReason
SCROLL_STREAM_STOP_REASON_STOPPED: ScrollStreamStopReason
SCROLL_STREAM_STOP_REASON_CANCELLED: ScrollStreamStopReason
SCROLL_STREAM_STOP_REASON_LEASE_EXPIRED: ScrollStreamStopReason
SCROLL_UNTIL_STOP_REASON_UNSPECIFIED: ScrollUntilStopReason
SCROLL_UNTIL_STOP_REASON_END_BY_NO_VISUAL_PROGRESS: ScrollUntilStopReason
SCROLL_UNTIL_STOP_REASON_TEXT_VISIBLE: ScrollUntilStopReason
SCROLL_UNTIL_STOP_REASON_BUDGET_EXHAUSTED: ScrollUntilStopReason
SCROLL_UNTIL_STOP_REASON_PREDICATE_SATISFIED: ScrollUntilStopReason
SCROLL_UNTIL_STOP_REASON_NO_VISUAL_PROGRESS_FROM_START: ScrollUntilStopReason

class GetPointerPositionRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetPointerPositionResponse(_message.Message):
    __slots__ = ("point",)
    POINT_FIELD_NUMBER: _ClassVar[int]
    point: _geometry_pb2.ScreenPoint
    def __init__(self, point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ...) -> None: ...

class ClickOptions(_message.Message):
    __slots__ = ("policy", "click", "window_strategy", "modifiers", "button")
    POLICY_FIELD_NUMBER: _ClassVar[int]
    CLICK_FIELD_NUMBER: _ClassVar[int]
    WINDOW_STRATEGY_FIELD_NUMBER: _ClassVar[int]
    MODIFIERS_FIELD_NUMBER: _ClassVar[int]
    BUTTON_FIELD_NUMBER: _ClassVar[int]
    policy: InputPolicy
    click: Click
    window_strategy: WindowClickStrategy
    modifiers: ClickModifiers
    button: MouseButton
    def __init__(self, policy: _Optional[_Union[InputPolicy, str]] = ..., click: _Optional[_Union[Click, _Mapping]] = ..., window_strategy: _Optional[_Union[WindowClickStrategy, str]] = ..., modifiers: _Optional[_Union[ClickModifiers, _Mapping]] = ..., button: _Optional[_Union[MouseButton, str]] = ...) -> None: ...

class ClickModifiers(_message.Message):
    __slots__ = ("shift", "control", "alt", "meta")
    SHIFT_FIELD_NUMBER: _ClassVar[int]
    CONTROL_FIELD_NUMBER: _ClassVar[int]
    ALT_FIELD_NUMBER: _ClassVar[int]
    META_FIELD_NUMBER: _ClassVar[int]
    shift: bool
    control: bool
    alt: bool
    meta: bool
    def __init__(self, shift: bool = ..., control: bool = ..., alt: bool = ..., meta: bool = ...) -> None: ...

class Click(_message.Message):
    __slots__ = ("count", "interval")
    COUNT_FIELD_NUMBER: _ClassVar[int]
    INTERVAL_FIELD_NUMBER: _ClassVar[int]
    count: int
    interval: _duration_pb2.Duration
    def __init__(self, count: _Optional[int] = ..., interval: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class TypeTextOptions(_message.Message):
    __slots__ = ("policy", "replace_existing", "submit", "inter_char_delay", "allow_clipboard_fallback", "settle")
    POLICY_FIELD_NUMBER: _ClassVar[int]
    REPLACE_EXISTING_FIELD_NUMBER: _ClassVar[int]
    SUBMIT_FIELD_NUMBER: _ClassVar[int]
    INTER_CHAR_DELAY_FIELD_NUMBER: _ClassVar[int]
    ALLOW_CLIPBOARD_FALLBACK_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    policy: InputPolicy
    replace_existing: bool
    submit: TextSubmit
    inter_char_delay: _duration_pb2.Duration
    allow_clipboard_fallback: bool
    settle: _duration_pb2.Duration
    def __init__(self, policy: _Optional[_Union[InputPolicy, str]] = ..., replace_existing: bool = ..., submit: _Optional[_Union[TextSubmit, str]] = ..., inter_char_delay: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., allow_clipboard_fallback: bool = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class PasteTextOptions(_message.Message):
    __slots__ = ("replace_existing", "submit", "settle")
    REPLACE_EXISTING_FIELD_NUMBER: _ClassVar[int]
    SUBMIT_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    replace_existing: bool
    submit: TextSubmit
    settle: _duration_pb2.Duration
    def __init__(self, replace_existing: bool = ..., submit: _Optional[_Union[TextSubmit, str]] = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class InputAttempt(_message.Message):
    __slots__ = ("path", "succeeded", "message")
    PATH_FIELD_NUMBER: _ClassVar[int]
    SUCCEEDED_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    path: InputDeliveryPath
    succeeded: bool
    message: str
    def __init__(self, path: _Optional[_Union[InputDeliveryPath, str]] = ..., succeeded: bool = ..., message: _Optional[str] = ...) -> None: ...

class InputActionResult(_message.Message):
    __slots__ = ("selected_path", "attempts", "mouse_disturbance", "focus_disturbance", "clipboard_disturbance", "verified", "applied_timing")
    SELECTED_PATH_FIELD_NUMBER: _ClassVar[int]
    ATTEMPTS_FIELD_NUMBER: _ClassVar[int]
    MOUSE_DISTURBANCE_FIELD_NUMBER: _ClassVar[int]
    FOCUS_DISTURBANCE_FIELD_NUMBER: _ClassVar[int]
    CLIPBOARD_DISTURBANCE_FIELD_NUMBER: _ClassVar[int]
    VERIFIED_FIELD_NUMBER: _ClassVar[int]
    APPLIED_TIMING_FIELD_NUMBER: _ClassVar[int]
    selected_path: InputDeliveryPath
    attempts: _containers.RepeatedCompositeFieldContainer[InputAttempt]
    mouse_disturbance: DisturbanceLevel
    focus_disturbance: DisturbanceLevel
    clipboard_disturbance: DisturbanceLevel
    verified: bool
    applied_timing: AppliedInputTiming
    def __init__(self, selected_path: _Optional[_Union[InputDeliveryPath, str]] = ..., attempts: _Optional[_Iterable[_Union[InputAttempt, _Mapping]]] = ..., mouse_disturbance: _Optional[_Union[DisturbanceLevel, str]] = ..., focus_disturbance: _Optional[_Union[DisturbanceLevel, str]] = ..., clipboard_disturbance: _Optional[_Union[DisturbanceLevel, str]] = ..., verified: bool = ..., applied_timing: _Optional[_Union[AppliedInputTiming, _Mapping]] = ...) -> None: ...

class AppliedInputTiming(_message.Message):
    __slots__ = ("pointer_settle", "button_hold", "modifier_settle")
    POINTER_SETTLE_FIELD_NUMBER: _ClassVar[int]
    BUTTON_HOLD_FIELD_NUMBER: _ClassVar[int]
    MODIFIER_SETTLE_FIELD_NUMBER: _ClassVar[int]
    pointer_settle: _duration_pb2.Duration
    button_hold: _duration_pb2.Duration
    modifier_settle: _duration_pb2.Duration
    def __init__(self, pointer_settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., button_hold: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., modifier_settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class InputActionFailure(_message.Message):
    __slots__ = ("not_delivered", "delivery_uncertain", "submitted")
    NOT_DELIVERED_FIELD_NUMBER: _ClassVar[int]
    DELIVERY_UNCERTAIN_FIELD_NUMBER: _ClassVar[int]
    SUBMITTED_FIELD_NUMBER: _ClassVar[int]
    not_delivered: _empty_pb2.Empty
    delivery_uncertain: InputActionResult
    submitted: InputActionResult
    def __init__(self, not_delivered: _Optional[_Union[_empty_pb2.Empty, _Mapping]] = ..., delivery_uncertain: _Optional[_Union[InputActionResult, _Mapping]] = ..., submitted: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class ClickPointRequest(_message.Message):
    __slots__ = ("position", "options", "window")
    POSITION_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    position: _geometry_pb2.Position
    options: ClickOptions
    window: _window_pb2.WindowRef
    def __init__(self, position: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., options: _Optional[_Union[ClickOptions, _Mapping]] = ..., window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ...) -> None: ...

class ClickPointResponse(_message.Message):
    __slots__ = ("window", "screen_point", "action", "window_point")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    SCREEN_POINT_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    WINDOW_POINT_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    screen_point: _geometry_pb2.ScreenPoint
    action: InputActionResult
    window_point: _geometry_pb2.WindowPoint
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., screen_point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ..., window_point: _Optional[_Union[_geometry_pb2.WindowPoint, _Mapping]] = ...) -> None: ...

class Scroll(_message.Message):
    __slots__ = ("delta_x", "delta_y")
    DELTA_X_FIELD_NUMBER: _ClassVar[int]
    DELTA_Y_FIELD_NUMBER: _ClassVar[int]
    delta_x: float
    delta_y: float
    def __init__(self, delta_x: _Optional[float] = ..., delta_y: _Optional[float] = ...) -> None: ...

class ScrollOptions(_message.Message):
    __slots__ = ("policy", "delivery_candidates", "settle")
    POLICY_FIELD_NUMBER: _ClassVar[int]
    DELIVERY_CANDIDATES_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    policy: InputPolicy
    delivery_candidates: _containers.RepeatedScalarFieldContainer[ScrollDeliveryCandidate]
    settle: _duration_pb2.Duration
    def __init__(self, policy: _Optional[_Union[InputPolicy, str]] = ..., delivery_candidates: _Optional[_Iterable[_Union[ScrollDeliveryCandidate, str]]] = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class ScrollWindowRequest(_message.Message):
    __slots__ = ("window", "point", "scroll", "options")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    SCROLL_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    point: _geometry_pb2.Position
    scroll: Scroll
    options: ScrollOptions
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., scroll: _Optional[_Union[Scroll, _Mapping]] = ..., options: _Optional[_Union[ScrollOptions, _Mapping]] = ...) -> None: ...

class ScrollWindowResponse(_message.Message):
    __slots__ = ("window", "point", "scroll", "action")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    SCROLL_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    point: _geometry_pb2.WindowPoint
    scroll: Scroll
    action: InputActionResult
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.WindowPoint, _Mapping]] = ..., scroll: _Optional[_Union[Scroll, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class CubicBezierMotionTimingFunction(_message.Message):
    __slots__ = ("x1", "y1", "x2", "y2")
    X1_FIELD_NUMBER: _ClassVar[int]
    Y1_FIELD_NUMBER: _ClassVar[int]
    X2_FIELD_NUMBER: _ClassVar[int]
    Y2_FIELD_NUMBER: _ClassVar[int]
    x1: float
    y1: float
    x2: float
    y2: float
    def __init__(self, x1: _Optional[float] = ..., y1: _Optional[float] = ..., x2: _Optional[float] = ..., y2: _Optional[float] = ...) -> None: ...

class MotionTimingFunction(_message.Message):
    __slots__ = ("standard", "cubic_bezier")
    STANDARD_FIELD_NUMBER: _ClassVar[int]
    CUBIC_BEZIER_FIELD_NUMBER: _ClassVar[int]
    standard: StandardMotionTimingFunction
    cubic_bezier: CubicBezierMotionTimingFunction
    def __init__(self, standard: _Optional[_Union[StandardMotionTimingFunction, str]] = ..., cubic_bezier: _Optional[_Union[CubicBezierMotionTimingFunction, _Mapping]] = ...) -> None: ...

class FixedDurationMotionTiming(_message.Message):
    __slots__ = ("duration", "function")
    DURATION_FIELD_NUMBER: _ClassVar[int]
    FUNCTION_FIELD_NUMBER: _ClassVar[int]
    duration: _duration_pb2.Duration
    function: MotionTimingFunction
    def __init__(self, duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., function: _Optional[_Union[MotionTimingFunction, _Mapping]] = ...) -> None: ...

class ScrollMotion(_message.Message):
    __slots__ = ("total", "fixed_duration", "sample_rate_hz")
    TOTAL_FIELD_NUMBER: _ClassVar[int]
    FIXED_DURATION_FIELD_NUMBER: _ClassVar[int]
    SAMPLE_RATE_HZ_FIELD_NUMBER: _ClassVar[int]
    total: Scroll
    fixed_duration: FixedDurationMotionTiming
    sample_rate_hz: int
    def __init__(self, total: _Optional[_Union[Scroll, _Mapping]] = ..., fixed_duration: _Optional[_Union[FixedDurationMotionTiming, _Mapping]] = ..., sample_rate_hz: _Optional[int] = ...) -> None: ...

class ScrollWindowWithMotionRequest(_message.Message):
    __slots__ = ("window", "point", "motion", "options")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    MOTION_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    point: _geometry_pb2.Position
    motion: ScrollMotion
    options: ScrollOptions
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., motion: _Optional[_Union[ScrollMotion, _Mapping]] = ..., options: _Optional[_Union[ScrollOptions, _Mapping]] = ...) -> None: ...

class ScrollMotionStarted(_message.Message):
    __slots__ = ("window", "point", "planned_sample_count", "duration")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    PLANNED_SAMPLE_COUNT_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    point: _geometry_pb2.WindowPoint
    planned_sample_count: int
    duration: _duration_pb2.Duration
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.WindowPoint, _Mapping]] = ..., planned_sample_count: _Optional[int] = ..., duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class ScrollMotionProgress(_message.Message):
    __slots__ = ("sample_index", "scheduled_elapsed", "delivered")
    SAMPLE_INDEX_FIELD_NUMBER: _ClassVar[int]
    SCHEDULED_ELAPSED_FIELD_NUMBER: _ClassVar[int]
    DELIVERED_FIELD_NUMBER: _ClassVar[int]
    sample_index: int
    scheduled_elapsed: _duration_pb2.Duration
    delivered: Scroll
    def __init__(self, sample_index: _Optional[int] = ..., scheduled_elapsed: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., delivered: _Optional[_Union[Scroll, _Mapping]] = ...) -> None: ...

class ScrollMotionCompleted(_message.Message):
    __slots__ = ("delivered", "action")
    DELIVERED_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    delivered: Scroll
    action: InputActionResult
    def __init__(self, delivered: _Optional[_Union[Scroll, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class ScrollWindowWithMotionResponse(_message.Message):
    __slots__ = ("started", "progress", "completed")
    STARTED_FIELD_NUMBER: _ClassVar[int]
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    started: ScrollMotionStarted
    progress: ScrollMotionProgress
    completed: ScrollMotionCompleted
    def __init__(self, started: _Optional[_Union[ScrollMotionStarted, _Mapping]] = ..., progress: _Optional[_Union[ScrollMotionProgress, _Mapping]] = ..., completed: _Optional[_Union[ScrollMotionCompleted, _Mapping]] = ...) -> None: ...

class ScrollVelocity(_message.Message):
    __slots__ = ("delta_x_per_second", "delta_y_per_second")
    DELTA_X_PER_SECOND_FIELD_NUMBER: _ClassVar[int]
    DELTA_Y_PER_SECOND_FIELD_NUMBER: _ClassVar[int]
    delta_x_per_second: float
    delta_y_per_second: float
    def __init__(self, delta_x_per_second: _Optional[float] = ..., delta_y_per_second: _Optional[float] = ...) -> None: ...

class StreamScrollBegin(_message.Message):
    __slots__ = ("window", "point", "options", "sample_rate_hz", "max_acceleration", "lease")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    SAMPLE_RATE_HZ_FIELD_NUMBER: _ClassVar[int]
    MAX_ACCELERATION_FIELD_NUMBER: _ClassVar[int]
    LEASE_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    point: _geometry_pb2.Position
    options: ScrollOptions
    sample_rate_hz: int
    max_acceleration: float
    lease: _duration_pb2.Duration
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., options: _Optional[_Union[ScrollOptions, _Mapping]] = ..., sample_rate_hz: _Optional[int] = ..., max_acceleration: _Optional[float] = ..., lease: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class StreamScrollSetVelocity(_message.Message):
    __slots__ = ("velocity",)
    VELOCITY_FIELD_NUMBER: _ClassVar[int]
    velocity: ScrollVelocity
    def __init__(self, velocity: _Optional[_Union[ScrollVelocity, _Mapping]] = ...) -> None: ...

class StreamScrollStop(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StreamScrollCancel(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StreamWindowScrollRequest(_message.Message):
    __slots__ = ("begin", "set_velocity", "stop", "cancel")
    BEGIN_FIELD_NUMBER: _ClassVar[int]
    SET_VELOCITY_FIELD_NUMBER: _ClassVar[int]
    STOP_FIELD_NUMBER: _ClassVar[int]
    CANCEL_FIELD_NUMBER: _ClassVar[int]
    begin: StreamScrollBegin
    set_velocity: StreamScrollSetVelocity
    stop: StreamScrollStop
    cancel: StreamScrollCancel
    def __init__(self, begin: _Optional[_Union[StreamScrollBegin, _Mapping]] = ..., set_velocity: _Optional[_Union[StreamScrollSetVelocity, _Mapping]] = ..., stop: _Optional[_Union[StreamScrollStop, _Mapping]] = ..., cancel: _Optional[_Union[StreamScrollCancel, _Mapping]] = ...) -> None: ...

class StreamScrollStarted(_message.Message):
    __slots__ = ("window", "point")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    point: _geometry_pb2.WindowPoint
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.WindowPoint, _Mapping]] = ...) -> None: ...

class StreamScrollProgress(_message.Message):
    __slots__ = ("elapsed", "delivered", "velocity")
    ELAPSED_FIELD_NUMBER: _ClassVar[int]
    DELIVERED_FIELD_NUMBER: _ClassVar[int]
    VELOCITY_FIELD_NUMBER: _ClassVar[int]
    elapsed: _duration_pb2.Duration
    delivered: Scroll
    velocity: ScrollVelocity
    def __init__(self, elapsed: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., delivered: _Optional[_Union[Scroll, _Mapping]] = ..., velocity: _Optional[_Union[ScrollVelocity, _Mapping]] = ...) -> None: ...

class StreamScrollCompleted(_message.Message):
    __slots__ = ("delivered", "action", "reason", "elapsed")
    DELIVERED_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    ELAPSED_FIELD_NUMBER: _ClassVar[int]
    delivered: Scroll
    action: InputActionResult
    reason: ScrollStreamStopReason
    elapsed: _duration_pb2.Duration
    def __init__(self, delivered: _Optional[_Union[Scroll, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ..., reason: _Optional[_Union[ScrollStreamStopReason, str]] = ..., elapsed: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class StreamWindowScrollResponse(_message.Message):
    __slots__ = ("started", "progress", "completed")
    STARTED_FIELD_NUMBER: _ClassVar[int]
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    started: StreamScrollStarted
    progress: StreamScrollProgress
    completed: StreamScrollCompleted
    def __init__(self, started: _Optional[_Union[StreamScrollStarted, _Mapping]] = ..., progress: _Optional[_Union[StreamScrollProgress, _Mapping]] = ..., completed: _Optional[_Union[StreamScrollCompleted, _Mapping]] = ...) -> None: ...

class ScrollUntilEnd(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ScrollUntilTextVisible(_message.Message):
    __slots__ = ("query",)
    QUERY_FIELD_NUMBER: _ClassVar[int]
    query: str
    def __init__(self, query: _Optional[str] = ...) -> None: ...

class ScrollUntilOutputOptions(_message.Message):
    __slots__ = ("omit_text",)
    OMIT_TEXT_FIELD_NUMBER: _ClassVar[int]
    omit_text: bool
    def __init__(self, omit_text: bool = ...) -> None: ...

class ScrollUntilBegin(_message.Message):
    __slots__ = ("window", "point", "instant", "motion", "end", "text_visible", "max_steps", "settle", "no_motion_confirmations", "motion_region", "options", "output", "await_decisions")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    INSTANT_FIELD_NUMBER: _ClassVar[int]
    MOTION_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    TEXT_VISIBLE_FIELD_NUMBER: _ClassVar[int]
    MAX_STEPS_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    NO_MOTION_CONFIRMATIONS_FIELD_NUMBER: _ClassVar[int]
    MOTION_REGION_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_FIELD_NUMBER: _ClassVar[int]
    AWAIT_DECISIONS_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    point: _geometry_pb2.Position
    instant: Scroll
    motion: ScrollMotion
    end: ScrollUntilEnd
    text_visible: ScrollUntilTextVisible
    max_steps: int
    settle: _duration_pb2.Duration
    no_motion_confirmations: int
    motion_region: _region_pb2.RelativeRect
    options: ScrollOptions
    output: ScrollUntilOutputOptions
    await_decisions: bool
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., point: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., instant: _Optional[_Union[Scroll, _Mapping]] = ..., motion: _Optional[_Union[ScrollMotion, _Mapping]] = ..., end: _Optional[_Union[ScrollUntilEnd, _Mapping]] = ..., text_visible: _Optional[_Union[ScrollUntilTextVisible, _Mapping]] = ..., max_steps: _Optional[int] = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., no_motion_confirmations: _Optional[int] = ..., motion_region: _Optional[_Union[_region_pb2.RelativeRect, _Mapping]] = ..., options: _Optional[_Union[ScrollOptions, _Mapping]] = ..., output: _Optional[_Union[ScrollUntilOutputOptions, _Mapping]] = ..., await_decisions: bool = ...) -> None: ...

class ScrollUntilDecision(_message.Message):
    __slots__ = ("stop",)
    STOP_FIELD_NUMBER: _ClassVar[int]
    stop: bool
    def __init__(self, stop: bool = ...) -> None: ...

class ScrollWindowUntilRequest(_message.Message):
    __slots__ = ("begin", "decision")
    BEGIN_FIELD_NUMBER: _ClassVar[int]
    DECISION_FIELD_NUMBER: _ClassVar[int]
    begin: ScrollUntilBegin
    decision: ScrollUntilDecision
    def __init__(self, begin: _Optional[_Union[ScrollUntilBegin, _Mapping]] = ..., decision: _Optional[_Union[ScrollUntilDecision, _Mapping]] = ...) -> None: ...

class ViewportPixelMotion(_message.Message):
    __slots__ = ("estimated_shift", "normalized_diff", "no_motion")
    ESTIMATED_SHIFT_FIELD_NUMBER: _ClassVar[int]
    NORMALIZED_DIFF_FIELD_NUMBER: _ClassVar[int]
    NO_MOTION_FIELD_NUMBER: _ClassVar[int]
    estimated_shift: int
    normalized_diff: float
    no_motion: bool
    def __init__(self, estimated_shift: _Optional[int] = ..., normalized_diff: _Optional[float] = ..., no_motion: bool = ...) -> None: ...

class ScrollUntilTextMatch(_message.Message):
    __slots__ = ("text", "bounds")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    BOUNDS_FIELD_NUMBER: _ClassVar[int]
    text: str
    bounds: _geometry_pb2.ScreenRect
    def __init__(self, text: _Optional[str] = ..., bounds: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ...) -> None: ...

class ScrollUntilUpdate(_message.Message):
    __slots__ = ("steps", "delivered", "motion", "no_motion_streak", "capture", "text", "stop", "awaiting_decision")
    STEPS_FIELD_NUMBER: _ClassVar[int]
    DELIVERED_FIELD_NUMBER: _ClassVar[int]
    MOTION_FIELD_NUMBER: _ClassVar[int]
    NO_MOTION_STREAK_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    STOP_FIELD_NUMBER: _ClassVar[int]
    AWAITING_DECISION_FIELD_NUMBER: _ClassVar[int]
    steps: int
    delivered: Scroll
    motion: ViewportPixelMotion
    no_motion_streak: int
    capture: _capture_pb2.CapturedFrame
    text: _text_recognition_pb2.RecognizeTextResponse
    stop: ScrollUntilStopReason
    awaiting_decision: bool
    def __init__(self, steps: _Optional[int] = ..., delivered: _Optional[_Union[Scroll, _Mapping]] = ..., motion: _Optional[_Union[ViewportPixelMotion, _Mapping]] = ..., no_motion_streak: _Optional[int] = ..., capture: _Optional[_Union[_capture_pb2.CapturedFrame, _Mapping]] = ..., text: _Optional[_Union[_text_recognition_pb2.RecognizeTextResponse, _Mapping]] = ..., stop: _Optional[_Union[ScrollUntilStopReason, str]] = ..., awaiting_decision: bool = ...) -> None: ...

class ScrollUntilCompleted(_message.Message):
    __slots__ = ("reason", "steps", "delivered", "action", "text_match", "last_motion")
    REASON_FIELD_NUMBER: _ClassVar[int]
    STEPS_FIELD_NUMBER: _ClassVar[int]
    DELIVERED_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    TEXT_MATCH_FIELD_NUMBER: _ClassVar[int]
    LAST_MOTION_FIELD_NUMBER: _ClassVar[int]
    reason: ScrollUntilStopReason
    steps: int
    delivered: Scroll
    action: InputActionResult
    text_match: ScrollUntilTextMatch
    last_motion: ViewportPixelMotion
    def __init__(self, reason: _Optional[_Union[ScrollUntilStopReason, str]] = ..., steps: _Optional[int] = ..., delivered: _Optional[_Union[Scroll, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ..., text_match: _Optional[_Union[ScrollUntilTextMatch, _Mapping]] = ..., last_motion: _Optional[_Union[ViewportPixelMotion, _Mapping]] = ...) -> None: ...

class ScrollWindowUntilResponse(_message.Message):
    __slots__ = ("update", "completed")
    UPDATE_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    update: ScrollUntilUpdate
    completed: ScrollUntilCompleted
    def __init__(self, update: _Optional[_Union[ScrollUntilUpdate, _Mapping]] = ..., completed: _Optional[_Union[ScrollUntilCompleted, _Mapping]] = ...) -> None: ...

class ScrollPointRequest(_message.Message):
    __slots__ = ("position", "scroll", "settle")
    POSITION_FIELD_NUMBER: _ClassVar[int]
    SCROLL_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    position: _geometry_pb2.Position
    scroll: Scroll
    settle: _duration_pb2.Duration
    def __init__(self, position: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ..., scroll: _Optional[_Union[Scroll, _Mapping]] = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class ScrollPointResponse(_message.Message):
    __slots__ = ("screen_point", "action")
    SCREEN_POINT_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    screen_point: _geometry_pb2.ScreenPoint
    action: InputActionResult
    def __init__(self, screen_point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class MouseCurrentPosition(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class MouseStart(_message.Message):
    __slots__ = ("point", "current")
    POINT_FIELD_NUMBER: _ClassVar[int]
    CURRENT_FIELD_NUMBER: _ClassVar[int]
    point: _geometry_pb2.ScreenPoint
    current: MouseCurrentPosition
    def __init__(self, point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., current: _Optional[_Union[MouseCurrentPosition, _Mapping]] = ...) -> None: ...

class MouseCurvePoint(_message.Message):
    __slots__ = ("x", "y")
    X_FIELD_NUMBER: _ClassVar[int]
    Y_FIELD_NUMBER: _ClassVar[int]
    x: float
    y: float
    def __init__(self, x: _Optional[float] = ..., y: _Optional[float] = ...) -> None: ...

class MouseCubicBezierSegment(_message.Message):
    __slots__ = ("control_1", "control_2", "end")
    CONTROL_1_FIELD_NUMBER: _ClassVar[int]
    CONTROL_2_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    control_1: MouseCurvePoint
    control_2: MouseCurvePoint
    end: MouseCurvePoint
    def __init__(self, control_1: _Optional[_Union[MouseCurvePoint, _Mapping]] = ..., control_2: _Optional[_Union[MouseCurvePoint, _Mapping]] = ..., end: _Optional[_Union[MouseCurvePoint, _Mapping]] = ...) -> None: ...

class MouseCurve(_message.Message):
    __slots__ = ("start", "segments")
    START_FIELD_NUMBER: _ClassVar[int]
    SEGMENTS_FIELD_NUMBER: _ClassVar[int]
    start: MouseCurvePoint
    segments: _containers.RepeatedCompositeFieldContainer[MouseCubicBezierSegment]
    def __init__(self, start: _Optional[_Union[MouseCurvePoint, _Mapping]] = ..., segments: _Optional[_Iterable[_Union[MouseCubicBezierSegment, _Mapping]]] = ...) -> None: ...

class MouseCurveMapping(_message.Message):
    __slots__ = ("width", "height")
    WIDTH_FIELD_NUMBER: _ClassVar[int]
    HEIGHT_FIELD_NUMBER: _ClassVar[int]
    width: float
    height: float
    def __init__(self, width: _Optional[float] = ..., height: _Optional[float] = ...) -> None: ...

class MouseMotionOptions(_message.Message):
    __slots__ = ("duration", "sample_rate_hz", "curve_tolerance")
    DURATION_FIELD_NUMBER: _ClassVar[int]
    SAMPLE_RATE_HZ_FIELD_NUMBER: _ClassVar[int]
    CURVE_TOLERANCE_FIELD_NUMBER: _ClassVar[int]
    duration: _duration_pb2.Duration
    sample_rate_hz: int
    curve_tolerance: float
    def __init__(self, duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., sample_rate_hz: _Optional[int] = ..., curve_tolerance: _Optional[float] = ...) -> None: ...

class MoveMouseRequest(_message.Message):
    __slots__ = ("start", "curve", "mapping", "options", "mouse", "target")
    START_FIELD_NUMBER: _ClassVar[int]
    CURVE_FIELD_NUMBER: _ClassVar[int]
    MAPPING_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    MOUSE_FIELD_NUMBER: _ClassVar[int]
    TARGET_FIELD_NUMBER: _ClassVar[int]
    start: MouseStart
    curve: MouseCurve
    mapping: MouseCurveMapping
    options: MouseMotionOptions
    mouse: int
    target: InputTarget
    def __init__(self, start: _Optional[_Union[MouseStart, _Mapping]] = ..., curve: _Optional[_Union[MouseCurve, _Mapping]] = ..., mapping: _Optional[_Union[MouseCurveMapping, _Mapping]] = ..., options: _Optional[_Union[MouseMotionOptions, _Mapping]] = ..., mouse: _Optional[int] = ..., target: _Optional[_Union[InputTarget, _Mapping]] = ...) -> None: ...

class MouseMotionStarted(_message.Message):
    __slots__ = ("resolved_start", "planned_sample_count", "duration")
    RESOLVED_START_FIELD_NUMBER: _ClassVar[int]
    PLANNED_SAMPLE_COUNT_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    resolved_start: _geometry_pb2.ScreenPoint
    planned_sample_count: int
    duration: _duration_pb2.Duration
    def __init__(self, resolved_start: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., planned_sample_count: _Optional[int] = ..., duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class MouseMotionProgress(_message.Message):
    __slots__ = ("sample_index", "point", "scheduled_elapsed")
    SAMPLE_INDEX_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    SCHEDULED_ELAPSED_FIELD_NUMBER: _ClassVar[int]
    sample_index: int
    point: _geometry_pb2.ScreenPoint
    scheduled_elapsed: _duration_pb2.Duration
    def __init__(self, sample_index: _Optional[int] = ..., point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., scheduled_elapsed: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class MouseMotionCompleted(_message.Message):
    __slots__ = ("point", "action")
    POINT_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    point: _geometry_pb2.ScreenPoint
    action: InputActionResult
    def __init__(self, point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class MoveMouseStreamResponse(_message.Message):
    __slots__ = ("started", "progress", "completed")
    STARTED_FIELD_NUMBER: _ClassVar[int]
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    started: MouseMotionStarted
    progress: MouseMotionProgress
    completed: MouseMotionCompleted
    def __init__(self, started: _Optional[_Union[MouseMotionStarted, _Mapping]] = ..., progress: _Optional[_Union[MouseMotionProgress, _Mapping]] = ..., completed: _Optional[_Union[MouseMotionCompleted, _Mapping]] = ...) -> None: ...

class StreamMouseMotionBegin(_message.Message):
    __slots__ = ("target", "mouse", "start", "curve_start", "mapping", "options")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    MOUSE_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    CURVE_START_FIELD_NUMBER: _ClassVar[int]
    MAPPING_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    target: InputTarget
    mouse: int
    start: MouseStart
    curve_start: MouseCurvePoint
    mapping: MouseCurveMapping
    options: MouseMotionOptions
    def __init__(self, target: _Optional[_Union[InputTarget, _Mapping]] = ..., mouse: _Optional[int] = ..., start: _Optional[_Union[MouseStart, _Mapping]] = ..., curve_start: _Optional[_Union[MouseCurvePoint, _Mapping]] = ..., mapping: _Optional[_Union[MouseCurveMapping, _Mapping]] = ..., options: _Optional[_Union[MouseMotionOptions, _Mapping]] = ...) -> None: ...

class StreamMouseMotionAppend(_message.Message):
    __slots__ = ("sequence", "segments")
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    SEGMENTS_FIELD_NUMBER: _ClassVar[int]
    sequence: int
    segments: _containers.RepeatedCompositeFieldContainer[MouseCubicBezierSegment]
    def __init__(self, sequence: _Optional[int] = ..., segments: _Optional[_Iterable[_Union[MouseCubicBezierSegment, _Mapping]]] = ...) -> None: ...

class StreamMouseMotionFinish(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StreamMouseMotionCancel(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StreamMouseMotionRequest(_message.Message):
    __slots__ = ("begin", "append", "finish", "cancel")
    BEGIN_FIELD_NUMBER: _ClassVar[int]
    APPEND_FIELD_NUMBER: _ClassVar[int]
    FINISH_FIELD_NUMBER: _ClassVar[int]
    CANCEL_FIELD_NUMBER: _ClassVar[int]
    begin: StreamMouseMotionBegin
    append: StreamMouseMotionAppend
    finish: StreamMouseMotionFinish
    cancel: StreamMouseMotionCancel
    def __init__(self, begin: _Optional[_Union[StreamMouseMotionBegin, _Mapping]] = ..., append: _Optional[_Union[StreamMouseMotionAppend, _Mapping]] = ..., finish: _Optional[_Union[StreamMouseMotionFinish, _Mapping]] = ..., cancel: _Optional[_Union[StreamMouseMotionCancel, _Mapping]] = ...) -> None: ...

class StreamMouseMotionAccepted(_message.Message):
    __slots__ = ("next_sequence",)
    NEXT_SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    next_sequence: int
    def __init__(self, next_sequence: _Optional[int] = ...) -> None: ...

class MouseMotionCancelled(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class StreamMouseMotionResponse(_message.Message):
    __slots__ = ("accepted", "started", "progress", "completed", "cancelled")
    ACCEPTED_FIELD_NUMBER: _ClassVar[int]
    STARTED_FIELD_NUMBER: _ClassVar[int]
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    CANCELLED_FIELD_NUMBER: _ClassVar[int]
    accepted: StreamMouseMotionAccepted
    started: MouseMotionStarted
    progress: MouseMotionProgress
    completed: MouseMotionCompleted
    cancelled: MouseMotionCancelled
    def __init__(self, accepted: _Optional[_Union[StreamMouseMotionAccepted, _Mapping]] = ..., started: _Optional[_Union[MouseMotionStarted, _Mapping]] = ..., progress: _Optional[_Union[MouseMotionProgress, _Mapping]] = ..., completed: _Optional[_Union[MouseMotionCompleted, _Mapping]] = ..., cancelled: _Optional[_Union[MouseMotionCancelled, _Mapping]] = ...) -> None: ...

class TypeTextRequest(_message.Message):
    __slots__ = ("text", "options")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    text: str
    options: TypeTextOptions
    def __init__(self, text: _Optional[str] = ..., options: _Optional[_Union[TypeTextOptions, _Mapping]] = ...) -> None: ...

class TypeTextResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class PasteTextRequest(_message.Message):
    __slots__ = ("text", "options")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    text: str
    options: PasteTextOptions
    def __init__(self, text: _Optional[str] = ..., options: _Optional[_Union[PasteTextOptions, _Mapping]] = ...) -> None: ...

class PasteTextResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class InputTarget(_message.Message):
    __slots__ = ("window", "application_id", "foreground")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_ID_FIELD_NUMBER: _ClassVar[int]
    FOREGROUND_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    application_id: str
    foreground: bool
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., application_id: _Optional[str] = ..., foreground: bool = ...) -> None: ...

class PressKeysOptions(_message.Message):
    __slots__ = ("keys", "count", "interval", "settle")
    KEYS_FIELD_NUMBER: _ClassVar[int]
    COUNT_FIELD_NUMBER: _ClassVar[int]
    INTERVAL_FIELD_NUMBER: _ClassVar[int]
    SETTLE_FIELD_NUMBER: _ClassVar[int]
    keys: _containers.RepeatedScalarFieldContainer[str]
    count: int
    interval: _duration_pb2.Duration
    settle: _duration_pb2.Duration
    def __init__(self, keys: _Optional[_Iterable[str]] = ..., count: _Optional[int] = ..., interval: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., settle: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class KeyboardPress(_message.Message):
    __slots__ = ("options", "policy")
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    POLICY_FIELD_NUMBER: _ClassVar[int]
    options: PressKeysOptions
    policy: InputPolicy
    def __init__(self, options: _Optional[_Union[PressKeysOptions, _Mapping]] = ..., policy: _Optional[_Union[InputPolicy, str]] = ...) -> None: ...

class KeyboardPaste(_message.Message):
    __slots__ = ("text", "options", "policy")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    POLICY_FIELD_NUMBER: _ClassVar[int]
    text: str
    options: PasteTextOptions
    policy: InputPolicy
    def __init__(self, text: _Optional[str] = ..., options: _Optional[_Union[PasteTextOptions, _Mapping]] = ..., policy: _Optional[_Union[InputPolicy, str]] = ...) -> None: ...

class KeyboardInput(_message.Message):
    __slots__ = ("press", "type_text", "paste_text")
    PRESS_FIELD_NUMBER: _ClassVar[int]
    TYPE_TEXT_FIELD_NUMBER: _ClassVar[int]
    PASTE_TEXT_FIELD_NUMBER: _ClassVar[int]
    press: KeyboardPress
    type_text: TypeTextRequest
    paste_text: KeyboardPaste
    def __init__(self, press: _Optional[_Union[KeyboardPress, _Mapping]] = ..., type_text: _Optional[_Union[TypeTextRequest, _Mapping]] = ..., paste_text: _Optional[_Union[KeyboardPaste, _Mapping]] = ...) -> None: ...

class PerformKeyboardInputsRequest(_message.Message):
    __slots__ = ("target", "inputs", "dry_run")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    INPUTS_FIELD_NUMBER: _ClassVar[int]
    DRY_RUN_FIELD_NUMBER: _ClassVar[int]
    target: InputTarget
    inputs: _containers.RepeatedCompositeFieldContainer[KeyboardInput]
    dry_run: bool
    def __init__(self, target: _Optional[_Union[InputTarget, _Mapping]] = ..., inputs: _Optional[_Iterable[_Union[KeyboardInput, _Mapping]]] = ..., dry_run: bool = ...) -> None: ...

class PerformKeyboardInputsResponse(_message.Message):
    __slots__ = ("actions",)
    ACTIONS_FIELD_NUMBER: _ClassVar[int]
    actions: _containers.RepeatedCompositeFieldContainer[InputActionResult]
    def __init__(self, actions: _Optional[_Iterable[_Union[InputActionResult, _Mapping]]] = ...) -> None: ...

class KeyboardInputProgress(_message.Message):
    __slots__ = ("completed", "action_index", "completed_presses")
    COMPLETED_FIELD_NUMBER: _ClassVar[int]
    ACTION_INDEX_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_PRESSES_FIELD_NUMBER: _ClassVar[int]
    completed: _containers.RepeatedCompositeFieldContainer[InputActionResult]
    action_index: int
    completed_presses: int
    def __init__(self, completed: _Optional[_Iterable[_Union[InputActionResult, _Mapping]]] = ..., action_index: _Optional[int] = ..., completed_presses: _Optional[int] = ...) -> None: ...

class PressKeysRequest(_message.Message):
    __slots__ = ("target", "options", "policy", "dry_run")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    OPTIONS_FIELD_NUMBER: _ClassVar[int]
    POLICY_FIELD_NUMBER: _ClassVar[int]
    DRY_RUN_FIELD_NUMBER: _ClassVar[int]
    target: InputTarget
    options: PressKeysOptions
    policy: InputPolicy
    dry_run: bool
    def __init__(self, target: _Optional[_Union[InputTarget, _Mapping]] = ..., options: _Optional[_Union[PressKeysOptions, _Mapping]] = ..., policy: _Optional[_Union[InputPolicy, str]] = ..., dry_run: bool = ...) -> None: ...

class PressKeysResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class KeyDownRequest(_message.Message):
    __slots__ = ("target", "keys", "policy", "timeout")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    KEYS_FIELD_NUMBER: _ClassVar[int]
    POLICY_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    target: InputTarget
    keys: _containers.RepeatedScalarFieldContainer[str]
    policy: InputPolicy
    timeout: _duration_pb2.Duration
    def __init__(self, target: _Optional[_Union[InputTarget, _Mapping]] = ..., keys: _Optional[_Iterable[str]] = ..., policy: _Optional[_Union[InputPolicy, str]] = ..., timeout: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class KeyDownResponse(_message.Message):
    __slots__ = ("hold_id", "action")
    HOLD_ID_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    hold_id: int
    action: InputActionResult
    def __init__(self, hold_id: _Optional[int] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class KeyUpRequest(_message.Message):
    __slots__ = ("hold_id",)
    HOLD_ID_FIELD_NUMBER: _ClassVar[int]
    hold_id: int
    def __init__(self, hold_id: _Optional[int] = ...) -> None: ...

class KeyUpResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class HoldKeysRequest(_message.Message):
    __slots__ = ("target", "keys", "policy", "duration")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    KEYS_FIELD_NUMBER: _ClassVar[int]
    POLICY_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    target: InputTarget
    keys: _containers.RepeatedScalarFieldContainer[str]
    policy: InputPolicy
    duration: _duration_pb2.Duration
    def __init__(self, target: _Optional[_Union[InputTarget, _Mapping]] = ..., keys: _Optional[_Iterable[str]] = ..., policy: _Optional[_Union[InputPolicy, str]] = ..., duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class HoldKeysResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class CreateMouseRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class CreateMouseResponse(_message.Message):
    __slots__ = ("mouse",)
    MOUSE_FIELD_NUMBER: _ClassVar[int]
    mouse: int
    def __init__(self, mouse: _Optional[int] = ...) -> None: ...

class DeleteMouseRequest(_message.Message):
    __slots__ = ("mouse",)
    MOUSE_FIELD_NUMBER: _ClassVar[int]
    mouse: int
    def __init__(self, mouse: _Optional[int] = ...) -> None: ...

class DeleteMouseResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class MouseDownRequest(_message.Message):
    __slots__ = ("mouse", "point", "button", "timeout", "target")
    MOUSE_FIELD_NUMBER: _ClassVar[int]
    POINT_FIELD_NUMBER: _ClassVar[int]
    BUTTON_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    TARGET_FIELD_NUMBER: _ClassVar[int]
    mouse: int
    point: _geometry_pb2.ScreenPoint
    button: MouseButton
    timeout: _duration_pb2.Duration
    target: InputTarget
    def __init__(self, mouse: _Optional[int] = ..., point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., button: _Optional[_Union[MouseButton, str]] = ..., timeout: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., target: _Optional[_Union[InputTarget, _Mapping]] = ...) -> None: ...

class MouseDownResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class MouseUpRequest(_message.Message):
    __slots__ = ("mouse",)
    MOUSE_FIELD_NUMBER: _ClassVar[int]
    mouse: int
    def __init__(self, mouse: _Optional[int] = ...) -> None: ...

class MouseUpResponse(_message.Message):
    __slots__ = ("action",)
    ACTION_FIELD_NUMBER: _ClassVar[int]
    action: InputActionResult
    def __init__(self, action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...

class DragMouseRequest(_message.Message):
    __slots__ = ("movement", "button")
    MOVEMENT_FIELD_NUMBER: _ClassVar[int]
    BUTTON_FIELD_NUMBER: _ClassVar[int]
    movement: MoveMouseRequest
    button: MouseButton
    def __init__(self, movement: _Optional[_Union[MoveMouseRequest, _Mapping]] = ..., button: _Optional[_Union[MouseButton, str]] = ...) -> None: ...

class DragMouseResponse(_message.Message):
    __slots__ = ("point", "action")
    POINT_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    point: _geometry_pb2.ScreenPoint
    action: InputActionResult
    def __init__(self, point: _Optional[_Union[_geometry_pb2.ScreenPoint, _Mapping]] = ..., action: _Optional[_Union[InputActionResult, _Mapping]] = ...) -> None: ...
