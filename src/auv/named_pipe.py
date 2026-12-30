"""Native gRPC over Windows named pipes. Install auv-py[windows]."""

from __future__ import annotations

import asyncio
import base64
import re
import struct
from collections.abc import Awaitable, Callable, Iterable
from contextlib import suppress
from typing import cast
from urllib.parse import unquote

import grpc
from google.protobuf.message import Message
from grpc import aio

from .client import Client

try:
    from h2 import events
    from h2.connection import H2Connection
except ImportError as exc:
    raise ImportError("Install auv-py[windows] for Windows named-pipe support") from exc

_Encode = Callable[[Message], bytes]
_Decode = Callable[[bytes], Message]
_Metadata = Iterable[tuple[str, str]]
_PREFIX = struct.Struct(">BI")
_MAX_MESSAGE = 128 * 1024 * 1024
_STATUS = {code.value[0]: code for code in grpc.StatusCode}


async def _connect(path: str) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
    loop = asyncio.get_running_loop()
    # The Windows Proactor provides a duplex pipe transport, unlike a Unix socket.
    connect = getattr(loop, "create_pipe_connection", None)
    if connect is None:
        raise RuntimeError("Named pipes require the Windows Proactor event loop")
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    transport, _ = await connect(lambda: protocol, path)
    return reader, asyncio.StreamWriter(transport, protocol, reader, loop)


class NamedPipeClient(Client):
    """Connect to npipe://./pipe/<name> without exposing a TCP listener."""

    def _open_channel(self) -> aio.Channel:
        match = re.fullmatch(r"npipe://\./pipe/([\w.-]+)", self._target, re.ASCII)
        if not match:
            raise ValueError("Expected npipe://./pipe/<name>")
        return cast("aio.Channel", _PipeChannel(r"\\.\pipe" + "\\" + match[1]))


