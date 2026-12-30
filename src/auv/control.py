"""Daemon management calls. Routing headers belong to Runner operations only."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping, Sequence
from datetime import timedelta
from secrets import token_hex
from typing import TYPE_CHECKING, Literal, TypeVar

from google.protobuf.message import DecodeError, Message
from grpc import aio

from auv.api.daemon.v1 import device_pb2 as devices
from auv.api.daemon.v1 import pairing_pb2 as pairing
from auv.api.daemon.v1 import user_session_pb2 as sessions
from auv.api.daemon.v1.device_pb2_grpc import DeviceServiceStub
from auv.api.daemon.v1.pairing_pb2_grpc import PairingServiceStub
from auv.api.daemon.v1.resource_pb2 import DeviceRef
from auv.api.daemon.v1.user_session_pb2_grpc import UserSessionServiceStub
from auv.api.runtime.v1 import run_pb2 as runs
from auv.api.runtime.v1 import runner_pb2 as runners
from auv.api.runtime.v1.resource_pb2 import RunnerClassRef, RunnerRef, RunRef
from auv.api.runtime.v1.run_pb2_grpc import RunServiceStub
from auv.api.runtime.v1.runner_pb2_grpc import RunnerClassServiceStub, RunnerServiceStub

if TYPE_CHECKING:
    from auv.client import Client

_T = TypeVar("_T")

_OUTCOMES = {
    "succeeded": runs.RUN_OUTCOME_SUCCEEDED,
    "failed": runs.RUN_OUTCOME_FAILED,
    "canceled": runs.RUN_OUTCOME_CANCELED,
}
_LIFECYCLES = {
    "ephemeral": runners.RUNNER_LIFECYCLE_EPHEMERAL,
    "unless_idle": runners.RUNNER_LIFECYCLE_UNLESS_IDLE,
    "unless_shutdown": runners.RUNNER_LIFECYCLE_UNLESS_SHUTDOWN,
}


class DeviceEntryError(RuntimeError):
    """A daemon-reported session failure with a typed reason."""

    def __init__(self, reason: sessions.DeviceEntryErrorReason) -> None:
        self.reason = reason
        super().__init__(f"Device entry failed (reason {reason})")


def _duration(ms: int | None) -> timedelta | None:
    if ms is None:
        return None
    if ms < 0:
        raise ValueError("Duration must be non-negative")
    return timedelta(milliseconds=ms)


def _device(value: devices.Device) -> devices.Device:
    if not value.ref.device_id:
        raise ValueError("Daemon omitted Device.ref.device_id")
    return value


def _session(value: sessions.UserSession) -> sessions.UserSession:
    if not value.session_selector or not value.user or not value.lock_state:
        raise ValueError("Daemon omitted UserSession selector, user or lock state")
    return value


def _run(value: runs.Run) -> runs.Run:
    if not value.ref.run_id or any(not d.device_id for d in value.devices):
        raise ValueError("Daemon omitted a Run or Device reference")
    return value


def _runner(value: runners.Runner) -> runners.Runner:
    if not value.ref.runner_id or not value.device.device_id or not value.runner_class.runner_class:
        raise ValueError("Daemon omitted a Runner, Device or RunnerClass reference")
    return value


def _runner_class(value: runners.RunnerClass) -> runners.RunnerClass:
    if not value.ref.runner_class:
        raise ValueError("Daemon omitted RunnerClass.ref.runner_class")
    return value


class Control:
    """Manage daemon resources without inheriting the client's active Run."""

    def __init__(self, client: Client) -> None:
        self._client = client

    async def _call(self, rpc: Callable[..., Awaitable[_T]], request: Message) -> _T:
        return await rpc(request, metadata=self._client._auth, timeout=self._client.timeout)

    async def _entry(self, rpc: Callable[..., Awaitable[_T]], request: Message) -> _T:
        from auv.input_helpers import rpc_status

        try:
            return await self._call(rpc, request)
        except aio.AioRpcError as exc:
            status = rpc_status(exc)
            if status is not None:
                detail = sessions.DeviceEntryError()
                for item in status.details:
                    try:
                        if item.Unpack(detail):
                            if not detail.reason:
                                raise ValueError("Daemon omitted DeviceEntryError.reason") from exc
                            raise DeviceEntryError(detail.reason) from exc
                    except DecodeError:
                        continue
            raise

    def _selected_device(self, device_id: str | None) -> DeviceRef | None:
        if device_id is None:
            return None
        if self._client.local:
            raise ValueError("A local connection cannot select an explicit Device")
        if not device_id:
            raise ValueError("Empty Device ID")
        return DeviceRef(device_id=device_id)

    async def list_devices(self) -> tuple[devices.Device, ...]:
        result = await self._call(
            DeviceServiceStub(self._client.channel).ListDevices, devices.ListDevicesRequest()
        )
        return tuple(_device(d) for d in result.devices)

    async def get_device(self, device_id: str) -> devices.Device:
        result = await self._call(
            DeviceServiceStub(self._client.channel).GetDevice,
            devices.GetDeviceRequest(device=DeviceRef(device_id=device_id)),
        )
        return _device(result.device)

    async def list_user_sessions(self) -> tuple[sessions.UserSession, ...]:
        result = await self._entry(
            UserSessionServiceStub(self._client.channel).ListUserSessions,
            sessions.ListUserSessionsRequest(),
        )
        if not result.HasField("list"):
            raise ValueError("Daemon omitted UserSessionList")
        return tuple(_session(s) for s in result.list.sessions)

    async def get_user_session(self, session_selector: str) -> sessions.UserSession:
        if not session_selector:
            raise ValueError("Empty session selector")
        result = await self._entry(
            UserSessionServiceStub(self._client.channel).GetUserSession,
            sessions.GetUserSessionRequest(session_selector=session_selector),
        )
        return _session(result.session)

    async def ensure_user_session_unlocked(
        self, *, user: str | None = None, session_selector: str | None = None
    ) -> sessions.EnsureUserSessionUnlockedEffect:
        """Explicitly request the daemon's configured session entry policy."""
        if (user is None) == (session_selector is None) or not (user or session_selector):
            raise ValueError("Specify exactly one non-empty user or session_selector")
        result = await self._entry(
            UserSessionServiceStub(self._client.channel).EnsureUserSessionUnlocked,
            sessions.EnsureUserSessionUnlockedRequest(user=user, session_selector=session_selector),
        )
        effect = result.effect
        if not effect.user or effect.kind not in (
            sessions.DEVICE_ENTRY_EFFECT_KIND_ALREADY_USABLE,
            sessions.DEVICE_ENTRY_EFFECT_KIND_UNLOCKED_EXISTING_SESSION,
        ):
            raise ValueError("Missing or unsupported Device entry effect")
        return effect

    async def create_run(
        self, *, device_ids: Sequence[str] = (), labels: Mapping[str, str] | None = None
    ) -> runs.Run:
        if isinstance(device_ids, str):
            raise ValueError("Provide a sequence of Device IDs")
        refs = [self._selected_device(d) for d in device_ids]
        result = await self._call(
            RunServiceStub(self._client.channel).CreateRun,
            runs.CreateRunRequest(devices=[d for d in refs if d is not None], labels=labels),
        )
        return _run(result.run)

    async def get_run(self, run_id: str) -> runs.Run:
        result = await self._call(
            RunServiceStub(self._client.channel).GetRun,
            runs.GetRunRequest(run=RunRef(run_id=run_id)),
        )
        return _run(result.run)

    async def list_runs(self) -> tuple[runs.Run, ...]:
        result = await self._call(
            RunServiceStub(self._client.channel).ListRuns, runs.ListRunsRequest()
        )
        return tuple(_run(r) for r in result.runs)

    async def stop_run(
        self, run_id: str, outcome: Literal["succeeded", "failed", "canceled"]
    ) -> runs.Run:
        if outcome not in _OUTCOMES:
            raise ValueError("Unknown Run outcome")
        result = await self._call(
            RunServiceStub(self._client.channel).StopRun,
            runs.StopRunRequest(run=RunRef(run_id=run_id), outcome=_OUTCOMES[outcome]),
        )
        return _run(result.run)

    async def create_runner(
        self,
        runner_class: str,
        *,
        lifecycle: Literal["ephemeral", "unless_idle", "unless_shutdown"],
        device_id: str | None = None,
        labels: Mapping[str, str] | None = None,
        idle_timeout_ms: int | None = None,
    ) -> runners.Runner:
        if lifecycle not in _LIFECYCLES:
            raise ValueError("Unknown Runner lifecycle")
        request = runners.CreateRunnerRequest(
            device=self._selected_device(device_id),
            runner_class=RunnerClassRef(runner_class=runner_class),
            labels=labels,
            lifecycle=_LIFECYCLES[lifecycle],
            idle_timeout=_duration(idle_timeout_ms),
        )
        result = await self._call(RunnerServiceStub(self._client.channel).CreateRunner, request)
        return _runner(result.runner)

    async def get_runner(self, runner_id: str) -> runners.Runner:
        result = await self._call(
            RunnerServiceStub(self._client.channel).GetRunner,
            runners.GetRunnerRequest(runner=RunnerRef(runner_id=runner_id)),
        )
        return _runner(result.runner)

    async def list_runners(self) -> tuple[runners.Runner, ...]:
        result = await self._call(
            RunnerServiceStub(self._client.channel).ListRunners, runners.ListRunnersRequest()
        )
        return tuple(_runner(r) for r in result.runners)

    async def delete_runner(
        self, runner_id: str, *, grace_period_ms: int | None = None, force: bool = False
    ) -> runners.Runner:
        request = runners.DeleteRunnerRequest(
            runner=RunnerRef(runner_id=runner_id),
            grace_period=_duration(grace_period_ms),
            force=force,
        )
        result = await self._call(RunnerServiceStub(self._client.channel).DeleteRunner, request)
        return _runner(result.runner)

    async def list_runner_classes(
        self, *, device_id: str | None = None
    ) -> tuple[runners.RunnerClass, ...]:
        request = runners.ListRunnerClassesRequest(device=self._selected_device(device_id))
        result = await self._call(
            RunnerClassServiceStub(self._client.channel).ListRunnerClasses, request
        )
        return tuple(_runner_class(c) for c in result.runner_classes)

    async def get_runner_class(
        self, runner_class: str, *, device_id: str | None = None
    ) -> runners.RunnerClass:
        request = runners.GetRunnerClassRequest(
            device=self._selected_device(device_id),
            runner_class=RunnerClassRef(runner_class=runner_class),
        )
        result = await self._call(
            RunnerClassServiceStub(self._client.channel).GetRunnerClass, request
        )
        return _runner_class(result.runner_class)

    async def create_pairing_token(
        self, *, ttl_ms: int | None = None
    ) -> pairing.CreatePairingTokenResponse:
        """Issue a single-use token. Keep the returned message private."""
        request = pairing.CreatePairingTokenRequest(ttl=_duration(ttl_ms))
        return await self._call(
            PairingServiceStub(self._client.channel).CreatePairingToken, request
        )

    async def pair_device(
        self, token: pairing.CreatePairingTokenResponse, *, label: str, device_id: str | None = None
    ) -> pairing.PairDeviceResponse:
        """Enroll a Device. The response contains its private credential."""
        request = pairing.PairDeviceRequest(
            token=token.token,
            label=label,
            device_id=token_hex(32) if device_id is None else device_id,
        )
        return await self._call(PairingServiceStub(self._client.channel).PairDevice, request)

    async def revoke_device_credential(self, selector: str) -> bool:
        result = await self._call(
            PairingServiceStub(self._client.channel).RevokeDeviceCredential,
            pairing.RevokeDeviceCredentialRequest(device_id=selector),
        )
        return result.revoked

    async def set_paired_device_enabled(self, selector: str, *, enabled: bool) -> bool:
        result = await self._call(
            PairingServiceStub(self._client.channel).SetPairedDeviceEnabled,
            pairing.SetPairedDeviceEnabledRequest(device_selector=selector, enabled=enabled),
        )
        return result.changed

    async def unpair_device(self, selector: str) -> bool:
        result = await self._call(
            PairingServiceStub(self._client.channel).UnpairDevice,
            pairing.UnpairDeviceRequest(device_selector=selector),
        )
        return result.removed
