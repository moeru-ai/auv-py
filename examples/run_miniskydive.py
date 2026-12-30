"""Run MiniSkydive against the isolated two-step AppKit fixture."""

import argparse
import asyncio
import io
import json
import os
import time
from contextlib import AsyncExitStack
from pathlib import Path

from miniskydive import WindowExecutor
from PIL import Image  # ty: ignore[import-not-found]
from skydive_agent.agent.runtime import SkyDiveRuntime  # ty: ignore[import-not-found]
from skydive_agent.audio.asr import MockASR  # ty: ignore[import-not-found]
from skydive_agent.config import AppConfig  # ty: ignore[import-not-found]
from skydive_agent.types import EngineEvent  # ty: ignore[import-not-found]

from auv import Auv

GOAL = (
    "Click the red tile once. Look at the updated screenshot before your next action. "
    "Then click the blue tile once. Finish when all tiles are green and COMPLETE is visible. "
    "Use a single click per step. Do not click gray or green tiles."
)


async def run(
    app: asyncio.subprocess.Process, out: Path, model: str, stream: bool, settle_ms: int
) -> bool:
    assert app.stdout
    window_id = (await asyncio.wait_for(app.stdout.readline(), 5)).decode().strip()
    cfg = AppConfig()
    cfg.agent.max_steps_per_task = 5
    cfg.agent.allow_slow_bash = False
    cfg.agent.auto_capture_screen = False
    cfg.agent.dry_run = False
    cfg.agent.post_action_settle_ms = settle_ms
    cfg.agent.device_target = "macos"
    cfg.agent.coord_space = "pixel"
    cfg.vad.backend = "energy"
    cfg.context.runs_dir = str(out / "history")
    cfg.llm.base_url = os.getenv("MINI_URL", "http://127.0.0.1:8317/v1")
    cfg.llm.model = model
    cfg.llm.api_key_value = os.getenv("MINI_API_KEY", "no-key")
    cfg.llm.dialect = "openai"
    cfg.llm.action_temperature = cfg.llm.reflect_temperature = None
    async with AsyncExitStack() as stack:
        client = await stack.enter_async_context(
            Auv.start(store=out / "store", binary=os.getenv("AUV_BINARY", "auv"), rpc_timeout=15)
        )
        window = await client.windows.get(window_id)
        if window.process_id != app.pid or window.title != "AUV MiniSkydive probe":
            raise RuntimeError("Unexpected fixture window")
        frames = None
        if stream:
            frames = await stack.enter_async_context(window.frames(fps=15))
        executor = WindowExecutor(client.driver, window.raw, frames)
        before = await executor.capture(0)
        (out / "before.jpg").write_bytes(before.jpeg_bytes)
        runtime = SkyDiveRuntime(
            cfg,
            executor=executor,
            frame_provider=executor.current,
            fresh_frame_provider=executor.capture,
            asr=MockASR(),
        )
        started = time.perf_counter()
        events = []

        def observe(event: EngineEvent) -> None:
            if event.type in {
                "action.result",
                "reflection.json",
                "task.completed",
                "frame.captured",
                "error",
            }:
                record = {"ms": round((time.perf_counter() - started) * 1000), **event.to_dict()}
                events.append(record)
                print(json.dumps(record, default=str)[:450], flush=True)

        runtime.on_event(observe)
        try:
            try:
                result = await asyncio.wait_for(runtime.submit_text(GOAL, wait=True), 100)
            except TimeoutError:
                result = {"status": "timeout"}
            elapsed = round((time.perf_counter() - started) * 1000)
        finally:
            await runtime.aclose()
        final = await executor.capture(1000, verify=True)
        (out / "after.jpg").write_bytes(final.jpeg_bytes)
        with Image.open(io.BytesIO(final.jpeg_bytes)) as image:
            pixels = [
                image.getpixel((int(image.width * f), image.height // 2))
                for f in (0.1875, 0.5, 0.8125)
            ]
        green = all(g > r + 40 and g > b + 40 for r, g, b in pixels)
        lines = []
        while True:
            try:
                line = await asyncio.wait_for(app.stdout.readline(), 0.25)
            except TimeoutError:
                break
            if not line:
                break
            lines.append(line.decode().strip())
        exact = (
            len(lines) == 4
            and lines[::2] == ["down", "down"]
            and lines[1].endswith("hit 1")
            and lines[3].endswith("hit 2")
        )
        summary = {
            "model": model,
            "stream": stream,
            "settle_ms": settle_ms,
            "timings": executor.timings,
            "status": result.get("status"),
            "elapsed_ms": elapsed,
            "receiver": lines,
            "green": green,
            "exact": exact,
        }
        print(summary)
        (out / "report.json").write_text(
            json.dumps({**summary, "events": events}, indent=2, default=str)
        )
        return green and exact and result.get("status") == "completed"


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", default="gpt-5.6-luna")
    parser.add_argument("--layout", type=int, choices=(0, 1, 2), default=0)
    parser.add_argument("--one-shot", action="store_true")
    parser.add_argument("--settle-ms", type=int, default=0)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    app = await asyncio.create_subprocess_exec(
        args.fixture.resolve(), str(args.layout), stdout=asyncio.subprocess.PIPE
    )
    try:
        if not await run(app, args.output, args.model, not args.one_shot, args.settle_ms):
            raise SystemExit(1)
    finally:
        if app.returncode is None:
            app.terminate()
        await app.wait()


if __name__ == "__main__":
    asyncio.run(main())
