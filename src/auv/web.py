"""Optional AUV daemon HTTP and routed Runner WebSocket transport."""

from __future__ import annotations

import asyncio
import re
from collections.abc import Awaitable, Callable, Iterable
from contextlib import suppress
from typing import TYPE_CHECKING, cast

from google.api import annotations_pb2
from google.protobuf import descriptor_pool, json_format
from google.protobuf.message import Message
from grpc import aio

from .api.transport.websocket.v1 import websocket_pb2 as ws
from .client import Client

if TYPE_CHECKING:
    import aiohttp

_INVOKE = "/apis/auv/runtime/v1/invoke"
_Metadata = Iterable[tuple[str, str]]
_Encode = Callable[[Message], bytes]
_Decode = Callable[[bytes], Message]


class HttpError(RuntimeError):
    """Non-successful HTTP response, retaining the problem document when available."""

    def __init__(self, status: int, body: object) -> None:
        self.status = status
        self.body = body
        super().__init__(f"AUV HTTP request failed ({status})")


class WebSocketError(RuntimeError):
    """Terminal nonzero status returned by the routed operation."""

    def __init__(self, grpc_status: int, message: str) -> None:
        self.grpc_status = grpc_status
        super().__init__(message)


class WebClient(Client):
    """Use an HTTP(S) daemon origin. Install auv-py[web] to open this client."""

    def __init__(
        self,
        socket: str = "http://127.0.0.1:9847",
        *,
        local: bool = False,
        runner_class: str = "auv.core.local",
        device_id: str | None = None,
        run_id: str | None = None,
        credential: str | None = None,
        timeout: float = 10,
    ) -> None:
        if not socket.startswith(("http://", "https://")):
            raise ValueError("Expected an HTTP(S) origin")
        super().__init__(
            socket,
            local=local,
            runner_class=runner_class,
            device_id=device_id,
            run_id=run_id,
            credential=credential,
            timeout=timeout,
        )
        self._origin = socket.rstrip("/")

    def _open_channel(self) -> aio.Channel:
        try:
            import aiohttp
        except ImportError as exc:
            raise ImportError("Install auv-py[web] for HTTP and WebSocket support") from exc

        # Only the generated stubs' unary, server-stream and duplex calls are adapted.
        # The Open frame can carry a credential, so keep the handshake on this origin.
        async def reject_redirect(*_: object) -> None:
            raise ConnectionError("Unexpected redirect during WebSocket handshake")

        trace = aiohttp.TraceConfig()
        trace.on_request_redirect.append(reject_redirect)
        session = aiohttp.ClientSession(
            trace_configs=[trace],
            base_url=self._origin,
            timeout=aiohttp.ClientTimeout(total=self.timeout),
        )
        return cast("aio.Channel", _WebChannel(session))


def _route(path: str) -> tuple[str, str]:
    if not re.fullmatch(r"/[a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)*/[a-zA-Z_]\w*", path, re.ASCII):
        raise ValueError("Expected /package.Service/Method")
    service, method = path[1:].split("/")
    return service, method


class _WebChannel:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session = session
        self.calls: set[_WebCall] = set()

    async def close(self) -> None:
        try:
            await asyncio.gather(*(call.close() for call in tuple(self.calls)))
        finally:
            await self.session.close()

    def unary_unary(
        self, path: str, request_serializer: _Encode, response_deserializer: _Decode, **_: object
    ) -> Callable[..., Awaitable[Message]]:
        service, method = _route(path)

        async def invoke(
            request: Message,
            *,
            metadata: _Metadata = (),
            timeout: float | None = None,  # noqa: ASYNC109 - generated gRPC signature
            wait_for_ready: bool = False,
        ) -> Message:
            headers = dict(metadata)
            routed = "auv-runner-class" in headers
            if routed:
                verb, url = "POST", f"{_INVOKE}{path}"
                headers["content-type"] = "application/protobuf"
                body = request_serializer(request)
            else:
                # Reuse google.api.http annotations for daemon REST bindings.
                rpc = descriptor_pool.Default().FindMethodByName(f"{service}.{method}")
                options = rpc.GetOptions()
                # The Google HTTP extension lacks a typed MethodOptions handle.
                rule = options.Extensions[annotations_pb2.http]  # ty: ignore[invalid-argument-type]
                if not (rule.get or rule.post):
                    raise ValueError(f"{path} has no HTTP binding")
                verb, url = ("GET", rule.get) if rule.get else ("POST", rule.post)
                body = None
                if verb == "POST":
                    headers["content-type"] = "application/json"
                    body = json_format.MessageToJson(request).encode()
            async with (
                asyncio.timeout(timeout),
                self.session.request(
                    verb, url, headers=headers, data=body, allow_redirects=False
                ) as response,
            ):
                if not 200 <= response.status < 300:
                    error = (
                        await response.json()
                        if response.content_type == "application/problem+json"
                        else await response.text(errors="replace")
                    )
                    raise HttpError(response.status, error)
                if routed:
                    return response_deserializer(await response.read())
                return json_format.Parse(await response.text(), response_deserializer(b""))

        return invoke

    def stream_stream(
        self, path: str, request_serializer: _Encode, response_deserializer: _Decode, **_: object
    ) -> Callable[..., _WebCall]:
        service, method = _route(path)

        def start(
            *,
            metadata: _Metadata = (),
            request: Message | None = None,
            timeout: float | None = None,
        ) -> _WebCall:
            route = dict(metadata)
            if not route.get("auv-runner-class"):
                raise ValueError("WebSocket invoke requires auv-runner-class")
            opening = ws.Open(
                service=service,
                method=method,
                runner_class=route["auv-runner-class"],
                device_id=route.get("auv-device-id"),
                run_id=route.get("auv-run-id"),
                credential=route.get("authorization", "").removeprefix("Bearer "),
            )
            call = _WebCall(
                self, opening, request_serializer, response_deserializer, request, timeout
            )
            self.calls.add(call)
            return call

        return start

    def unary_stream(
        self, path: str, request_serializer: _Encode, response_deserializer: _Decode, **_: object
    ) -> Callable[..., _WebCall]:
        start = self.stream_stream(path, request_serializer, response_deserializer)

        def subscribe(
            request: Message, *, metadata: _Metadata = (), timeout: float | None = None
        ) -> _WebCall:
            return start(metadata=metadata, request=request, timeout=timeout)

        return subscribe


