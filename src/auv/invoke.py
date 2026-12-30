"""Explicitly typed calls for custom Runner services."""

from __future__ import annotations

from typing import TYPE_CHECKING, TypeVar, cast

from google.protobuf.message import Message
from grpc import aio

if TYPE_CHECKING:
    from .client import RunnerConnection

_I = TypeVar("_I", bound=Message)
_O = TypeVar("_O", bound=Message)


def _path(path: str) -> str:
    parts = path.split("/")
    if len(parts) != 3 or parts[0] or not all(parts[1:]):
        raise ValueError("Expected /package.Service/Method")
    return path


class Invoke:
    """Use full gRPC paths. Cancel streams on early exit."""

    def __init__(self, client: RunnerConnection) -> None:
        self._client = client

    async def unary(self, path: str, request: Message, output: type[_O]) -> _O:
        client = self._client
        rpc = client.channel.unary_unary(
            _path(path),
            request_serializer=type(request).SerializeToString,
            response_deserializer=output.FromString,
        )
        return await rpc(request, metadata=client.metadata, timeout=client.timeout)

    def server_stream(
        self, path: str, request: Message, output: type[_O]
    ) -> aio.UnaryStreamCall[Message, _O]:
        client = self._client
        rpc = client.channel.unary_stream(
            _path(path),
            request_serializer=type(request).SerializeToString,
            response_deserializer=output.FromString,
        )
        return rpc(request, metadata=client.metadata)

    def duplex(
        self, path: str, request_type: type[_I], output: type[_O]
    ) -> aio.StreamStreamCall[_I, _O]:
        client = self._client
        rpc = client.channel.stream_stream(
            _path(path),
            request_serializer=request_type.SerializeToString,
            response_deserializer=output.FromString,
        )
        return cast("aio.StreamStreamCall[_I, _O]", rpc(metadata=client.metadata))