class _PipeChannel:
    """Adapt the three generated AUV call shapes. Each RPC owns one duplex pipe."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.calls: set[_Call] = set()
        self.closed = False

    async def close(self) -> None:
        self.closed = True
        calls = tuple(self.calls)
        for call in calls:
            call.cancel()
        await asyncio.gather(*(call.task for call in calls), return_exceptions=True)

    def stream_stream(
        self, path: str, request_serializer: _Encode, response_deserializer: _Decode, **_: object
    ) -> Callable[..., _Call]:
        def start(
            request: Message | None = None,
            *,
            metadata: _Metadata = (),
            timeout: float | None = None,
            wait_for_ready: bool = False,
        ) -> _Call:
            if self.closed:
                raise RuntimeError("Named pipe channel is closed")
            call = _Call(
                self, path, request_serializer, response_deserializer, request, metadata, timeout
            )
            self.calls.add(call)
            call.task.add_done_callback(lambda _: self.calls.discard(call))
            return call

        return start

    unary_stream = stream_stream

    def unary_unary(
        self, path: str, request_serializer: _Encode, response_deserializer: _Decode, **_: object
    ) -> Callable[..., Awaitable[Message]]:
        start = self.stream_stream(path, request_serializer, response_deserializer)

        async def invoke(
            request: Message,
            *,
            metadata: _Metadata = (),
            timeout: float | None = None,  # noqa: ASYNC109 - generated gRPC signature
            wait_for_ready: bool = False,
        ) -> Message:
            call = start(request, metadata=metadata, timeout=timeout)
            try:
                response = await anext(call, None)
                if response is None or await anext(call, None) is not None:
                    raise ValueError("Expected exactly one unary response")
                return response
            finally:
                call.cancel()
                await asyncio.gather(call.task, return_exceptions=True)

        return invoke


def _check_status(headers: dict[bytes, bytes]) -> None:
    if headers.get(b":status") != b"200" or b"grpc-status" not in headers:
        raise aio.AioRpcError(grpc.StatusCode.UNKNOWN, details="Missing gRPC status")
    status = _STATUS.get(int(headers[b"grpc-status"]), grpc.StatusCode.UNKNOWN)
    if status == grpc.StatusCode.OK:
        return
    trailers = aio.Metadata()
    for key, value in headers.items():
        if key.endswith(b"-bin"):
            trailers.add(key.decode("ascii"), base64.b64decode(value + b"==="))
    raise aio.AioRpcError(
        status, trailing_metadata=trailers, details=unquote(headers.get(b"grpc-message", b""))
    )


class _Call:
    def __init__(
        self,
        channel: _PipeChannel,
        path: str,
        encode: _Encode,
        decode: _Decode,
        request: Message | None,
        metadata: _Metadata,
        timeout: float | None,
    ) -> None:
        self.encode = encode
        self.decode = decode
        self.h2 = H2Connection()
        self.writer: asyncio.StreamWriter | None = None
        self.ready = asyncio.Event()
        self.window = asyncio.Event()
        self.half_closed = False
        self.finished = False
        self.error: BaseException | None = None
        self.buffer = bytearray()
        # Replenish the peer's HTTP/2 window only when a consumer reads the data.
        # This bounds queued payloads even when capture streams run faster than inference.
        self.data: asyncio.Queue[events.DataReceived | None] = asyncio.Queue()
        headers = [
            (":method", "POST"),
            (":scheme", "http"),
            (":authority", "localhost"),
            (":path", path),
            ("content-type", "application/grpc"),
            ("te", "trailers"),
            *metadata,
        ]
        self.task = asyncio.create_task(self._run(channel.path, headers, request, timeout))

    async def _flush(self) -> None:
        assert self.writer is not None
        self.writer.write(self.h2.data_to_send())
        await self.writer.drain()

    async def _run(
        self,
        pipe: str,
        headers: list[tuple[str, str]],
        request: Message | None,
        time_limit: float | None,
    ) -> None:
        sender = None
        try:
            async with asyncio.timeout(time_limit):
                reader, self.writer = await _connect(pipe)
                self.h2.initiate_connection()
                self.h2.send_headers(1, headers)
                await self._flush()
                self.ready.set()
                if request is not None:
                    # Read WINDOW_UPDATE concurrently for requests larger than 64 KiB.
                    sender = asyncio.create_task(self._send(request, end=True))
                    sender.add_done_callback(self._sent)
                response: dict[bytes, bytes] = {}
                while chunk := await reader.read(65536):
                    for event in self.h2.receive_data(chunk):
                        if isinstance(event, (events.ResponseReceived, events.TrailersReceived)):
                            response.update(event.headers)
                        elif isinstance(event, events.DataReceived):
                            if event.flow_controlled_length:
                                self.data.put_nowait(event)
                        elif isinstance(
                            event, (events.WindowUpdated, events.RemoteSettingsChanged)
                        ):
                            self.window.set()
                        elif isinstance(event, events.StreamEnded):
                            _check_status(response)
                            return
                        elif isinstance(event, (events.StreamReset, events.ConnectionTerminated)):
                            raise aio.AioRpcError(grpc.StatusCode.UNAVAILABLE, details=str(event))
                    await self._flush()
                raise ConnectionError("Named pipe closed before gRPC status")
        except TimeoutError:
            self.error = aio.AioRpcError(
                grpc.StatusCode.DEADLINE_EXCEEDED, details="Deadline exceeded"
            )
        except (Exception, asyncio.CancelledError) as exc:
            if self.error is None:
                self.error = exc
        finally:
            self.finished = True
            self.window.set()
            self.ready.set()
            self.data.put_nowait(None)
            if sender is not None:
                sender.cancel()
                await asyncio.gather(sender, return_exceptions=True)
            if self.writer is not None:
                if self.error is None:
                    self.writer.close()
                else:
                    self.writer.transport.abort()
                with suppress(OSError):
                    await self.writer.wait_closed()

    def _sent(self, sender: asyncio.Task[None]) -> None:
        if not sender.cancelled() and sender.exception() is not None and not self.finished:
            self.error = sender.exception()
            self.task.cancel()

    def _writable(self) -> None:
        if self.error is not None:
            raise self.error
        if self.finished or self.half_closed:
            raise RuntimeError("Named pipe input is closed")

    async def _send(self, request: Message, *, end: bool) -> None:
        await self.ready.wait()
        self._writable()
        payload = self.encode(request)
        frame = _PREFIX.pack(0, len(payload)) + payload
        offset = 0
        while offset < len(frame):
            self._writable()
            size = min(self.h2.local_flow_control_window(1), self.h2.max_outbound_frame_size)
            if size <= 0:
                self.window.clear()
                await self.window.wait()
                continue
            self.half_closed = end and offset + size >= len(frame)
            self.h2.send_data(1, frame[offset : offset + size], end_stream=self.half_closed)
            offset += size
            await self._flush()

    async def write(self, request: Message) -> None:
        await self._send(request, end=False)

    async def done_writing(self) -> None:
        await self.ready.wait()
        if not self.half_closed and not self.finished:
            self.half_closed = True
            self.h2.end_stream(1)
            await self._flush()

    def cancel(self) -> bool:
        if self.finished:
            return False
        self.finished = True
        self.error = asyncio.CancelledError()
        self.ready.set()
        self.window.set()
        self.data.put_nowait(None)
        return self.task.cancel()

    def __aiter__(self) -> _Call:
        return self

    async def __anext__(self) -> Message:
        try:
            while True:
                if len(self.buffer) >= _PREFIX.size:
                    compressed, size = _PREFIX.unpack_from(self.buffer)
                    if compressed or size > _MAX_MESSAGE:
                        raise ValueError("Compressed or oversized gRPC response")
                    end = _PREFIX.size + size
                    if len(self.buffer) >= end:
                        payload = bytes(self.buffer[_PREFIX.size : end])
                        del self.buffer[:end]
                        return self.decode(payload)
                if self.finished and self.data.empty():
                    raise StopAsyncIteration
                event = await self.data.get()
                if event is None:
                    if self.error is not None:
                        raise self.error
                    if self.buffer:
                        raise ValueError("Truncated gRPC response")
                    raise StopAsyncIteration
                self.buffer.extend(event.data)
                if not self.finished:
                    self.h2.acknowledge_received_data(event.flow_controlled_length, 1)
                    await self._flush()
        except BaseException:
            self.cancel()
            raise

    async def read(self) -> Message | object:
        return await anext(self, aio.EOF)
