"""Launch an app-owned daemon on a private Unix socket by default."""

from __future__ import annotations

import asyncio
import json
import math
import os
import re
import secrets
from collections.abc import AsyncGenerator, Mapping, Sequence
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import dataclass, field
from ipaddress import ip_address
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, Literal, TypedDict
from uuid import uuid4

if TYPE_CHECKING:
    from .client import Client


class RGBA(TypedDict):
    """Normalized channels in [0, 1]."""

    red: float
    green: float
    blue: float
    alpha: float


class SVGCursor(TypedDict):
    kind: Literal["svg"]
    source: str


class BuiltInCursor(TypedDict):
    kind: Literal["built_in"]
    variant: Literal["auv", "auv_click", "you"]


class CursorShadow(TypedDict):
    color: RGBA
    blur_radius: float
    offset_x: float
    offset_y: float


class OverlayTheme(TypedDict, total=False):
    """Native daemon launch schema. Colors also accept #RRGGBB or #RRGGBBAA."""

    cursor_image: SVGCursor | BuiltInCursor
    cursor_label_background: str | RGBA
    cursor_label_foreground: str | RGBA
    cursor_shadow: CursorShadow
    outline_color: str | RGBA
    status_background: str | RGBA
    status_foreground: str | RGBA


async def _stop(process: asyncio.subprocess.Process, shutdown_timeout: float) -> None:
    if process.stdin:
        process.stdin.close()
    try:
        await asyncio.wait_for(process.wait(), shutdown_timeout)
    except TimeoutError:
        if process.returncode is None:
            process.kill()
        await process.wait()


@dataclass(frozen=True, slots=True)
class Daemon:
    """App-owned child state. Lifetime is bounded by start_local's context."""

    id: str
    endpoints: tuple[str, ...]
    binary_path: str
    store_root: Path
    _process: asyncio.subprocess.Process = field(repr=False)
    _credential: str | None = field(repr=False)
    _shutdown_timeout: float = field(repr=False)
    _rpc_timeout: float = field(repr=False)

    @property
    def pid(self) -> int:
        return self._process.pid

    def connect(self, *, timeout: float | None = None) -> Client:
        """Open an independent channel with the same local owner identity."""
        from .endpoints import connect

        return connect(
            self.endpoints[0],
            discover=True,
            local=True,
            credential=self._credential,
            timeout=self._rpc_timeout if timeout is None else timeout,
        )

    async def wait(self) -> int:
        """Return the subprocess exit code, negative for signals on POSIX."""
        return await self._process.wait()

    async def stop(self) -> int:
        await _stop(self._process, self._shutdown_timeout)
        return await self.wait()


def _listeners(
    paths: Sequence[str | Path], directory: Path, instance: str, *, windows: bool
) -> list[tuple[str, str]]:
    if windows:
        pipes = [str(p) for p in paths] or [r"\\.\pipe\auv-" + instance]
        result = []
        for pipe in pipes:
            prefix = r"\\.\pipe" + "\\"
            name = pipe.removeprefix(prefix)
            if name == pipe or not re.fullmatch(r"[\w.-]+", name, re.ASCII):
                raise ValueError("Expected a local Windows named pipe")
            result.append((pipe, f"npipe://./pipe/{name}"))
        return result
    sockets = [Path(p) for p in paths] or [directory / "daemon.sock"]
    if not all(path.is_absolute() for path in sockets):
        raise ValueError("Expected absolute local socket paths")
    return [(str(path), f"unix://{path}") for path in sockets]


