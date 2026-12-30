"""Exercise daemon stubs on an inert channel with real request codecs."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from google.rpc.status_pb2 import Status
from grpc import StatusCode, aio

from auv.api.daemon.v1 import device_pb2 as devices
from auv.api.daemon.v1 import pairing_pb2 as pairing
from auv.api.daemon.v1 import user_session_pb2 as sessions
from auv.api.daemon.v1.resource_pb2 import DeviceRef
from auv.api.runtime.v1 import run_pb2 as runs
from auv.api.runtime.v1 import runner_pb2 as runners
from auv.api.runtime.v1.resource_pb2 import RunnerClassRef, RunnerRef, RunRef
from auv.client import Client
from auv.control import Control, DeviceEntryError


@pytest.fixture
def rpc() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def control(rpc: AsyncMock) -> Control:
    client = MagicMock(spec=Client)
    client.local = False
    client.timeout = 4
    client._auth = ()
    client.channel.unary_unary.return_value = rpc
    return Control(client)


async def test_runs(control: Control, rpc: AsyncMock) -> None:
    run = runs.Run(ref=RunRef(run_id="one"), devices=[DeviceRef(device_id="desk")])
    rpc.return_value = runs.CreateRunResponse(run=run)
    assert await control.create_run(device_ids=["desk"], labels={"test": "ok"}) == run
    rpc.assert_awaited_once_with(
        runs.CreateRunRequest(devices=run.devices, labels={"test": "ok"}), metadata=(), timeout=4
    )
    rpc.return_value = runs.GetRunResponse(run=run)
    assert await control.get_run("one") == run
    assert rpc.await_args_list[-1].args[0].run == run.ref
    rpc.return_value = runs.ListRunsResponse(runs=[run])
    assert await control.list_runs() == (run,)
    rpc.return_value = runs.StopRunResponse(run=run)
    assert await control.stop_run("one", "canceled") == run
    assert rpc.await_args_list[-1].args[0] == runs.StopRunRequest(
        run=run.ref, outcome=runs.RUN_OUTCOME_CANCELED
    )
    rpc.return_value = runs.GetRunResponse()
    with pytest.raises(ValueError, match="reference"):
        await control.get_run("missing")


async def test_runners(control: Control, rpc: AsyncMock) -> None:
    ref = RunnerClassRef(runner_class="core")
    device = DeviceRef(device_id="desktop")
    kind = runners.RunnerClass(ref=ref)
    runner = runners.Runner(ref=RunnerRef(runner_id="r"), runner_class=ref, device=device)
    rpc.return_value = runners.ListRunnerClassesResponse(runner_classes=[kind])
    assert await control.list_runner_classes() == (kind,)
    assert not rpc.await_args_list[-1].args[0].HasField("device")
    rpc.return_value = runners.GetRunnerClassResponse(runner_class=kind)
    assert await control.get_runner_class("core", device_id="desktop") == kind
    assert rpc.await_args_list[-1].args[0].device == device
    rpc.return_value = runners.CreateRunnerResponse(runner=runner)
    assert (
        await control.create_runner("core", lifecycle="unless_idle", idle_timeout_ms=1250) == runner
    )
    request = rpc.await_args_list[-1].args[0]
    assert request.lifecycle == runners.RUNNER_LIFECYCLE_UNLESS_IDLE
    assert request.idle_timeout.seconds == 1 and request.idle_timeout.nanos == 250000000
    rpc.return_value = runners.GetRunnerResponse(runner=runner)
    assert await control.get_runner("r") == runner
    assert rpc.await_args_list[-1].args[0].runner == runner.ref
    rpc.return_value = runners.ListRunnersResponse(runners=[runner])
    assert await control.list_runners() == (runner,)
    rpc.return_value = runners.DeleteRunnerResponse(runner=runner)
    assert await control.delete_runner("r", grace_period_ms=0, force=True) == runner
    assert (
        rpc.await_args_list[-1].args[0].HasField("grace_period")
        and rpc.await_args_list[-1].args[0].force
    )


async def test_devices_and_sessions(control: Control, rpc: AsyncMock) -> None:
    device = devices.Device(ref=DeviceRef(device_id="d"))
    rpc.return_value = devices.ListDevicesResponse(devices=[device])
    assert await control.list_devices() == (device,)
    rpc.return_value = devices.GetDeviceResponse(device=device)
    assert await control.get_device("d") == device
    assert rpc.await_args_list[-1].args[0].device == device.ref
    session = sessions.UserSession(
        session_selector="seat", user="example", lock_state=sessions.USER_SESSION_LOCK_STATE_USABLE
    )
    rpc.return_value = sessions.ListUserSessionsResponse(
        list=sessions.UserSessionList(sessions=[session])
    )
    assert await control.list_user_sessions() == (session,)
    rpc.return_value = sessions.GetUserSessionResponse(session=session)
    assert await control.get_user_session("seat") == session
    assert rpc.await_args_list[-1].args[0].session_selector == "seat"
    with pytest.raises(ValueError, match="exactly one"):
        await control.ensure_user_session_unlocked(user="example", session_selector="seat")
    status = Status(code=9, message="disabled")
    reason = sessions.DEVICE_ENTRY_ERROR_REASON_DISABLED
    status.details.add().Pack(sessions.DeviceEntryError(reason=reason))
    rpc.side_effect = aio.AioRpcError(
        StatusCode.FAILED_PRECONDITION,
        aio.Metadata(),
        aio.Metadata(("grpc-status-details-bin", status.SerializeToString())),
        details="disabled",
    )
    with pytest.raises(DeviceEntryError) as exc:
        await control.get_user_session("seat")
    assert exc.value.reason == reason


async def test_pairing_messages(control: Control, rpc: AsyncMock) -> None:
    rpc.return_value = pairing.CreatePairingTokenResponse(token="fixture")
    token = await control.create_pairing_token(ttl_ms=101)
    assert rpc.await_args_list[-1].args[0].ttl.nanos == 101000000
    rpc.return_value = pairing.PairDeviceResponse(device_id="d")
    assert (await control.pair_device(token, label="example")).device_id == "d"
    assert len(rpc.await_args_list[-1].args[0].device_id) == 64
    assert rpc.await_args_list[-1].args[0].token == "fixture"
    rpc.return_value = pairing.RevokeDeviceCredentialResponse(revoked=True)
    assert await control.revoke_device_credential("d")
    assert rpc.await_args_list[-1].args[0].device_id == "d"
    rpc.return_value = pairing.SetPairedDeviceEnabledResponse(changed=False)
    assert not await control.set_paired_device_enabled("d", enabled=True)
    assert rpc.await_args_list[-1].args[0].enabled
    rpc.return_value = pairing.UnpairDeviceResponse(removed=True)
    assert await control.unpair_device("d")
    assert rpc.await_args_list[-1].args[0].device_selector == "d"
