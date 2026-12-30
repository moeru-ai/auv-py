# MiniSkydive 本地验证

2026-12-31 在 macOS arm64、Python 3.12、AUV 0.0.45 debug 和 MiniSkydive
[ea82529](https://github.com/MiG-NJU/MiniSkydive/blob/ea8252910bd03098c0fe0563aabea74e0f2f65fd/src/skydive_agent/context/history_store.py#L634-L672)
上验证了 [WindowExecutor](../examples/miniskydive.py)。只操作本次启动的 320 × 200
点 AppKit 测试窗口，使用独立的 AUV daemon。没有连接语言模型或启动 Arena。

每轮先调用 CaptureWindow，再按 CaptureRef 获取 640 × 400 JPEG。
MiniSkydive 的 HistoryStore 保存照片后会返回一个新对象，保留时间戳和原来的 JPEG。
适配器检查时间戳、尺寸和 JPEG 对象身份，允许把保存后的帧交还执行器。
它只支持同一进程内的帧。跨进程重新解码或旧帧会被拒绝。

| 窗口内 x，点 | execute，ms | 接收端坐标，左下角原点 |
|---|---|---|
| 80 | 43.75 | 80, 80 |
| 100 | 29.45 | 100, 80 |
| 120 | 40.27 | 120, 80 |
| 140 | 34.88 | 140, 80 |
| 160 | 35.79 | 160, 80 |
| 180 | 38.79 | 180, 80 |

输入 y 均为从顶端向下 120 点。6 次旧帧请求全部被拒绝，6 次有效请求各收到一次
mouseDown 和一次 mouseUp。中位数 37.29 ms，包含重新读取窗口和等待投递回执。
不含启动、截图、存档、模型推理或接收端等待。样本很小，没有同步对照组，不能推断比其他后端更快。

在 MiniSkydive 的 Python 环境安装本项目，把 examples 加入导入路径。
使用明确选择的窗口和像素坐标。以下片段在已打开的 client 上运行。

```python
from miniskydive import WindowExecutor
from skydive_agent.agent.runtime import SkyDiveRuntime

window = await client.driver.get_window(window_id)
executor = WindowExecutor(client.driver, window)
await executor.capture(0)
runtime = SkyDiveRuntime(
    cfg,
    executor=executor,
    frame_provider=executor.current,
    fresh_frame_provider=executor.capture,
)
try:
    result = await runtime.submit_text(goal, wait=True)
finally:
    await runtime.aclose()
```

同步接口只返回缓存。需要新图时显式等待 capture，尤其在第二个任务开始前。
此示例只开放单次左键，未实现键盘或拖动。执行前检查窗口所属进程和大小，
无法判断同一窗口内的控件是否已变。实际应用结果需要另行验证。
