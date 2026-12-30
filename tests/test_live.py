"""Opt-in checks on a local AUV binary. No captures or input."""

import os
from pathlib import Path

import pytest

from auv import Auv


@pytest.mark.skipif(not os.getenv("AUV_BINARY"), reason="Set AUV_BINARY for live tests")
async def test_owned_daemon(tmp_path: Path) -> None:
    async with Auv.start(binary=os.environ["AUV_BINARY"], store=tmp_path) as client:
        daemon = client.daemon
        assert daemon is not None and daemon.pid > 0 and daemon.store_root == tmp_path
        async with daemon.connect() as other:
            assert (await other.health()).id == daemon.id == (await client.health()).id
        assert await client.devices()
        assert all([window.id async for window in client.windows])
        assert all([screen.display_id async for screen in client.displays])
        desktop = client.driver
        assert isinstance(await desktop.list_displays(), list)
        assert isinstance(await desktop.list_windows(), list)
        discovered = await desktop.discover()
        method = discovered.describe_method("/auv.api.driver.v1.DisplayService/ListDisplays")
        assert method and method in discovered.apis
        assert isinstance((await discovered.invoke(method, {})).get("displays", []), list)
        for api in discovered.apis:
            assert api.input_schema and api.output_schema
    assert await daemon.wait() == 0
    with pytest.raises(RuntimeError):
        _ = client.channel
