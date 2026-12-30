"""Read mock video events over gRPC without starting a native encoder."""

import asyncio
from collections.abc import AsyncIterator

import pytest
from grpc import aio

from auv import Client, create_mock_transport
from auv.api.driver.v1 import capture_stream_pb2 as streams
from auv.api.driver.v1.capture_stream_pb2_grpc import CaptureStreamServiceServicer


class Video(CaptureStreamServiceServicer):
    def __init__(self, *events: streams.SubscribeVideoResponse) -> None:
        self.events = events
        self.released = asyncio.Event()
        self.requests: list[streams.SubscribeVideoRequest] = []

    async def SubscribeVideo(
        self, request: streams.SubscribeVideoRequest, context: aio.ServicerContext
    ) -> AsyncIterator[streams.SubscribeVideoResponse]:
        self.requests.append(request)
        try:
            for event in self.events:
                yield event
            await asyncio.Event().wait()
        finally:
            self.released.set()


async def test_video_profile_format_changes_and_early_exit() -> None:
    service = Video(
        streams.SubscribeVideoResponse(
            status=streams.StreamStatus(state=streams.STREAM_STATE_OPENING)
        ),
        streams.SubscribeVideoResponse(config=streams.VideoConfig(coded_width=640)),
        streams.SubscribeVideoResponse(chunk=streams.VideoChunk(key=True, data=b"first")),
        streams.SubscribeVideoResponse(
            status=streams.StreamStatus(state=streams.STREAM_STATE_LIVE)
        ),
        streams.SubscribeVideoResponse(gap=streams.VideoGap(dropped_chunks=3, detail="slow")),
        streams.SubscribeVideoResponse(config=streams.VideoConfig(coded_width=1280)),
        streams.SubscribeVideoResponse(
            chunk=streams.VideoChunk(key=True, data=b"second", timestamp_us=300)
        ),
    )
    async with asyncio.timeout(5), create_mock_transport(service) as path, Client(path) as client:
        window = client.driver.windows.from_target("42")
        async with window.stream_video(
            max_size=(1280, 720), bitrate=4000, fps=30, keyframe_interval=1.25
        ) as video:
            assert video.status.state == streams.STREAM_STATE_OPENING
            first = await anext(video)
            assert first.key and first.data == b"first"
            assert video.config and video.config.coded_width == 640
            assert video.last_gap is None
            async for chunk in video:
                assert chunk.key and chunk.timestamp_us == 300 and chunk.data == b"second"
                break
            assert video.status.state == streams.STREAM_STATE_LIVE
            assert video.config and video.config.coded_width == 1280
            assert video.last_gap and video.last_gap.detail == "slow"
            assert video.dropped_chunks == 3
        await service.released.wait()
        assert await anext(video, None) is None
        (request,) = service.requests
        assert request.stream.target.window.window_id == "42"
        assert request.video.codec == streams.VIDEO_CODEC_H264
        assert (request.video.max_size.width, request.video.max_size.height) == (1280, 720)
        assert request.video.target_bitrate_kbps == 4000
        assert request.profile.max_fps == 30
        assert request.video.keyframe_interval.ToMilliseconds() == 1250


async def test_video_rejects_invalid_settings_and_reports_loss() -> None:
    service = Video(
        streams.SubscribeVideoResponse(
            status=streams.StreamStatus(state=streams.STREAM_STATE_OPENING)
        ),
        streams.SubscribeVideoResponse(
            status=streams.StreamStatus(state=streams.STREAM_STATE_LOST, reason="closed")
        ),
    )
    async with asyncio.timeout(5), create_mock_transport(service) as path, Client(path) as client:
        window = client.driver.windows.from_target("42")
        with pytest.raises(ValueError, match="max_size"):
            async with window.stream_video(max_size=(1, 2)):
                pytest.fail("accepted invalid bounds")
        with pytest.raises(ConnectionError, match="closed"):
            async with window.stream_video() as video:
                await anext(video)
        await service.released.wait()
        (request,) = service.requests
        assert not request.HasField("profile")
        assert request.video == streams.VideoProfile(codec=streams.VIDEO_CODEC_H264)


async def test_missing_initial_status_releases_subscription() -> None:
    service = Video(streams.SubscribeVideoResponse(config=streams.VideoConfig(coded_width=640)))
    async with asyncio.timeout(5), create_mock_transport(service) as path, Client(path) as client:
        window = client.driver.windows.from_target("42")
        with pytest.raises(ValueError, match="initial"):
            async with window.stream_video():
                pytest.fail("accepted missing status")
        await service.released.wait()