class _WebCall:
    """Read on demand so high-rate captures cannot accumulate in an SDK queue."""

    def __init__(
        self,
        channel: _WebChannel,
        opening: ws.Open,
        encode: _Encode,
        decode: _Decode,
        request: Message | None,
        timeout: float | None,
    ) -> None:
        self.deadline = None if timeout is None else asyncio.get_running_loop().time() + timeout
        self.channel = channel
        self.encode = encode
        self.decode = decode
        self.socket: aiohttp.ClientWebSocketResponse | None = None
        self.closed = False
        self.half_closed = request is not None
        self.closing: asyncio.Task[None] | None = None
        self.ready = asyncio.create_task(self._open(opening, request))

    async def _receive(self) -> ws.ServerMessage:
        assert self.socket is not None
        if self.socket.closed:
            raise ConnectionError("WebSocket closed before End")
        async with asyncio.timeout_at(self.deadline):
            packet = await self.socket.receive()
        if self.closing is not None:
            raise asyncio.CancelledError
        if not isinstance(packet.data, bytes):
            raise ConnectionError("Expected a binary ServerMessage before WebSocket close")
        event = ws.ServerMessage.FromString(packet.data)
        if event.HasField("end") and event.end.grpc_status:
            raise WebSocketError(event.end.grpc_status, event.end.message)
        return event

    async def _send(self, message: ws.ClientMessage) -> None:
        assert self.socket is not None
        async with asyncio.timeout_at(self.deadline):
            await self.socket.send_bytes(message.SerializeToString())

    async def _open(self, opening: ws.Open, request: Message | None) -> None:
        async with asyncio.timeout_at(self.deadline):
            self.socket = await self.channel.session.ws_connect(
                _INVOKE, max_msg_size=128 * 1024 * 1024
            )
        try:
            await self._send(ws.ClientMessage(open=opening))
            if not (await self._receive()).HasField("ready"):
                raise ValueError("Expected WebSocket Ready before output or End")
            if request is not None:
                await self._send(ws.ClientMessage(input=ws.Input(payload=self.encode(request))))
                await self._send(ws.ClientMessage(half_close=ws.HalfClose()))
        except BaseException:
            await self.socket.close()
            raise

    async def write(self, request: Message) -> None:
        await self.ready
        if self.half_closed or self.closed:
            raise RuntimeError("WebSocket input is closed")
        await self._send(ws.ClientMessage(input=ws.Input(payload=self.encode(request))))

    async def done_writing(self) -> None:
        await self.ready
        if not self.half_closed and not self.closed:
            self.half_closed = True
            await self._send(ws.ClientMessage(half_close=ws.HalfClose()))

    def __aiter__(self) -> _WebCall:
        return self

    async def __anext__(self) -> Message:
        if self.closing is not None:
            raise asyncio.CancelledError
        if self.closed:
            raise StopAsyncIteration
        try:
            await self.ready
            event = await self._receive()
            if event.HasField("output"):
                return self.decode(event.output.payload)
            if not event.HasField("end"):
                raise ValueError("Expected WebSocket Output or End after Ready")
        except WebSocketError:
            await self.close(cancel=False)
            raise
        except BaseException:
            await self.close()
            raise
        await self.close(cancel=False)
        raise StopAsyncIteration

    async def read(self) -> Message | object:
        return await anext(self, aio.EOF)

    def cancel(self) -> bool:
        if self.closed or self.closing is not None:
            return False
        self.closing = asyncio.create_task(self.close())
        return True

    async def close(self, *, cancel: bool = True) -> None:
        if self.closing is not None and self.closing is not asyncio.current_task():
            await self.closing
            return
        if self.closed:
            return
        self.closed = True
        try:
            self.ready.cancel()
            await asyncio.gather(self.ready, return_exceptions=True)
            if self.socket is not None and not self.socket.closed:
                if cancel:
                    with suppress(ConnectionError, TimeoutError):
                        await self._send(
                            ws.ClientMessage(cancel=ws.Cancel(reason="closed by caller"))
                        )
                await self.socket.close()
        finally:
            self.channel.calls.discard(self)
