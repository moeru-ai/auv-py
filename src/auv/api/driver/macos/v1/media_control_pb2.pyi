from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class GetNowPlayingRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetNowPlayingResponse(_message.Message):
    __slots__ = ("state",)
    STATE_FIELD_NUMBER: _ClassVar[int]
    state: NowPlayingState
    def __init__(self, state: _Optional[_Union[NowPlayingState, _Mapping]] = ...) -> None: ...

class PlayMediaRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class PlayMediaResponse(_message.Message):
    __slots__ = ("outcome",)
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    outcome: MediaControlOutcome
    def __init__(self, outcome: _Optional[_Union[MediaControlOutcome, _Mapping]] = ...) -> None: ...

class PauseMediaRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class PauseMediaResponse(_message.Message):
    __slots__ = ("outcome",)
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    outcome: MediaControlOutcome
    def __init__(self, outcome: _Optional[_Union[MediaControlOutcome, _Mapping]] = ...) -> None: ...

class ToggleMediaPlaybackRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ToggleMediaPlaybackResponse(_message.Message):
    __slots__ = ("outcome",)
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    outcome: MediaControlOutcome
    def __init__(self, outcome: _Optional[_Union[MediaControlOutcome, _Mapping]] = ...) -> None: ...

class SkipToNextTrackRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SkipToNextTrackResponse(_message.Message):
    __slots__ = ("outcome",)
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    outcome: MediaControlOutcome
    def __init__(self, outcome: _Optional[_Union[MediaControlOutcome, _Mapping]] = ...) -> None: ...

class SkipToPreviousTrackRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SkipToPreviousTrackResponse(_message.Message):
    __slots__ = ("outcome",)
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    outcome: MediaControlOutcome
    def __init__(self, outcome: _Optional[_Union[MediaControlOutcome, _Mapping]] = ...) -> None: ...

class MediaControlOutcome(_message.Message):
    __slots__ = ("before", "after", "verified")
    BEFORE_FIELD_NUMBER: _ClassVar[int]
    AFTER_FIELD_NUMBER: _ClassVar[int]
    VERIFIED_FIELD_NUMBER: _ClassVar[int]
    before: NowPlayingState
    after: NowPlayingState
    verified: bool
    def __init__(self, before: _Optional[_Union[NowPlayingState, _Mapping]] = ..., after: _Optional[_Union[NowPlayingState, _Mapping]] = ..., verified: bool = ...) -> None: ...

class NowPlayingState(_message.Message):
    __slots__ = ("present", "is_playing", "source_bundle_id", "title", "artist", "album", "duration_seconds", "elapsed_seconds", "playback_rate", "content_item_id", "supports_like", "is_liked")
    PRESENT_FIELD_NUMBER: _ClassVar[int]
    IS_PLAYING_FIELD_NUMBER: _ClassVar[int]
    SOURCE_BUNDLE_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    ARTIST_FIELD_NUMBER: _ClassVar[int]
    ALBUM_FIELD_NUMBER: _ClassVar[int]
    DURATION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    ELAPSED_SECONDS_FIELD_NUMBER: _ClassVar[int]
    PLAYBACK_RATE_FIELD_NUMBER: _ClassVar[int]
    CONTENT_ITEM_ID_FIELD_NUMBER: _ClassVar[int]
    SUPPORTS_LIKE_FIELD_NUMBER: _ClassVar[int]
    IS_LIKED_FIELD_NUMBER: _ClassVar[int]
    present: bool
    is_playing: bool
    source_bundle_id: str
    title: str
    artist: str
    album: str
    duration_seconds: float
    elapsed_seconds: float
    playback_rate: float
    content_item_id: str
    supports_like: bool
    is_liked: bool
    def __init__(self, present: bool = ..., is_playing: bool = ..., source_bundle_id: _Optional[str] = ..., title: _Optional[str] = ..., artist: _Optional[str] = ..., album: _Optional[str] = ..., duration_seconds: _Optional[float] = ..., elapsed_seconds: _Optional[float] = ..., playback_rate: _Optional[float] = ..., content_item_id: _Optional[str] = ..., supports_like: bool = ..., is_liked: bool = ...) -> None: ...
