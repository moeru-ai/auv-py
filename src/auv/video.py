"""Window-scoped H.264 subscriptions with a lease bounded by the async context."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta
from typing import TYPE_CHECKING, Literal

from .api.driver.v1 import capture_stream_pb2 as streams

if TYPE_CHECKING:
    from .windows import WindowClient


class VideoStream(AsyncIterator[streams.VideoChunk]):
    """Iterate Annex B access units with their key-frame flag and timestamp_us.

    The latest reported status, active config and gap counters are updated as
    you read. The Runner can send a new config whenever the coded format changes.
    """

    def __init__(
        self, events: AsyncIterator[streams.SubscribeVideoResponse], status: streams.StreamStatus
    ) -> None:
        self._events = events
        self.status = status
        self.config: streams.VideoConfig | None = None
        self.last_gap: streams.VideoGap | None = None
        self.dropped_chunks = 0
        self._closed = False

    async def __anext__(self) -> streams.VideoChunk:
        if self._closed:
            raise StopAsyncIteration
        async for event in self._events:
            if event.HasField("status"):
                self.status = event.status
                if self.status.state == streams.STREAM_STATE_LOST:
                    raise ConnectionError(self.status.reason or "Video stream lost")
            elif event.HasField("config"):
                self.config = event.config
            elif event.HasField("gap"):
                self.last_gap = event.gap
                self.dropped_chunks += event.gap.dropped_chunks
            elif event.HasField("chunk"):
                if self.config is None:
                    raise ValueError("Video chunk received before encoder configuration")
                return event.chunk
        raise StopAsyncIteration


@asynccontextmanager
async def stream_video(
    window: WindowClient,
    *,
    codec: Literal["h264"] = "h264",
    max_size: tuple[int, int] | None = None,
    bitrate: int | None = None,
    fps: int | None = None,
    keyframe_interval: float | None = None,
) -> AsyncGenerator[VideoStream]:
    """Subscribe to an encoded window stream, releasing the lease on context exit.

    Size is a (width, height) bound in pixels. Bitrate is in kbps and the
    keyframe interval is in seconds. The fps cap applies when opening a new
    stream. An existing stream keeps its capture profile.
    """
    if codec != "h264":
        raise ValueError("Only h264 is supported")
    request = streams.SubscribeVideoRequest()
    request.stream.target.window.window_id = window.id
    request.video.codec = streams.VIDEO_CODEC_H264
    if max_size is not None:
        width, height = max_size
        if not (16 <= width <= 4096 and 16 <= height <= 4096):
            raise ValueError("max_size must be 16..4096 pixels per side")
        request.video.max_size.width = width
        request.video.max_size.height = height
    if bitrate is not None:
        if not 100 <= bitrate <= 100_000:
            raise ValueError("bitrate must be 100..100000 kbps")
        request.video.target_bitrate_kbps = bitrate
    if fps is not None:
        if not 1 <= fps <= 120:
            raise ValueError("fps must be 1..120")
        request.profile.max_fps = fps
    if keyframe_interval is not None:
        if not 0.1 <= keyframe_interval <= 60:
            raise ValueError("keyframe_interval must be 0.1..60 seconds")
        request.video.keyframe_interval.FromTimedelta(timedelta(seconds=keyframe_interval))

    call = window._driver.capture_streams.subscribe_video(request)
    try:
        events = aiter(call)
        # Bound the initial handshake only. A suspended window can be idle indefinitely.
        async with asyncio.timeout(window._client.timeout):
            first = await anext(events, None)
        if first is None or not first.HasField("status"):
            raise ValueError("Expected an initial video stream status")
        if first.status.state == streams.STREAM_STATE_LOST:
            raise ConnectionError(first.status.reason or "Video stream lost")
        stream = VideoStream(events, first.status)
        try:
            yield stream
        finally:
            stream._closed = True
    finally:
        call.cancel()
