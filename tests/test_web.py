import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from auv.api.driver.v1.geometry_pb2 import ScreenPoint
from auv.api.transport.websocket.v1 import websocket_pb2 as ws
from auv.web import HttpError, WebClient, WebSocketError


async def health(request: web.Request) -> web.Response:
    assert request.headers["authorization"] == "Bearer fixture"
    assert "auv-runner-class" not in request.headers
    return web.json_response({"id": "daemon", "status": "HEALTH_STATUS_SERVING"})


@asynccontextmanager
async def connect(app: web.Application) -> AsyncGenerator[WebClient]:
    app.router.add_get("/health", health)
    async with (
        TestServer(app) as server,
        WebClient(
            str(server.make_url("/")), credential="fixture", device_id="dev", run_id="run"
        ) as client,
    ):
        yield client


async def test_rest_and_routed_http() -> None:
    async def routed(request: web.Request) -> web.Response:
        assert request.content_type == "application/protobuf"
        assert request.headers["auv-device-id"] == "dev"
        assert request.headers["auv-run-id"] == "run"
        assert request.headers["auv-runner-class"] == "auv.core.local"
        return web.Response(body=await request.read())

    async def classes(request: web.Request) -> web.Response:
        assert "auv-run-id" not in request.headers
        assert request.content_type == "application/json"
        assert await request.json() == {"device": {"deviceId": "dev"}}
        return web.json_response({})

    async def denied(request: web.Request) -> web.Response:
        assert "auv-run-id" not in request.headers
        return web.json_response(
            {"detail": "denied"}, status=403, content_type="application/problem+json"
        )

    app = web.Application()
    app.router.add_post("/apis/auv/runtime/v1/runnerclasses:list", classes)
    app.router.add_get("/apis/auv/daemon/v1/devices", denied)
    app.router.add_post("/apis/auv/runtime/v1/invoke/test.Service/Echo", routed)
    async with connect(app) as client:
        assert await client.control.list_runner_classes(device_id="dev") == ()
        point = ScreenPoint(x=4, y=5)
        assert await client.driver.invoke.unary("/test.Service/Echo", point, ScreenPoint) == point
        with pytest.raises(HttpError) as error:
            await client.devices()
        assert error.value.status == 403
        assert error.value.body == {"detail": "denied"}


async def test_server_stream_and_duplex() -> None:
    canceled = asyncio.Event()

    async def socket(request: web.Request) -> web.WebSocketResponse:
        conn = web.WebSocketResponse()
        await conn.prepare(request)
        opening = ws.ClientMessage.FromString(await conn.receive_bytes()).open
        assert (opening.service, opening.device_id, opening.run_id) == (
            "test.Service",
            "dev",
            "run",
        )
        assert opening.credential == "fixture"
        await conn.send_bytes(ws.ServerMessage(ready={}).SerializeToString())
        payload = ws.ClientMessage.FromString(await conn.receive_bytes()).input.payload
        await conn.send_bytes(
            ws.ServerMessage(output=ws.Output(payload=payload)).SerializeToString()
        )
        ending = ws.ClientMessage.FromString(await conn.receive_bytes())
        if opening.method == "Duplex":
            assert ending.HasField("cancel")
            canceled.set()
        else:
            assert ending.HasField("half_close")
            await conn.send_bytes(ws.ServerMessage(end={}).SerializeToString())
        return conn

    app = web.Application()
    app.router.add_get("/apis/auv/runtime/v1/invoke", socket)
    async with connect(app) as client:
        invoke = client.driver.invoke
        point = ScreenPoint(x=3)
        call = invoke.server_stream("/test.Service/Watch", point, ScreenPoint)
        assert [value async for value in call] == [point]
        duplex = invoke.duplex("/test.Service/Duplex", ScreenPoint, ScreenPoint)
        await duplex.write(point)
        assert await duplex.read() == point
        assert duplex.cancel()
        with pytest.raises(asyncio.CancelledError):
            await duplex.read()
    assert canceled.is_set()


@pytest.mark.parametrize(
    ("packets", "reason"),
    [
        ([ws.ServerMessage(output={})], "Ready"),
        ([ws.ServerMessage(end={})], "Ready"),
        ([ws.ServerMessage(ready={}), ws.ServerMessage(ready={})], "Output or End"),
        ([ws.ServerMessage(end=ws.End(grpc_status=7, message="denied"))], "denied"),
    ],
)
async def test_invalid_websocket_order_or_rejection(
    packets: list[ws.ServerMessage], reason: str
) -> None:
    async def socket(request: web.Request) -> web.WebSocketResponse:
        conn = web.WebSocketResponse()
        await conn.prepare(request)
        await conn.receive_bytes()
        for packet in packets:
            await conn.send_bytes(packet.SerializeToString())
        async for _ in conn:
            pass
        return conn

    app = web.Application()
    app.router.add_get("/apis/auv/runtime/v1/invoke", socket)
    async with connect(app) as client:
        call = client.driver.invoke.duplex("/test.Service/Duplex", ScreenPoint, ScreenPoint)
        with pytest.raises((WebSocketError, ValueError), match=reason):
            await call.read()


async def test_response_before_error_is_delivered() -> None:
    point = ScreenPoint(y=8)

    async def socket(request: web.Request) -> web.WebSocketResponse:
        conn = web.WebSocketResponse()
        await conn.prepare(request)
        await conn.receive_bytes()
        for packet in [
            ws.ServerMessage(ready={}),
            ws.ServerMessage(output=ws.Output(payload=point.SerializeToString())),
            ws.ServerMessage(end=ws.End(grpc_status=13, message="failed")),
        ]:
            await conn.send_bytes(packet.SerializeToString())
        return conn

    app = web.Application()
    app.router.add_get("/apis/auv/runtime/v1/invoke", socket)
    async with connect(app) as client:
        call = client.driver.invoke.duplex("/test.Service/Duplex", ScreenPoint, ScreenPoint)
        assert await call.read() == point
        with pytest.raises(WebSocketError) as error:
            await call.read()
        assert error.value.grpc_status == 13
