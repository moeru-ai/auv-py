"""Per-Runner reflection with isolated descriptors and ProtoJSON invocation."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import grpc
from google.protobuf.descriptor import MethodDescriptor
from google.protobuf.descriptor_pb2 import FileDescriptorProto
from google.protobuf.descriptor_pool import DescriptorPool
from google.protobuf.json_format import MessageToDict, ParseDict
from google.protobuf.message import Message
from google.protobuf.message_factory import GetMessageClass

from .api.annotations.v1 import annotations_pb2 as opts
from .api.annotations.v1 import method_docs_pb2 as docs_pb
from .api.annotations.v1.method_docs_pb2_grpc import MethodDocsServiceStub
from .api.reflection.v1 import reflection_pb2 as reflection
from .api.reflection.v1.reflection_pb2_grpc import ServerReflectionStub
from .invoke import Invoke
from .schema import ProtobufJsonSchema, protobuf_json_schema

if TYPE_CHECKING:
    from .client import RunnerConnection


def camel_case_name(name: str) -> str:
    return re.sub(r"_([a-z0-9])", lambda match: match[1].upper(), name)


@dataclass(frozen=True)
class Method:
    _client: RunnerConnection = field(repr=False)
    descriptor: MethodDescriptor

    @property
    def id(self) -> str:
        return f"/{self.service}/{self.method}"

    @property
    def service(self) -> str:
        return self.descriptor.containing_service.full_name

    @property
    def method(self) -> str:
        return self.descriptor.name

    @property
    def method_kind(self) -> str:
        if self.descriptor.client_streaming:
            return "bidi_streaming" if self.descriptor.server_streaming else "client_streaming"
        return "server_streaming" if self.descriptor.server_streaming else "unary"

    def _option(self, name: str) -> object:
        # Match the extension's full name even with a per-Runner descriptor pool.
        for key, value in self.descriptor.GetOptions().ListFields():
            if key.is_extension and key.full_name == name:
                return value
        return None

    @property
    def effect(self) -> str:
        value = self._option(opts.effect.full_name)
        if not isinstance(value, int):
            return "unspecified"
        return opts.MethodEffect.Name(value).removeprefix("METHOD_EFFECT_").lower()

    @property
    def presentation(self) -> opts.MethodPresentation | None:
        value = self._option(opts.presentation.full_name)
        return value if isinstance(value, opts.MethodPresentation) else None

    @property
    def input_schema(self) -> ProtobufJsonSchema:
        return protobuf_json_schema(self.descriptor.input_type)

    @property
    def output_schema(self) -> ProtobufJsonSchema:
        return protobuf_json_schema(self.descriptor.output_type)

    def _json(self, message: Message) -> dict[str, Any]:
        return MessageToDict(message, descriptor_pool=self.descriptor.containing_service.file.pool)

    def decode_request(self, body: bytes) -> dict[str, Any]:
        return self._json(GetMessageClass(self.descriptor.input_type).FromString(body))

    def decode_response(self, body: bytes) -> dict[str, Any]:
        return self._json(GetMessageClass(self.descriptor.output_type).FromString(body))

    async def docs(self) -> docs_pb.GetMethodDocsResponse | None:
        client = self._client
        try:
            return await MethodDocsServiceStub(client.channel).GetMethodDocs(
                docs_pb.GetMethodDocsRequest(method=self.id),
                metadata=client.metadata,
                timeout=client.timeout,
            )
        except grpc.aio.AioRpcError as error:
            if error.code() in (grpc.StatusCode.NOT_FOUND, grpc.StatusCode.UNIMPLEMENTED):
                return None
            raise


class DiscoveredRunner:
    """Any advertised method can be inspected. Only discoverable methods can run here."""

    def __init__(self, client: RunnerConnection, methods: list[Method]) -> None:
        self.runner_class = client.route.runner_class
        self._methods = {method.id: method for method in methods}
        self.apis = tuple(
            method for method in methods if method._option(opts.discoverable.full_name)
        )
        self._allowed = {method.id: method for method in self.apis}
        self._invoke = Invoke(client)

    def describe_method(self, path: str) -> Method | None:
        return self._methods.get(path)

    def _resolve(
        self, method: Method | str, kind: str, request: dict[str, Any]
    ) -> tuple[Method, Message, type[Message]]:
        path = method if isinstance(method, str) else method.id
        api = self._allowed.get(path)
        if api is None:
            raise ValueError(f"Method is not discoverable: {path}")
        if api.method_kind != kind:
            raise ValueError(f"{path} is {api.method_kind}, expected {kind}")
        descriptor = api.descriptor
        message = GetMessageClass(descriptor.input_type)()
        ParseDict(request, message, descriptor_pool=descriptor.containing_service.file.pool)
        return api, message, GetMessageClass(descriptor.output_type)

    async def invoke(self, method: Method | str, request: dict[str, Any]) -> dict[str, Any]:
        api, message, output = self._resolve(method, "unary", request)
        return api._json(await self._invoke.unary(api.id, message, output))

    async def server_stream(
        self, method: Method | str, request: dict[str, Any]
    ) -> AsyncIterator[dict[str, Any]]:
        api, message, output = self._resolve(method, "server_streaming", request)
        call = self._invoke.server_stream(api.id, message, output)
        try:
            async for response in call:
                yield api._json(response)
        finally:
            call.cancel()


async def discover_runner(client: RunnerConnection) -> DiscoveredRunner:
    call = ServerReflectionStub(client.channel).ServerReflectionInfo(
        metadata=client.metadata, timeout=client.timeout
    )
    files: dict[str, FileDescriptorProto] = {}

    async def query(
        request: reflection.ServerReflectionRequest, expected: str
    ) -> reflection.ServerReflectionResponse:
        await call.write(request)
        response = await call.read()
        if response is grpc.aio.EOF:
            raise ValueError("Runner closed reflection before replying")
        if response.WhichOneof("message_response") != expected:
            raise ValueError(
                f"Expected {expected} during reflection. {response.error_response.error_message}"
            )
        return response

    async def collect(request: reflection.ServerReflectionRequest) -> None:
        response = await query(request, "file_descriptor_response")
        for raw in response.file_descriptor_response.file_descriptor_proto:
            file = FileDescriptorProto.FromString(raw)
            files[file.name] = file

    try:
        listing = await query(
            reflection.ServerReflectionRequest(list_services=""), "list_services_response"
        )
        services = [item.name for item in listing.list_services_response.service if item.name]
        for service in services:
            await collect(reflection.ServerReflectionRequest(file_containing_symbol=service))
        pending = list(files.values())
        while pending:
            for dependency in pending.pop().dependency:
                if dependency in files:
                    continue
                known = set(files)
                await collect(reflection.ServerReflectionRequest(file_by_filename=dependency))
                if dependency not in files:
                    raise ValueError(f"Missing reflected dependency {dependency}")
                pending.extend(files[name] for name in files.keys() - known)
        await call.done_writing()
    finally:
        call.cancel()

    pool = DescriptorPool()
    while files:
        ready = [
            file for file in files.values() if not any(dep in files for dep in file.dependency)
        ]
        if not ready:
            raise ValueError("Cyclic reflected protobuf dependencies")
        for file in ready:
            pool.Add(file)
            del files[file.name]
    return DiscoveredRunner(
        client,
        [
            Method(client, method)
            for name in services
            for method in pool.FindServiceByName(name).methods
        ],
    )
