# MCP_CREO_MechDog 0.86.0 发布说明

上一版本：0.85.0（`v0.85.0`，提交 `3b6f61ba`）。

- **适用场景**：长期运行本机 MCP 服务、自动化脚本维护与 Creo 原生扩展开发的团队；本版不改变建模工具面与几何语义，重点降低异常路径资源泄漏风险并规范安装入口与旧模块迁移。
- **工程整理**：[DEV-133](../work-items/DEV-133.md) 新增 `native/toolkit_raii.h`，用 `ProArrayHandle<T>` 与 `ScopedHandle<T, FreeFn>` 统一持有 `ProArrayAlloc` / `ProSelectionAlloc` / `ProElementAlloc` / `ProElempathAlloc` 产生的句柄与数组，异常或提前返回时自动释放；Worker 翻译单元内 18 个原生源码文件迁移到守卫，元素树父子关系与返回值等所有权转移显式 `release()`，深释放 API（`ProAsmcompconstraintArrayFree`、`ProReferencearrayFree`、`ProArgumentProarrayFree`）保留各自专用所有者。现有 50 个域翻译单元均在 2000 行门禁内，不新增拆分。
- **入口与兼容**：[DEV-134](../work-items/DEV-134.md) `pyproject.toml` 新增标准 `creo-mechdog` 控制台入口（可编辑安装生成 `.venv\Scripts\creo-mechdog.exe`），与 `python -m creo_mechdog` 等价；根目录 7 个兼容垫片仅在作为库被 import 时发出 `DeprecationWarning` 并指向 `creo_mechdog` 包内模块，作为脚本或 MCP 入口直接执行时保持静默与原行为。
- **验证证据**：MSVC 全量重编通过；新增离线原生守卫单测覆盖释放一次、空守卫、重分配、提前返回、异常、`release()` 与移动语义，STL 导出 27 用例与曲面守卫 3 用例回归通过；布局门禁、文档/台账/发布记录门禁与全量单测通过；本机 Creo 会话执行 5 个建模作业均 `stage=verified` 且 `saved_file_reloaded_and_verified=true`。详见[发布记录](../validation/RELEASE-0.86.0.md)。
- **兼容性与升级说明**：工具清单、输入参数、返回字段与模型语义与 0.85.0 一致，直接升级；旧客户端继续使用根 `server.py` 无需改动。原生执行器因 RAII 迁移重新编译，升级后随包替换 `creo_worker.exe`；回调 DLL、loader 与第三方头保持不变。
- **未测范围**：WorkBuddy 黑盒；Creo 9/12.4 独立对照；实机 `tools/live_tests/test_general.py` 未跑到末尾的转体与钣金盘用例（首轮已运行的 5 个作业成功，复跑在 `toolkit-channel.json` 遇到环境通道占用 `WinError 5`）；真实 MCP 客户端逐一切换到 `creo-mechdog` 入口。
