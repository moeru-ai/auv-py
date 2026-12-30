"""Resolve the Rust daemon descriptor and inherited, non-secret AUV_CONTEXT."""

import json
import os
import re
import sys
from collections.abc import Mapping
from dataclasses import dataclass, fields
from functools import cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from .client import Client


@dataclass(frozen=True, slots=True)
class DiscoveredEndpoint:
    endpoint: str
    transport: Literal["grpc", "unix", "npipe"]
    local: Literal[False] = False


@dataclass(frozen=True, slots=True)
class Context:
    config_profile: str | None = None
    daemon_endpoint: str | None = None
    device_id: str | None = None
    device_name: str | None = None
    invocation_id: str | None = None
    run_id: str | None = None


def read_context(env: Mapping[str, str] = os.environ) -> Context:
    """Parse known fields only. Future context additions are ignored."""
    if "AUV_CONTEXT" not in env:
        raise ValueError("AUV_CONTEXT is unavailable")
    source = json.loads(env["AUV_CONTEXT"])
    if not isinstance(source, dict):
        raise ValueError("AUV_CONTEXT must be a JSON object")
    values: dict[str, str] = {}
    for field in fields(Context):
        if field.name in source:
            value = source[field.name]
            if not isinstance(value, str):
                raise ValueError(f"AUV_CONTEXT.{field.name} must be a string")
            values[field.name] = value
    return Context(**values)


def discovery_path(env: Mapping[str, str] = os.environ) -> Path:
    """Mirror Rust directories::ProjectDirs for the current platform."""
    if "AUV_DISCOVERY_FILE" in env:
        return Path(env["AUV_DISCOVERY_FILE"])
    home = Path(env.get("HOME") or Path.home())
    if sys.platform == "darwin":
        root = home / "Library" / "Application Support" / "ai.moeru.auv"
    elif sys.platform == "win32":
        base = Path(env.get("LOCALAPPDATA", ""))
        root = (
            (base if base.is_absolute() else home / "AppData" / "Local") / "moeru" / "auv" / "data"
        )
    else:
        base = Path(env.get("XDG_STATE_HOME", ""))
        root = (base if base.is_absolute() else home / ".local" / "state") / "auv"
    return root / "api-server.json"


def discover_endpoint(
    endpoint: str | None = None, *, env: Mapping[str, str] = os.environ
) -> DiscoveredEndpoint | None:
    """Resolve an explicit address, AUV_ENDPOINT or the user's descriptor, in order."""
    if endpoint is None:
        endpoint = env.get("AUV_ENDPOINT")
    if endpoint is None:
        path = discovery_path(env)
        try:
            raw = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        descriptor = json.loads(raw)
        if not isinstance(descriptor, dict) or not isinstance(descriptor.get("instance_id"), str):
            raise ValueError("Invalid daemon descriptor, expected a string instance_id")
        if not isinstance(descriptor.get("store_root"), str | None):
            raise ValueError("Invalid daemon descriptor store_root")
        endpoint = descriptor.get("endpoint")
        if not isinstance(endpoint, str):
            raise ValueError("Invalid daemon descriptor endpoint")
    if endpoint.startswith(("unix://", "/")):
        path_str = endpoint.removeprefix("unix://")
        if not path_str.startswith("/") or "\0" in path_str:
            raise ValueError("Expected absolute Unix socket path")
        return DiscoveredEndpoint(path_str, "unix")
    if re.fullmatch(r"npipe://\./pipe/[\w.-]+", endpoint, re.ASCII):
        return DiscoveredEndpoint(endpoint, "npipe")
    parsed = urlsplit(endpoint)
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username is not None
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
        or parsed.port == 0
        or any(c.isspace() for c in endpoint)
    ):
        raise ValueError("Expected an absolute Unix socket or gRPC origin")
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    host = f"[{parsed.hostname}]" if ":" in parsed.hostname else parsed.hostname
    return DiscoveredEndpoint(f"{parsed.scheme}://{host}:{port}", "grpc")


def connect_from_context(
    context: Context | None = None,
    *,
    env: Mapping[str, str] = os.environ,
    credential: str | None = None,
    timeout: float = 10,
) -> Client:
    """Return an unopened Client for use with async with."""
    if context is None:
        context = read_context(env)
    if context.daemon_endpoint is None and any(
        item is not None for item in (context.device_id, context.device_name, context.run_id)
    ):
        raise ValueError("Device or Run selection requires a resolved daemon_endpoint")
    if context.config_profile is not None and credential is None:
        raise ValueError("config_profile requires an application-owned credential")
    return connect(
        context.daemon_endpoint,
        discover=True,
        env=env,
        credential=credential,
        device_id=context.device_id,
        run_id=context.run_id,
        timeout=timeout,
    )


def connect(
    endpoint: str | None = None,
    *,
    transport: Literal["http", "grpc", "unix", "npipe"] | None = None,
    discover: bool = False,
    env: Mapping[str, str] = os.environ,
    local: bool = False,
    runner_class: str = "auv.core.local",
    device_id: str | None = None,
    run_id: str | None = None,
    credential: str | None = None,
    timeout: float = 10,
) -> Client:
    """Select an unopened client like JS connect. Discovery determines the transport."""
    if discover and transport is not None:
        raise ValueError("Discovery selects the transport")
    if not discover and endpoint is None and transport in (None, "http"):
        endpoint = "http://127.0.0.1:9847"
    if not discover and not endpoint:
        raise ValueError("Missing endpoint")
    selected = discover_endpoint(endpoint, env=env)
    if selected is None:
        raise FileNotFoundError("AUV daemon descriptor unavailable")
    mode = selected.transport if discover else (transport or "http")
    if selected.transport != ("grpc" if mode == "http" else mode):
        raise ValueError("Transport does not match endpoint")
    client_type: type[Client] = Client
    if mode == "npipe":
        from .named_pipe import NamedPipeClient

        client_type = NamedPipeClient
    elif mode == "http":
        from .web import WebClient

        client_type = WebClient
    return client_type(
        selected.endpoint,
        local=local,
        runner_class=runner_class,
        device_id=device_id,
        run_id=run_id,
        credential=credential,
        timeout=timeout,
    )


CREDENTIAL_STDIN_ENV = "AUV_CREDENTIAL_STDIN"


def inherited_credential(env: Mapping[str, str] = os.environ) -> str | None:
    """Read the parent-supplied first line once, only when the launcher opted in."""
    if CREDENTIAL_STDIN_ENV not in env:
        return None
    return _read_credential()


@cache
def _read_credential() -> str | None:
    # Read a single line without buffering any subsequent application input.
    data = bytearray()
    while (byte := os.read(0, 1)) and byte != b"\n":
        data.extend(byte)
    return data.decode().removesuffix("\r") or None
