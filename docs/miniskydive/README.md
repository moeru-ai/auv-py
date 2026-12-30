# MiniSkydive 的真实模型闭环

[流式与单次截图对照、并发启动诊断](stream.md)

2026-12-31 在 macOS arm64 上运行 [MiniSkydive f64c032 的 SkyDiveRuntime](https://github.com/MiG-NJU/MiniSkydive/blob/f64c0325d63e551028caa061f39ce9ee43fbe7ef/src/skydive_agent/agent/runtime.py#L53-L90) 和 AUV 0.0.45 debug。模型通过本机 8317 端口的 OpenAI 兼容接口调用，模型名为 gpt-5.6-luna。测试使用文字命令，无语音、游戏计分或原生执行器对照。

MiniSkydive 负责模型请求、流式解析、动作队列、历史和反思。
[Python 适配器](../../examples/miniskydive.py) 负责通过 AUV 的 gRPC Runner 截取指定窗口、显式取图、转换像素坐标并投递单击。原生整屏抓取和慢速规划器的 shell 执行均关闭。
[测试窗口](../../examples/WindowProbe.swift) 只在点中红块后显示蓝块。任务中没有给模型目标位置。

| 首帧 | 第一次点击后 | 任务结束后独立取图 |
|---|---|---|
| ![右侧红块](red.jpg) | ![左侧蓝块](blue.jpg) | ![三个绿块](complete.jpg) |

| 布局 | 点击顺序 | 点击执行时间，ms | 整个任务，s |
|---|---|---|---|
| 0 | 右 → 左 | 50.51 / 40.16 | 11.099 |
| 1 | 左 → 中 | 43.84 / 71.73 | 11.578 |
| 2 | 中 → 右 | 1454.76 / 656.86 | 14.515 |

[三轮记录](runs.json)保留动作、反思、接收事件和最终状态，省去本地文件路径和模型用量。
三轮均收到恰好两对按下和抬起，顺序正确，最终三个采样点均为绿色，运行时也返回 completed。
实际执行计时包含刷新窗口和等待输入回执。整轮从提交任务到模型反思结束，包含推理、动作、等待和中间截图，不含启动、首帧和末尾独立检查。

另外两次并行启动均在首帧 CaptureWindow 超过 10 秒，尚未向模型提交任务。其中一次为布局 2，另一次为本地 Qwen 试验。改成串行后取得首帧。未确认超时与布局 2 的高延迟是否同源。这些数据无法证明换执行器会加速完整任务。

## 本地复测

在 auv-py 根目录运行。需要 Xcode 命令行工具、有桌面权限的 AUV 和 MiniSkydive 源码。可用 MINI_URL、MINI_API_KEY 和 --model 选择兼容端点。模型端点会收到测试窗口截图和任务文字。每次用新的输出目录，保留 report.json、前后截图与 MiniSkydive 记录。

```sh
export PYTHONPATH="$HOME/Git/github.com/MiG-NJU/MiniSkydive/src"
export AUV_BINARY="$HOME/Git/github.com/moeru-ai/auv/target/debug/auv"
export MINI_URL=http://127.0.0.1:8317/v1
work=$(mktemp -d)
swiftc examples/WindowProbe.swift -o "$work/probe"
for layout in 0 1 2; do
  uv run --locked --python 3.12 --with httpx --with pillow --with numpy \
    --with pydantic --with starlette --with uvicorn --with python-multipart \
    --with websockets python examples/run_miniskydive.py \
    "$work/probe" "$work/result-$layout" --layout "$layout" --model gpt-5.6-luna
done
```

[启动脚本](../../examples/run_miniskydive.py)只对自己启动的窗口发起操作。验证范围是两个连续单击。未覆盖键盘、拖拽、跨窗口、语音抢占、任意桌面应用或屏幕持续监听。

## 本机 Ollama 试验

同一脚本使用 `MINI_URL=http://127.0.0.1:11434/v1`、`--model qwen3.5:4b` 和布局 1。
在这次 100 秒的试验里，首个动作约 50.5 秒后返回。两次点击坐标为 (180, 350) 和
(355, 320)，而 960 × 480 图中红块的外接矩形为 x=60–300、y=140–340。
两次均返回成功投递，第二次点击后的[截图](qwen-after.jpg)仍停留在第一步。
本次超时前未保存窗口接收端事件，后续脚本已在任务超时时保留结果。
单次试验无法评估该模型的通用能力。
