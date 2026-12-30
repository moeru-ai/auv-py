# MiniSkydive 窗口流实测

2026-12-31，macOS arm64，AUV 0.0.45 debug，MiniSkydive f64c032。
[双步任务](README.md)的布局 1，模型 gpt-5.6-luna。两轮均将
`post_action_settle_ms` 从上轮的 250 ms 调为 0，依次运行流式和单次路径。
[两轮原始时序](stream.json)包含模型事件、窗口接收记录和最终像素验证。

| 取图阶段 | 流式等待引用 + JPEG，ms | 单次截图 + JPEG，ms |
|---|---|---|
| 首帧 | 193.2 + 51.7 | 209.5 + 49.5 |
| 点击红块后 | 51.7 + 51.3 | 153.2 + 50.5 |
| 点击蓝块后 | 44.9 + 53.2 | 153.1 + 51.1 |

流式帧序号为 1、3、5。两轮各收到两对正确的按下与抬起，任务结束后均另取单次截图检查三个绿块。
从提交任务到反思结束分别为 11.943 秒和 10.134 秒，取图节省的时间未转化为本次端到端加速。
只各测一轮，模型请求耗时会波动。首帧计时从适配器开始等帧算起，不含创建进程和首次窗口查询。

## 输入和截图分别计时

| 路径 | 第一次 GetWindow / ClickPoint，ms | 第二次 GetWindow / ClickPoint，ms |
|---|---|---|
| 流式 | 48.0 / 53.8 | 30.7 / 26.7 |
| 单次 | 26.3 / 30.5 | 32.2 / 19.7 |

早先记录中的 1455 ms 是两次 RPC 的总耗时，未包含截图。旧数据没有分段，无法从这组新样本还原当时哪一步阻塞。
[Runner](https://github.com/moeru-ai/auv/blob/c393cc9c1075b23c7df560aa5e5c5bc5c8a28ee5/crates/auv-cli/src/runner/local_driver.rs#L786-L797)
在点击时也会解析窗口。macOS 的 [get](https://github.com/moeru-ai/auv/blob/c393cc9c1075b23c7df560aa5e5c5bc5c8a28ee5/crates/auv-driver-macos/src/session.rs#L266-L277)
通过列举窗口查找 ID，因此一次点击有两次查询。客户端仍需确认 PID 和窗口大小，不能直接删掉前置检查。

## 冷启动

另起两个独立 daemon 和测试窗口并发读取首帧，每种路径做两对。单次截图四次都超过本次 15 秒 RPC 限时。
流式的四次尝试中，两次报告 ScreenCaptureKit 内容查询超时，一次报告系统授权错误 -3801，另一次客户端等帧超时。
进程采样在开流时观察到 resolveWindowCaptureTarget → lookupShareableContent → semaphore.wait，
单次截图进程在客户端退出后仍有样本停在 capture_window_xcap → SLSWindowListCreateImageProxying。
[系统查询和单次截图共用 10 秒原生预算](https://github.com/moeru-ai/auv/blob/c393cc9c1075b23c7df560aa5e5c5bc5c8a28ee5/crates/auv-driver-macos/native/swift/Sources/AuvMacosNative/Capture.swift#L245-L287)，
随后还有 [xcap 回退](https://github.com/moeru-ai/auv/blob/c393cc9c1075b23c7df560aa5e5c5bc5c8a28ee5/crates/auv-driver-macos/src/session.rs#L2570-L2582)。
没有证据表明所有超时都源自同一个授权问题。复用已打开的订阅能避免重复初始化，但首次打开也依赖系统授权和内容查询。

## 当前用法

[启动器](../../examples/run_miniskydive.py)默认使用按窗口订阅的 SubscribeFrames，订阅本身持有租约，退出上下文取消订阅。
示例限发 15 fps，只保留最新帧引用，需要时再取 JPEG。初次读取遵守示例客户端的 15 秒期限，首次超时或服务端错误直接上报。
动作后要求序号递增且时间晚于请求，静态窗口 120 ms 无新帧时才尝试单次截图。严格时间比较要求本地同一台机器的单调时钟。
终态独立取图使用零帧龄并检查返回来源。加入 --one-shot 切换为单次截图，加入 --settle-ms 250 可复原原先等待设置。
早期对照运行使用 10 秒客户端期限、2 秒首帧等待，两轮均未触及期限。并发复测后才更改启动超时处理。
