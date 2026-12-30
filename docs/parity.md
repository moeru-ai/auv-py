# Python coverage of @auv-js/sdk 0.0.45

The comparison uses AUV commit `c393cc9c` and the [JS SDK](https://github.com/moeru-ai/auv/tree/c393cc9c/js/packages/sdk/src).
The [method map](sdk-methods.json) lists each JS operation and its Python path relative to the object in this table.

| JS interface | Python object | Callable members |
| --- | --- | ---: |
| AuvClient | `client` | 26 |
| RunnerClient | `client.driver` or `client.runner("auv.core.local")` | 41 |
| WindowClient | `await client.driver.windows.get(window_id)` | 21 |
| ScrollStreamController | `await window.scroll_stream(begin)` | 3 |
| DiscoveredRunner | `await client.driver.discover()` | 3 |
| DescribedRpcMethod | `discovered.describe_method(path)` | 3 |
| AuvDaemon | `client.daemon` inside `start_local()` | 2 |

The count covers 99 methods on seven interfaces. A method can be a shortcut for another call, or a controller operation with no separate RPC. The count excludes properties, package exports, signatures, protocol fields and platform behavior. The checker reads the current TypeScript interface style. The [surface test](../tests/test_parity.py) verifies that every mapped Python object is callable. Review parser changes if upstream changes declaration syntax.

Run these commands from the Python checkout with a sibling AUV checkout.

```sh
uv run --locked python scripts/check_parity.py ../auv/js/packages/sdk
AUV_BINARY="$PWD/../auv/target/debug/auv" uv run --locked pytest -q
```

Review each changed path before using `--write` to update the map.

## Python resource API

[Resource examples](../README.md#work-with-windows-and-displays)
cover direct window, display, capture, frame and input operations. The JS map tracks
the underlying capabilities. It excludes Python shortcuts. See the
[resource tests](../tests/test_resources.py), [input tests](../tests/test_inputs.py)
and [video tests](../tests/test_video.py) for the mock transport checks.

### Migration from 0.1.0a2

`Auv` and `Client` refer to the same class. `Auv.start()` is the existing
`start_local()` context manager. `window.capture()` returns a `WindowCapture`
with the same `.capture` and `.window` fields. Use `shot.raw` for serialization
or protobuf type checks. `driver.capture_window()` still returns the protobuf.

## Usage differences

- The daemon control methods live on `client.control`. `client.health()` and `client.devices()` remain available. Control calls omit Runner routing headers. A child route inherits Device and Run selections and cannot silently change them.
- `start_local()` yields a connected client. The child handle exposes its ID, PID, store, binary and endpoints. `daemon.connect()` gives another context manager. Use `await daemon.wait()` for the exit code or `await daemon.stop()` to shut down early. Owner credentials remain private to the handle.
- `Client(path_or_origin)` selects Unix or native gRPC. `connect(discover=True)` resolves an endpoint, environment or descriptor. `connect_from_context()` reads AUV_CONTEXT. `inherited_credential()` explicitly consumes a launcher-provided credential when requested by the parent.
- `uv add 'auv-py[web]'` enables `WebClient(origin)` and `connect(transport="http")`. Use the `windows` extra and `connect("npipe://./pipe/auv", transport="npipe")` for Windows named pipes. Alternative channels implement the call shapes used by this SDK. For arbitrary grpcio channel features use native gRPC.
- Requests use generated messages, snake_case fields and protobuf enums. For nested durations use `datetime.timedelta(milliseconds=400)` or a protobuf Duration. Helpers ending in `_ms` take milliseconds. Client deadlines use seconds. Use asyncio cancellation and `asyncio.timeout` for operation lifetimes.
- `window.press_keys`, `window.type_text` and `window.paste_text` default to foreground preferred. The original flat `driver.press_keys` and `driver.click` retain background-only defaults. Inspect delivery receipts separately from application state.
- `driver.captures.image(shot)` defaults to RGBA. The earlier `driver.get_image(shot.capture.ref)` defaults to JPEG. Both allow bounds, cropping and explicit encoding. OCR accepts the existing capture reference.
- Streaming calls return async iterables. Use `write`, `done_writing` and `read` on duplex calls. Cancel early exits with `call.cancel()`. The higher-level `window_frames` context closes its own subscription.
- Geometry helpers, Position, key splitting, input failure details, driver enums, schema projection, mock daemon and transport are exported by `auv`. For mocks pass generated Servicer implementations to `create_mock_transport`.
- Dynamic calls use `await discovered.invoke(path, request_dict)` or `async for item in discovered.server_stream(path, request_dict)`. Only discoverable RPCs are accepted. Typed custom services can use `client.invoke.unary`, `server_stream` and `duplex` with a full gRPC path and protobuf types.

## Evidence and limits

- [Local daemon tests](../tests/test_live.py) and [lifecycle tests](../tests/test_endpoints.py) use a private daemon for metadata, Run and Runner lifecycle, reflection, schema generation and a dynamic display query. One macOS run returned 58 reflected methods, of which 56 were discoverable. These counts depend on the Runner.
- [Service tests](../tests/test_service_calls.py), [window tests](../tests/test_windows.py), [discovery tests](../tests/test_discovery.py) and [control tests](../tests/test_control.py) exercise request fields, responses and stream behavior using fixtures. They do not establish OS permission grants, actual input delivery, H.264 encoder availability or desktop performance.
- [Web tests](../tests/test_web.py) cover HTTP and WebSocket behavior. A paired loopback probe also exercised health, devices, Runner classes, display listing and reflection against the macOS daemon. User session RPCs require native gRPC because the daemon provides no HTTP binding for them.
- [Named pipe tests](../tests/test_named_pipe.py) use a Unix byte stream against grpcio to test HTTP/2 framing, large payloads, cancellation, deadlines and trailers. Native Windows pipe creation, connection and launcher startup need validation on Windows.
- [MiniSkydive timing data](miniskydive/stream.md) was collected before this API expansion. It measures the window frame path and JPEG retrieval. It does not benchmark video or the new transports.
