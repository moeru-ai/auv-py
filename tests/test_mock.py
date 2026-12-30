"""Exercise mock run lifecycle, error statuses and live reflection."""

import grpc
import pytest
from grpc import aio

from auv import Client
from auv.api.reflection.v1 import reflection_pb2 as reflection
from auv.api.reflection.v1.reflection_pb2_grpc import ServerReflectionStub
from auv.api.runtime.v1 import run_pb2 as runs
from auv.api.runtime.v1.run_pb2_grpc import RunServiceStub
from auv.mock import MockDevice, create_mock_transport


async def test_mock_daemon_lifecycle_and_reflection() -> None:
    async with (
        create_mock_transport(device=MockDevice("device", "Test")) as socket,
        Client(socket) as client,
    ):
        assert (await client.devices())[0].ref.device_id == "device"
        stub = RunServiceStub(client.channel)
        run = (await stub.CreateRun(runs.CreateRunRequest(labels={"a": "b"}))).run
        assert run.phase == runs.RUN_PHASE_RUNNING
        stopped = await stub.StopRun(
            runs.StopRunRequest(run=run.ref, outcome=runs.RUN_OUTCOME_FAILED)
        )
        assert stopped.run.phase == runs.RUN_PHASE_FAILED and stopped.run.HasField("completed_at")
        assert (await stub.ListRuns(runs.ListRunsRequest())).runs[0] == stopped.run
        with pytest.raises(aio.AioRpcError) as exc:
            await stub.GetRun(runs.GetRunRequest())
        assert exc.value.code() == grpc.StatusCode.NOT_FOUND
        call = ServerReflectionStub(client.channel).ServerReflectionInfo()
        await call.write(reflection.ServerReflectionRequest(list_services=""))
        service = runs.DESCRIPTOR.services_by_name["RunService"].full_name
        assert service in {s.name for s in (await call.read()).list_services_response.service}
        await call.write(reflection.ServerReflectionRequest(file_containing_symbol=service))
        assert (await call.read()).file_descriptor_response.file_descriptor_proto[
            0
        ] == runs.DESCRIPTOR.serialized_pb
        await call.done_writing()
