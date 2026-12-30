# auv-py

An async Python client for [AUV](https://github.com/moeru-ai/auv). List windows,
capture screenshots, stream frames, run OCR, and control the mouse and keyboard.

Requires Python 3.11+ and the `auv` executable on your PATH.

## Install

```sh
uv add git+https://github.com/moeru-ai/auv-py.git
```

## Quick start

```python
import asyncio

from auv import Auv


async def main():
    async with Auv.start() as client:
        async for window in client.windows:
            print(window.id, window.application_name, window.title)


asyncio.run(main())
```

`Auv.start()` starts a private daemon and stops it when the context exits.
Use `Auv()` to connect to an existing daemon.

## Work with windows and displays

Inside the client context, select a window by ID or application name.

```python
window = await client.windows.resolve(app_name="Safari")
shot = await window.capture()
text = await shot.recognize_text()
image = await shot.image(encoding="jpeg", max_size=(1280, 800))

async with window.frames(fps=15) as frames:
    frame = await frames.latest()
    thumbnail = await frame.image(max_size=(640, 400))
```

Captures stay on the Runner until you request pixels with `image()`.
For more details, see the [SDK guide](docs/parity.md) and [examples](examples/).

## Development

```sh
uv sync --locked
uv run ruff format --check .
uv run ruff check .
uv run ty check --error-on-warning
uv run pytest
```

## License

[Apache-2.0](LICENSE)
