# AUV Python 客户端的设计取舍

目标是让 Python Agent 在一个任务内复用 AUV Runner。用户安装 wheel 后就能导入客户端，运行时另需可连接的 AUV daemon。更新协议和日常调用分开处理。

## 发行包和开发环境

[MLCommons Endpoints](https://github.com/mlcommons/endpoints/blob/719746338d2e05b56ebe784dd601458190cba2d8/pyproject.toml#L1-L36) 使用 `uv_build` 和 `src` 布局。[Pydantic AI](https://github.com/pydantic/pydantic-ai/blob/e5c3389986f7e751c145a6c2f9402cd066e30b4f/pyproject.toml#L236-L253) 把测试工具放在开发依赖组，并在[同一份清单里配置 Ruff](https://github.com/pydantic/pydantic-ai/blob/e5c3389986f7e751c145a6c2f9402cd066e30b4f/pyproject.toml#L342-L352)。

本项目的 [pyproject.toml](../pyproject.toml) 将发行名 `auv-py` 映射为 `src/auv`。按 [uv 的默认规则](https://docs.astral.sh/uv/concepts/build-backend/)，省略 `module-name` 会寻找 `auv_py`。明确使用 `auv` 还能让生成文件里的 `auv.api.*` 绝对导入保持原样。运行依赖只包含 gRPC、Protobuf 和 Google 公共协议。开发检查与重新生成协议分别使用 `dev`、`codegen` 组。

## 由协议生成类型

[Qdrant Python 客户端](https://github.com/qdrant/qdrant-client/blob/b8069bf3c1fd6166cabde57a4e55a0de6114d6f6/tools/generate_grpc_client.sh#L71-L83) 同时生成消息、服务和类型声明，并在生成后改写导入。AUV 的协议路径本就符合 Python 包层次，[生成脚本](../scripts/generate.py) 直接以 AUV 的 `proto/` 为导入根，使用 [gRPC 官方示例中的三项输出](https://grpc.io/docs/languages/python/basics/)。

- `*_pb2.py` 实现消息，`*_pb2.pyi` 为消息提供静态类型。
- `*_pb2_grpc.py` 提供服务桩。消息声明不覆盖所有异步 RPC 方法，高层 API 仍需明确标注参数和返回类型。
- [`py.typed`](https://typing.python.org/en/latest/spec/distributing.html#packaging-type-information) 告诉下游类型检查器使用包内的类型信息。Ruff 和 ty 检查手写代码，协议更新通过重新生成、包内导入和调用测试验证。

发布前先更新绑定，再用 `uv build --no-sources` 构建。建议在仓库外分别安装 wheel 和 sdist，导入客户端与生成模块，并用最低支持的运行依赖再测一遍。生成器升级时尤其要检查 [Protobuf 的运行时兼容边界](https://protobuf.dev/support/cross-version-runtime-guarantee/)。

## 一次连接，多次操作

[gRPC 的异步客户端示例](https://github.com/grpc/grpc/blob/169022b13e918eb274bbefec92d3df73bc81c7e1/examples/python/helloworld/async_greeter_client.py#L24-L28) 用异步上下文管理 channel。[Qdrant](https://github.com/qdrant/qdrant-client/blob/b8069bf3c1fd6166cabde57a4e55a0de6114d6f6/qdrant_client/async_qdrant_remote.py#L321-L363) 让多个服务桩共享连接池。对于单机 Agent，先让一个客户端在同一事件循环里复用一条连接，退出时关闭。需要并发扩容时再测排队延迟和吞吐。

AUV 还要求把操作路由到目标 Runner。[上游 SDK](https://github.com/moeru-ai/auv/blob/c393cc9c1075b23c7df560aa5e5c5bc5c8a28ee5/js/packages/sdk/src/apis/auv/invoke.ts#L88-L102) 使用 `auv-runner-class`，并按需携带 `auv-device-id` 和 `auv-run-id`。这些元数据应由客户端统一提供。截图先返回引用，显式取图时再传输像素。点击保留输入回执，应用效果另行验证。[RPC 超时](https://grpc.io/docs/guides/deadlines/) 后，输入可能已送出。遇到不确定的投递结果，先读回现场，再决定是否重新操作。

## Ruff 规则选择

在 [pyproject.toml](../pyproject.toml) 中保留 Python 3.11、100 列、异步检查和类型标注检查。生成的协议文件仍由生成脚本管理。比较过以下项目后，按 SDK 的使用场景选择规则。

- [HTTPX](https://github.com/encode/httpx/blob/master/pyproject.toml#L92-L100) 和 [FastAPI](https://github.com/fastapi/fastapi/blob/master/pyproject.toml#L284-L301) 分别提供了启用 `PIE`、`C4` 和 `W` 的参考。
- [Pydantic](https://github.com/pydantic/pydantic/blob/main/pyproject.toml#L216-L235) 使用 `PERF` 和 `T10` 检查低效写法和遗留调试语句。[Ruff 自身](https://github.com/astral-sh/ruff/blob/main/pyproject.toml#L303-L323) 选用了多条简化表达式和限制宽泛忽略的规则。本项目启用稳定版 `SIM`、`PGH003` 和 `PGH004`。
- [OpenAI Python](https://github.com/openai/openai-python/blob/main/pyproject.toml#L220-L244) 单独选择 `TC004`。本项目另选 `TC005`、`TC006`、`TC007` 和 `TC010`。未强制 `TC001` 至 `TC003`，因为移走仅用于注解的导入可能导致下游使用 `typing.get_type_hints()` 时找不到类型。
