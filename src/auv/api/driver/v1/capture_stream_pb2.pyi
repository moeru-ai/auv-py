import datetime

from auv.api.annotations.v1 import annotations_pb2 as _annotations_pb2
from auv.api.driver.v1 import capture_pb2 as _capture_pb2
from auv.api.driver.v1 import recent_frames_pb2 as _recent_frames_pb2
from auv.api.image.v1 import image_pb2 as _image_pb2
from google.protobuf import duration_pb2 as _duration_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class StreamState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    STREAM_STATE_UNSPECIFIED: _ClassVar[StreamState]
    STREAM_STATE_OPENING: _ClassVar[StreamState]
    STREAM_STATE_LIVE: _ClassVar[StreamState]
    STREAM_STATE_SUSPENDED: _ClassVar[StreamState]
    STREAM_STATE_LOST: _ClassVar[StreamState]
    STREAM_STATE_DISPLAY_OFF: _ClassVar[StreamState]

class VideoCodec(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_CODEC_UNSPECIFIED: _ClassVar[VideoCodec]
    VIDEO_CODEC_H264: _ClassVar[VideoCodec]

class VideoGapCause(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    VIDEO_GAP_CAUSE_UNSPECIFIED: _ClassVar[VideoGapCause]
    VIDEO_GAP_CAUSE_SUBSCRIBER_BEHIND: _ClassVar[VideoGapCause]
    VIDEO_GAP_CAUSE_ENCODER_ERROR: _ClassVar[VideoGapCause]
STREAM_STATE_UNSPECIFIED: StreamState
STREAM_STATE_OPENING: StreamState
STREAM_STATE_LIVE: StreamState
STREAM_STATE_SUSPENDED: StreamState
STREAM_STATE_LOST: StreamState
STREAM_STATE_DISPLAY_OFF: StreamState
VIDEO_CODEC_UNSPECIFIED: VideoCodec
VIDEO_CODEC_H264: VideoCodec
VIDEO_GAP_CAUSE_UNSPECIFIED: VideoGapCause
VIDEO_GAP_CAUSE_SUBSCRIBER_BEHIND: VideoGapCause
VIDEO_GAP_CAUSE_ENCODER_ERROR: VideoGapCause

class StreamLeaseRef(_message.Message):
    __slots__ = ("lease_id",)
    LEASE_ID_FIELD_NUMBER: _ClassVar[int]
    lease_id: str
    def __init__(self, lease_id: _Optional[str] = ...) -> None: ...

class StreamSelector(_message.Message):
    __slots__ = ("target", "lease")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    LEASE_FIELD_NUMBER: _ClassVar[int]
    target: _recent_frames_pb2.CaptureTarget
    lease: StreamLeaseRef
    def __init__(self, target: _Optional[_Union[_recent_frames_pb2.CaptureTarget, _Mapping]] = ..., lease: _Optional[_Union[StreamLeaseRef, _Mapping]] = ...) -> None: ...

class StreamStatus(_message.Message):
    __slots__ = ("stream", "state", "reason", "pixel_size")
    STREAM_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    PIXEL_SIZE_FIELD_NUMBER: _ClassVar[int]
    stream: _capture_pb2.CaptureStreamRef
    state: StreamState
    reason: str
    pixel_size: _image_pb2.PixelSize
    def __init__(self, stream: _Optional[_Union[_capture_pb2.CaptureStreamRef, _Mapping]] = ..., state: _Optional[_Union[StreamState, str]] = ..., reason: _Optional[str] = ..., pixel_size: _Optional[_Union[_image_pb2.PixelSize, _Mapping]] = ...) -> None: ...

class StreamProfile(_message.Message):
    __slots__ = ("resolution", "max_fps")
    RESOLUTION_FIELD_NUMBER: _ClassVar[int]
    MAX_FPS_FIELD_NUMBER: _ClassVar[int]
    resolution: _capture_pb2.CaptureResolution
    max_fps: int
    def __init__(self, resolution: _Optional[_Union[_capture_pb2.CaptureResolution, str]] = ..., max_fps: _Optional[int] = ...) -> None: ...

class OpenCaptureStreamRequest(_message.Message):
    __slots__ = ("target", "profile", "idle_timeout")
    TARGET_FIELD_NUMBER: _ClassVar[int]
    PROFILE_FIELD_NUMBER: _ClassVar[int]
    IDLE_TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    target: _recent_frames_pb2.CaptureTarget
    profile: StreamProfile
    idle_timeout: _duration_pb2.Duration
    def __init__(self, target: _Optional[_Union[_recent_frames_pb2.CaptureTarget, _Mapping]] = ..., profile: _Optional[_Union[StreamProfile, _Mapping]] = ..., idle_timeout: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class OpenCaptureStreamResponse(_message.Message):
    __slots__ = ("stream", "lease", "status")
    STREAM_FIELD_NUMBER: _ClassVar[int]
    LEASE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    stream: _capture_pb2.CaptureStreamRef
    lease: StreamLeaseRef
    status: StreamStatus
    def __init__(self, stream: _Optional[_Union[_capture_pb2.CaptureStreamRef, _Mapping]] = ..., lease: _Optional[_Union[StreamLeaseRef, _Mapping]] = ..., status: _Optional[_Union[StreamStatus, _Mapping]] = ...) -> None: ...

class CloseCaptureStreamRequest(_message.Message):
    __slots__ = ("lease",)
    LEASE_FIELD_NUMBER: _ClassVar[int]
    lease: StreamLeaseRef
    def __init__(self, lease: _Optional[_Union[StreamLeaseRef, _Mapping]] = ...) -> None: ...

class CloseCaptureStreamResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SubscribeFramesRequest(_message.Message):
    __slots__ = ("stream", "profile", "max_send_fps", "include_capture_ref")
    STREAM_FIELD_NUMBER: _ClassVar[int]
    PROFILE_FIELD_NUMBER: _ClassVar[int]
    MAX_SEND_FPS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_CAPTURE_REF_FIELD_NUMBER: _ClassVar[int]
    stream: StreamSelector
    profile: StreamProfile
    max_send_fps: int
    include_capture_ref: bool
    def __init__(self, stream: _Optional[_Union[StreamSelector, _Mapping]] = ..., profile: _Optional[_Union[StreamProfile, _Mapping]] = ..., max_send_fps: _Optional[int] = ..., include_capture_ref: bool = ...) -> None: ...

class SubscribeFramesResponse(_message.Message):
    __slots__ = ("frame", "status")
    FRAME_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    frame: StreamFrame
    status: StreamStatus
    def __init__(self, frame: _Optional[_Union[StreamFrame, _Mapping]] = ..., status: _Optional[_Union[StreamStatus, _Mapping]] = ...) -> None: ...

class StreamFrame(_message.Message):
    __slots__ = ("stream", "time", "pixel_size", "capture", "skipped_since_last", "sent_time_ns")
    STREAM_FIELD_NUMBER: _ClassVar[int]
    TIME_FIELD_NUMBER: _ClassVar[int]
    PIXEL_SIZE_FIELD_NUMBER: _ClassVar[int]
    CAPTURE_FIELD_NUMBER: _ClassVar[int]
    SKIPPED_SINCE_LAST_FIELD_NUMBER: _ClassVar[int]
    SENT_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    stream: _capture_pb2.CaptureStreamRef
    time: _capture_pb2.FrameTime
    pixel_size: _image_pb2.PixelSize
    capture: _capture_pb2.CapturedFrame
    skipped_since_last: int
    sent_time_ns: int
    def __init__(self, stream: _Optional[_Union[_capture_pb2.CaptureStreamRef, _Mapping]] = ..., time: _Optional[_Union[_capture_pb2.FrameTime, _Mapping]] = ..., pixel_size: _Optional[_Union[_image_pb2.PixelSize, _Mapping]] = ..., capture: _Optional[_Union[_capture_pb2.CapturedFrame, _Mapping]] = ..., skipped_since_last: _Optional[int] = ..., sent_time_ns: _Optional[int] = ...) -> None: ...

class VideoProfile(_message.Message):
    __slots__ = ("codec", "max_size", "target_bitrate_kbps", "keyframe_interval")
    CODEC_FIELD_NUMBER: _ClassVar[int]
    MAX_SIZE_FIELD_NUMBER: _ClassVar[int]
    TARGET_BITRATE_KBPS_FIELD_NUMBER: _ClassVar[int]
    KEYFRAME_INTERVAL_FIELD_NUMBER: _ClassVar[int]
    codec: VideoCodec
    max_size: _image_pb2.PixelSize
    target_bitrate_kbps: int
    keyframe_interval: _duration_pb2.Duration
    def __init__(self, codec: _Optional[_Union[VideoCodec, str]] = ..., max_size: _Optional[_Union[_image_pb2.PixelSize, _Mapping]] = ..., target_bitrate_kbps: _Optional[int] = ..., keyframe_interval: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class SubscribeVideoRequest(_message.Message):
    __slots__ = ("stream", "profile", "video")
    STREAM_FIELD_NUMBER: _ClassVar[int]
    PROFILE_FIELD_NUMBER: _ClassVar[int]
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    stream: StreamSelector
    profile: StreamProfile
    video: VideoProfile
    def __init__(self, stream: _Optional[_Union[StreamSelector, _Mapping]] = ..., profile: _Optional[_Union[StreamProfile, _Mapping]] = ..., video: _Optional[_Union[VideoProfile, _Mapping]] = ...) -> None: ...

class SubscribeVideoResponse(_message.Message):
    __slots__ = ("status", "config", "chunk", "gap")
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CONFIG_FIELD_NUMBER: _ClassVar[int]
    CHUNK_FIELD_NUMBER: _ClassVar[int]
    GAP_FIELD_NUMBER: _ClassVar[int]
    status: StreamStatus
    config: VideoConfig
    chunk: VideoChunk
    gap: VideoGap
    def __init__(self, status: _Optional[_Union[StreamStatus, _Mapping]] = ..., config: _Optional[_Union[VideoConfig, _Mapping]] = ..., chunk: _Optional[_Union[VideoChunk, _Mapping]] = ..., gap: _Optional[_Union[VideoGap, _Mapping]] = ...) -> None: ...

class VideoConfig(_message.Message):
    __slots__ = ("codec", "codec_string", "coded_width", "coded_height", "encoder", "hardware", "target_bitrate_kbps", "clock", "encoder_fallback_reason")
    CODEC_FIELD_NUMBER: _ClassVar[int]
    CODEC_STRING_FIELD_NUMBER: _ClassVar[int]
    CODED_WIDTH_FIELD_NUMBER: _ClassVar[int]
    CODED_HEIGHT_FIELD_NUMBER: _ClassVar[int]
    ENCODER_FIELD_NUMBER: _ClassVar[int]
    HARDWARE_FIELD_NUMBER: _ClassVar[int]
    TARGET_BITRATE_KBPS_FIELD_NUMBER: _ClassVar[int]
    CLOCK_FIELD_NUMBER: _ClassVar[int]
    ENCODER_FALLBACK_REASON_FIELD_NUMBER: _ClassVar[int]
    codec: VideoCodec
    codec_string: str
    coded_width: int
    coded_height: int
    encoder: str
    hardware: bool
    target_bitrate_kbps: int
    clock: ClockAnchor
    encoder_fallback_reason: str
    def __init__(self, codec: _Optional[_Union[VideoCodec, str]] = ..., codec_string: _Optional[str] = ..., coded_width: _Optional[int] = ..., coded_height: _Optional[int] = ..., encoder: _Optional[str] = ..., hardware: bool = ..., target_bitrate_kbps: _Optional[int] = ..., clock: _Optional[_Union[ClockAnchor, _Mapping]] = ..., encoder_fallback_reason: _Optional[str] = ...) -> None: ...

class ClockAnchor(_message.Message):
    __slots__ = ("host_monotonic_ns", "unix_time_ns")
    HOST_MONOTONIC_NS_FIELD_NUMBER: _ClassVar[int]
    UNIX_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    host_monotonic_ns: int
    unix_time_ns: int
    def __init__(self, host_monotonic_ns: _Optional[int] = ..., unix_time_ns: _Optional[int] = ...) -> None: ...

class VideoChunk(_message.Message):
    __slots__ = ("key", "timestamp_us", "data", "time", "encoded_time_ns", "sent_time_ns")
    KEY_FIELD_NUMBER: _ClassVar[int]
    TIMESTAMP_US_FIELD_NUMBER: _ClassVar[int]
    DATA_FIELD_NUMBER: _ClassVar[int]
    TIME_FIELD_NUMBER: _ClassVar[int]
    ENCODED_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    SENT_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    key: bool
    timestamp_us: int
    data: bytes
    time: _capture_pb2.FrameTime
    encoded_time_ns: int
    sent_time_ns: int
    def __init__(self, key: bool = ..., timestamp_us: _Optional[int] = ..., data: _Optional[bytes] = ..., time: _Optional[_Union[_capture_pb2.FrameTime, _Mapping]] = ..., encoded_time_ns: _Optional[int] = ..., sent_time_ns: _Optional[int] = ...) -> None: ...

class VideoGap(_message.Message):
    __slots__ = ("dropped_chunks", "cause", "detail")
    DROPPED_CHUNKS_FIELD_NUMBER: _ClassVar[int]
    CAUSE_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    dropped_chunks: int
    cause: VideoGapCause
    detail: str
    def __init__(self, dropped_chunks: _Optional[int] = ..., cause: _Optional[_Union[VideoGapCause, str]] = ..., detail: _Optional[str] = ...) -> None: ...

class StartStreamRecordingRequest(_message.Message):
    __slots__ = ("stream", "profile", "video", "segment_duration", "idle_timeout")
    STREAM_FIELD_NUMBER: _ClassVar[int]
    PROFILE_FIELD_NUMBER: _ClassVar[int]
    VIDEO_FIELD_NUMBER: _ClassVar[int]
    SEGMENT_DURATION_FIELD_NUMBER: _ClassVar[int]
    IDLE_TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    stream: StreamSelector
    profile: StreamProfile
    video: VideoProfile
    segment_duration: _duration_pb2.Duration
    idle_timeout: _duration_pb2.Duration
    def __init__(self, stream: _Optional[_Union[StreamSelector, _Mapping]] = ..., profile: _Optional[_Union[StreamProfile, _Mapping]] = ..., video: _Optional[_Union[VideoProfile, _Mapping]] = ..., segment_duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., idle_timeout: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...

class StreamRecordingRef(_message.Message):
    __slots__ = ("stream_recording_id",)
    STREAM_RECORDING_ID_FIELD_NUMBER: _ClassVar[int]
    stream_recording_id: str
    def __init__(self, stream_recording_id: _Optional[str] = ...) -> None: ...

class StartStreamRecordingResponse(_message.Message):
    __slots__ = ("recording", "stream")
    RECORDING_FIELD_NUMBER: _ClassVar[int]
    STREAM_FIELD_NUMBER: _ClassVar[int]
    recording: StreamRecordingRef
    stream: _capture_pb2.CaptureStreamRef
    def __init__(self, recording: _Optional[_Union[StreamRecordingRef, _Mapping]] = ..., stream: _Optional[_Union[_capture_pb2.CaptureStreamRef, _Mapping]] = ...) -> None: ...

class StopStreamRecordingRequest(_message.Message):
    __slots__ = ("recording",)
    RECORDING_FIELD_NUMBER: _ClassVar[int]
    recording: StreamRecordingRef
    def __init__(self, recording: _Optional[_Union[StreamRecordingRef, _Mapping]] = ...) -> None: ...

class StopStreamRecordingResponse(_message.Message):
    __slots__ = ("recording",)
    RECORDING_FIELD_NUMBER: _ClassVar[int]
    recording: StreamRecording
    def __init__(self, recording: _Optional[_Union[StreamRecording, _Mapping]] = ...) -> None: ...

class GetStreamRecordingRequest(_message.Message):
    __slots__ = ("recording",)
    RECORDING_FIELD_NUMBER: _ClassVar[int]
    recording: StreamRecordingRef
    def __init__(self, recording: _Optional[_Union[StreamRecordingRef, _Mapping]] = ...) -> None: ...

class GetStreamRecordingResponse(_message.Message):
    __slots__ = ("recording",)
    RECORDING_FIELD_NUMBER: _ClassVar[int]
    recording: StreamRecording
    def __init__(self, recording: _Optional[_Union[StreamRecording, _Mapping]] = ...) -> None: ...

class StreamRecording(_message.Message):
    __slots__ = ("stream_recording_id", "stream", "running", "segments", "frames", "dropped_frames", "byte_length", "duration", "error")
    STREAM_RECORDING_ID_FIELD_NUMBER: _ClassVar[int]
    STREAM_FIELD_NUMBER: _ClassVar[int]
    RUNNING_FIELD_NUMBER: _ClassVar[int]
    SEGMENTS_FIELD_NUMBER: _ClassVar[int]
    FRAMES_FIELD_NUMBER: _ClassVar[int]
    DROPPED_FRAMES_FIELD_NUMBER: _ClassVar[int]
    BYTE_LENGTH_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    ERROR_FIELD_NUMBER: _ClassVar[int]
    stream_recording_id: str
    stream: _capture_pb2.CaptureStreamRef
    running: bool
    segments: _containers.RepeatedCompositeFieldContainer[StreamRecordingSegment]
    frames: int
    dropped_frames: int
    byte_length: int
    duration: _duration_pb2.Duration
    error: str
    def __init__(self, stream_recording_id: _Optional[str] = ..., stream: _Optional[_Union[_capture_pb2.CaptureStreamRef, _Mapping]] = ..., running: bool = ..., segments: _Optional[_Iterable[_Union[StreamRecordingSegment, _Mapping]]] = ..., frames: _Optional[int] = ..., dropped_frames: _Optional[int] = ..., byte_length: _Optional[int] = ..., duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ..., error: _Optional[str] = ...) -> None: ...

class StreamRecordingSegment(_message.Message):
    __slots__ = ("index", "artifact_uri", "runner_path", "byte_length", "base_time_ns", "first_sequence", "last_sequence", "frames", "duration")
    INDEX_FIELD_NUMBER: _ClassVar[int]
    ARTIFACT_URI_FIELD_NUMBER: _ClassVar[int]
    RUNNER_PATH_FIELD_NUMBER: _ClassVar[int]
    BYTE_LENGTH_FIELD_NUMBER: _ClassVar[int]
    BASE_TIME_NS_FIELD_NUMBER: _ClassVar[int]
    FIRST_SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    LAST_SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    FRAMES_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    index: int
    artifact_uri: str
    runner_path: str
    byte_length: int
    base_time_ns: int
    first_sequence: int
    last_sequence: int
    frames: int
    duration: _duration_pb2.Duration
    def __init__(self, index: _Optional[int] = ..., artifact_uri: _Optional[str] = ..., runner_path: _Optional[str] = ..., byte_length: _Optional[int] = ..., base_time_ns: _Optional[int] = ..., first_sequence: _Optional[int] = ..., last_sequence: _Optional[int] = ..., frames: _Optional[int] = ..., duration: _Optional[_Union[datetime.timedelta, _duration_pb2.Duration, _Mapping]] = ...) -> None: ...