@asynccontextmanager
async def start_local(
    *,
    store: str | Path = ".auv/store",
    binary: str | Path = "auv",
    rpc_timeout: float = 10,
    startup_timeout: float | None = None,
    shutdown_timeout: float = 5,
    daemon_idle_timeout_seconds: int | None = None,
    discovery_file: str | Path | None = None,
    no_register: bool | None = None,
    environment: Mapping[str, str] | None = None,
    working_directory: str | Path | None = None,
    pairing_store: str | Path | None = None,
    runner_providers: Sequence[str | Path] = (),
    local_sockets: Sequence[str | Path] = (),
    local_auth_methods: Sequence[Literal["launcher-token", "os-user", "paired-device"]] = (
        "launcher-token",
    ),
    remote_listeners: Sequence[tuple[str, int]] = (),
    overlay_theme: OverlayTheme | None = None,
    macos_helper_app: str | Path | None = None,
) -> AsyncGenerator[Client]:
    """Own a daemon until context exit, connecting through its first local socket.

    Remote listeners require an explicit IP and port and paired Device authentication.
    Overlay keys and enum names use native snake_case. Registration is opt-in.
    """
    from .endpoints import connect

    windows = os.name == "nt"
    startup_timeout = rpc_timeout if startup_timeout is None else startup_timeout
    if not all(math.isfinite(t) and t > 0 for t in (startup_timeout, shutdown_timeout)):
        raise ValueError("Startup and shutdown timeouts must be finite and positive")
    if discovery_file is not None and no_register:
        raise ValueError("discovery_file conflicts with no_register")
    methods = set(local_auth_methods)
    if not methods.intersection({"launcher-token", "os-user"}) or methods.difference(
        {"launcher-token", "os-user", "paired-device"}
    ):
        raise ValueError(
            "Expected supported local authentication methods including an owner method"
        )
    instance = str(uuid4())
    args = [
        "serve",
        "--id",
        instance,
        "--exit-on-stdin-close",
        "--local-auth-allowed-methods",
        ",".join(local_auth_methods),
        "--store-root",
        str(store),
    ]
    if daemon_idle_timeout_seconds is not None:
        if type(daemon_idle_timeout_seconds) is not int or daemon_idle_timeout_seconds <= 0:
            raise ValueError("Expected positive integer idle timeout in seconds")
        args.extend(["--daemon-idle-timeout", str(daemon_idle_timeout_seconds)])
    if discovery_file is not None:
        args.extend(["--discovery-file", str(discovery_file)])
    elif no_register is not False:
        args.append("--no-register")
    if pairing_store is not None:
        args.extend(["--pairing-store", str(pairing_store)])
    for provider in runner_providers:
        args.extend(["--runner-provider", str(provider)])
    endpoints: list[str] = []
    if remote_listeners:
        args.extend(["--remote-auth-allowed-methods", "paired-device"])
    for host, port in remote_listeners:
        if type(port) is not int or not 0 < port <= 65535:
            raise ValueError("Remote listeners require an explicit port")
        ip = ip_address(host)
        address = f"[{ip}]:{port}" if ip.version == 6 else f"{ip}:{port}"
        args.extend(["--remote-bind", address])
        endpoints.append(f"http://{address}")
    env = {**os.environ, **(environment or {})}
    if overlay_theme is not None:
        env["AUV_OVERLAY_THEME"] = json.dumps(dict(overlay_theme), allow_nan=False)
    if macos_helper_app is not None:
        env["AUV_MACOS_HELPER_APP"] = str(macos_helper_app)
    credential = secrets.token_hex(32) if "launcher-token" in methods else None
    # macOS user temp paths can exceed the sockaddr_un path limit.
    with TemporaryDirectory(prefix="auv-", dir=None if windows else "/tmp") as directory:
        listeners = _listeners(local_sockets, Path(directory), instance, windows=windows)
        for path, _ in listeners:
            args.extend(["--local-socket", path])
        local_uris = [uri for _, uri in listeners]
        all_endpoints = tuple(local_uris + endpoints)
        if local_sockets or windows:
            endpoints.extend(local_uris)
        client = connect(
            local_uris[0], discover=True, local=True, credential=credential, timeout=rpc_timeout
        )
        process = await asyncio.create_subprocess_exec(
            binary,
            *args,
            cwd=working_directory,
            env=env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.DEVNULL,
        )
        try:
            async with AsyncExitStack() as stack:
                async with asyncio.timeout(startup_timeout):
                    if credential is not None:
                        assert process.stdin is not None
                        process.stdin.write(credential.encode("ascii") + b"\n")
                        await process.stdin.drain()
                    while not windows and not await asyncio.to_thread(
                        Path(listeners[0][0]).is_socket
                    ):
                        if process.returncode is not None:
                            raise ChildProcessError(
                                f"AUV exited during startup ({process.returncode})"
                            )
                        await asyncio.sleep(0.02)
                    for endpoint in endpoints:
                        while True:
                            try:
                                async with connect(
                                    endpoint, discover=True, timeout=startup_timeout
                                ) as probe:
                                    observed = (await probe.health()).id
                                break
                            except FileNotFoundError:
                                if (
                                    not endpoint.startswith("npipe:")
                                    or process.returncode is not None
                                ):
                                    raise
                                await asyncio.sleep(0.02)
                        if observed != instance:
                            raise ConnectionError("Unexpected AUV daemon instance")
                    await stack.enter_async_context(client)
                    if (await client.health()).id != instance:
                        raise ConnectionError("Unexpected AUV daemon instance")
                client.daemon = Daemon(
                    instance,
                    all_endpoints,
                    str(binary),
                    (Path(working_directory or ".") / store).resolve(),
                    process,
                    credential,
                    shutdown_timeout,
                    rpc_timeout,
                )
                yield client
        finally:
            await _stop(process, shutdown_timeout)
