from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import capture_pb2 as _capture_pb2
from auv.api.driver.v1 import display_pb2 as _display_pb2
from auv.api.driver.v1 import geometry_pb2 as _geometry_pb2
from auv.api.driver.v1 import window_pb2 as _window_pb2
from auv.api.image.v1 import region_pb2 as _region_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class RecognizedText(_message.Message):
    __slots__ = ("text", "bounds", "confidence")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    BOUNDS_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    text: str
    bounds: _geometry_pb2.ScreenRect
    confidence: float
    def __init__(self, text: _Optional[str] = ..., bounds: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., confidence: _Optional[float] = ...) -> None: ...

class TextMatch(_message.Message):
    __slots__ = ("text", "bounds", "confidence")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    BOUNDS_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    text: str
    bounds: _geometry_pb2.ScreenRect
    confidence: float
    def __init__(self, text: _Optional[str] = ..., bounds: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., confidence: _Optional[float] = ...) -> None: ...

class RecognizeTextRequest(_message.Message):
    __slots__ = ("capture_ref", "image", "region", "screen_region", "custom_words", "recognition_languages")
    CAPTURE_REF_FIELD_NUMBER: _ClassVar[int]
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    SCREEN_REGION_FIELD_NUMBER: _ClassVar[int]
    CUSTOM_WORDS_FIELD_NUMBER: _ClassVar[int]
    RECOGNITION_LANGUAGES_FIELD_NUMBER: _ClassVar[int]
    capture_ref: _capture_pb2.CaptureRef
    image: _capture_pb2.ImageFrame
    region: _region_pb2.RelativeRect
    screen_region: _geometry_pb2.ScreenRect
    custom_words: _containers.RepeatedScalarFieldContainer[str]
    recognition_languages: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, capture_ref: _Optional[_Union[_capture_pb2.CaptureRef, _Mapping]] = ..., image: _Optional[_Union[_capture_pb2.ImageFrame, _Mapping]] = ..., region: _Optional[_Union[_region_pb2.RelativeRect, _Mapping]] = ..., screen_region: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., custom_words: _Optional[_Iterable[str]] = ..., recognition_languages: _Optional[_Iterable[str]] = ...) -> None: ...

class RecognizeTextResponse(_message.Message):
    __slots__ = ("text", "regions", "origin")
    TEXT_FIELD_NUMBER: _ClassVar[int]
    REGIONS_FIELD_NUMBER: _ClassVar[int]
    ORIGIN_FIELD_NUMBER: _ClassVar[int]
    text: str
    regions: _containers.RepeatedCompositeFieldContainer[RecognizedText]
    origin: _geometry_pb2.Position
    def __init__(self, text: _Optional[str] = ..., regions: _Optional[_Iterable[_Union[RecognizedText, _Mapping]]] = ..., origin: _Optional[_Union[_geometry_pb2.Position, _Mapping]] = ...) -> None: ...

class FindWindowTextRequest(_message.Message):
    __slots__ = ("window", "query", "region", "screen_region", "custom_words", "recognition_languages")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    QUERY_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    SCREEN_REGION_FIELD_NUMBER: _ClassVar[int]
    CUSTOM_WORDS_FIELD_NUMBER: _ClassVar[int]
    RECOGNITION_LANGUAGES_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.WindowRef
    query: str
    region: _region_pb2.RelativeRect
    screen_region: _geometry_pb2.ScreenRect
    custom_words: _containers.RepeatedScalarFieldContainer[str]
    recognition_languages: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, window: _Optional[_Union[_window_pb2.WindowRef, _Mapping]] = ..., query: _Optional[str] = ..., region: _Optional[_Union[_region_pb2.RelativeRect, _Mapping]] = ..., screen_region: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., custom_words: _Optional[_Iterable[str]] = ..., recognition_languages: _Optional[_Iterable[str]] = ...) -> None: ...

class FindWindowTextResponse(_message.Message):
    __slots__ = ("window", "matches", "capture")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    MATCHES_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    window: _window_pb2.Window
    matches: _containers.RepeatedCompositeFieldContainer[TextMatch]
    capture: _capture_pb2.CapturedFrame
    def __init__(self, window: _Optional[_Union[_window_pb2.Window, _Mapping]] = ..., matches: _Optional[_Iterable[_Union[TextMatch, _Mapping]]] = ..., capture: _Optional[_Union[_capture_pb2.CapturedFrame, _Mapping]] = ...) -> None: ...

class FindDisplayTextRequest(_message.Message):
    __slots__ = ("selector", "query", "region", "screen_region", "custom_words", "recognition_languages")
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    QUERY_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    SCREEN_REGION_FIELD_NUMBER: _ClassVar[int]
    CUSTOM_WORDS_FIELD_NUMBER: _ClassVar[int]
    RECOGNITION_LANGUAGES_FIELD_NUMBER: _ClassVar[int]
    selector: _display_pb2.DisplaySelector
    query: str
    region: _region_pb2.RelativeRect
    screen_region: _geometry_pb2.ScreenRect
    custom_words: _containers.RepeatedScalarFieldContainer[str]
    recognition_languages: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, selector: _Optional[_Union[_display_pb2.DisplaySelector, _Mapping]] = ..., query: _Optional[str] = ..., region: _Optional[_Union[_region_pb2.RelativeRect, _Mapping]] = ..., screen_region: _Optional[_Union[_geometry_pb2.ScreenRect, _Mapping]] = ..., custom_words: _Optional[_Iterable[str]] = ..., recognition_languages: _Optional[_Iterable[str]] = ...) -> None: ...

class FindDisplayTextResponse(_message.Message):
    __slots__ = ("display", "matches", "capture")
    DISPLAY_FIELD_NUMBER: _ClassVar[int]
    MATCHES_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    display: _display_pb2.Display
    matches: _containers.RepeatedCompositeFieldContainer[TextMatch]
    capture: _capture_pb2.CapturedFrame
    def __init__(self, display: _Optional[_Union[_display_pb2.Display, _Mapping]] = ..., matches: _Optional[_Iterable[_Union[TextMatch, _Mapping]]] = ..., capture: _Optional[_Union[_capture_pb2.CapturedFrame, _Mapping]] = ...) -> None: ...
