"""Latest-value reader for a local Runner's SubscribeFrames RPC."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterable, AsyncIterator
from typing import TYPE_CHECKING

from .api.driver.v1 import capture_stream_pb2 as streams
from .captures import Frame

if TYPE_CHECKING:
    from .driver import Driver


class _EndOfFrames(ConnectionError):
    """The server ended a subscription without reporting a failure."""


class WindowFrames:
    """A subscription holds its own lease. Read from the owning event loop."""

    def __init__(self, window_id: str, timeout: float) -> None:
        self.window_id = window_id
        self.status: streams.StreamStatus | None = None
        self._timeout = timeout
        self._changed = asyncio.Event()
        self._latest: streams.StreamFrame | None = None
        self._failure: Exception | None = None
        self._ended = False

    async def _receive(self, events: AsyncIterable[streams.SubscribeFramesResponse]) -> None:
        try:
            async for event in events:
                if event.HasField("status"):
                    self.status = event.status
                    if self.status.state == streams.STREAM_STATE_LOST:
                        raise ConnectionError(self.status.reason or "Capture stream lost")
                    if self.status.state in (
                        streams.STREAM_STATE_OPENING,
                        streams.STREAM_STATE_SUSPENDED,
                    ):
                        self._latest = None
                elif event.HasField("frame"):
                    self._latest = event.frame
                self._changed.set()
        except Exception as exc:
            self._failure = exc
        finally:
            # A finite stream can close before the consumer sees its final frame.
            self._ended = True
            self._changed.set()

    def _finish(self) -> None:
        self._latest = None
        if self._failure is None:
            self._failure = ConnectionError("Capture stream closed")
        self._changed.set()

    async def latest(
        self, *, after_sequence: int = 0, after_ns: int | None = None
    ) -> streams.StreamFrame:
        """Return the newest matching frame. Time is in the Runner's monotonic domain.

        A repeated read can return the same frame. Pass its sequence to wait for a
        newer one. The deadline bounds this read only, leaving the subscription live.
        """
        async with asyncio.timeout(self._timeout):
            while True:
                if self._failure is not None:
                    raise self._failure
                frame = self._latest
                if frame is not None and frame.time.source_sequence > after_sequence:
                    stamp = frame.time
                    if after_ns is None or (
                        stamp.arrival_time_ns > after_ns
                        and (
                            not stamp.HasField("source_time_ns") or stamp.source_time_ns > after_ns
                        )
                    ):
                        return frame
                if self._ended:
                    raise _EndOfFrames("Capture stream ended")
                self._changed.clear()
                await self._changed.wait()


class Frames(AsyncIterator[Frame]):
    """A single latest-frame cursor. Slow consumers skip intermediate frames."""

    def __init__(self, driver: Driver, reader: WindowFrames) -> None:
        self._driver = driver
        self._reader = reader
        self._sequence = 0

    @property
    def window_id(self) -> str:
        return self._reader.window_id

    @property
    def status(self) -> streams.StreamStatus | None:
        return self._reader.status

    async def latest(self, *, after_sequence: int = 0, after_ns: int | None = None) -> Frame:
        """Read the newest frame, optionally requiring a newer sequence or host time."""
        raw = await self._reader.latest(after_sequence=after_sequence, after_ns=after_ns)
        frame = Frame(self._driver, raw)
        self._sequence = frame.sequence
        return frame

    async def next(self) -> Frame:
        """Wait for a newer frame than the last read. A timeout leaves the stream open."""
        return await self.latest(after_sequence=self._sequence)

    async def __anext__(self) -> Frame:
        try:
            return await self.next()
        except _EndOfFrames:
            raise StopAsyncIteration from None
