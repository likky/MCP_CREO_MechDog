# 渐进布局与模块边界

DEV-002 将服务、任务与通用桥接、Creo 启动协调和桌面 worker 移入 `src/creo_mechdog/`。新安装的客户端通过 `python -m creo_mechdog` 启动服务，已有客户端可继续使用根 `server.py`。根 `bridge.py` 承接构建与后台任务命令。

```text
src/creo_mechdog/     Python 包：服务、输入校验、任务调度、模型登记与建模辅助
native/              worker 入口、特征实现、回调 DLL 和头文件
native/third_party/  第三方代码与许可
tests/unit/          Python 单元测试
tools/               原生实机驱动、构建、发布与证据汇总
docs/                功能台账、开发、安装、版本与验收记录
examples/            可运行建模计划
seed_library/        原生种子和清单
```

## Python 边界

包内 `server.py` 按 `server_parts/registry.py` 的固定顺序注册 `server_parts/tools_*.py` 里的公开工具，`capabilities.py` 统一登记工具与启用条件。包内 `bridge.py` 与 `server.py` 是门面（DEV-119）：实现按域拆在 `bridge_parts/`、`server_parts/`，`bridge.runtime()` 在每次调用时把门面上的可打桩绑定交给各域，单测仍通过 `patch.object(bridge, "<name>")` 打桩。`creo_startup.py` 与 `desktop_worker.py` 协调后台启动和多个本地 MCP 进程。根目录 `capabilities.py`、`schema.py`、`airfoil.py`、`profile_checks.py`、`seeds.py` 转发包内实现。

DEV-002 区分代码包、只读分发资源与可写数据的位置。`bridge.ROOT` 从 `paths.SOURCE_PATHS` 取得安装根，模型、任务、构建、配置和 Toolkit 锁仍使用该位置。根入口会核对 editable 安装属于同一安装根。MCP 运行信息记录 `server._SOURCE_NAMES` 所列源码（根入口转发模块、包内模块和原生文件等）的指纹。

服务 lifespan 调用 `creo_mechdog.creo_startup` 进行后台初始化。GUI 工作目录为安装根下的 `build/creo_session`，跨源码副本的启动锁、预留和诊断位于当前用户的 LocalAppData，按 Windows 会话、安装和 PSF 定位。

根 `server.py`、`bridge.py` 直接执行时转发包内入口，导入时复用同一个包内模块实例。单元与实机测试路径分批迁移时，同时更新发现入口和文档命令。

### 一次建模任务

1. 客户端通过 `creo_startup_status` 等待会话就绪。`creo_execute_plan` 经包内 `generic_bridge.py` 检查计划、能力和 `expected_revision`。准入后在 `jobs/<job_id>/` 写入 `request.json` 和 `job.json`，启动独立的 `bridge.py run-job <job_id>` 进程；变更类工具默认内联等待至多 12 秒（`inline_wait.py`），未结束再返回任务 ID。
2. 包内 `bridge._run_job_dispatch` 按任务种类分派。普通建模进入 `generic_bridge.run_generic_job`；收养、打开文件、擦除会话和状态对账分别进入对应模块。持锁构建时，`build_native()` 先刷新 `native/constants.inc`，再根据原生源码、SDK 头文件及配置的指纹复用或重建执行器与回调 DLL。
3. runner 优先通过常驻的 `creo_worker.exe daemon` 热连接执行（`worker_daemon.py` 协调，空闲 90 秒退出），不符合条件或出错时回退到冷启动的 `creo_worker.exe generic <job_dir>`。worker 连接 Creo，写入 `native_result.json`、`native.log` 和 `output/`。runner 根据原生回执、几何与保存重载证据收尾，更新模型 revision 或记录失败；结果不明确时保留现场。客户端用 `creo_get_job` 查询。compact 回执受 32 KiB 预算约束，受保护的测量标量见 `operation_results.OUTCOME_OPERATION_KEYS`。

## C++ 边界

`native/` 下的领域 `.cpp` 各自是独立翻译单元，清单在 `bridge_parts/native_build.py` 的 `NATIVE_TUS`，由 `bridge.build_native()` 用 MSVC 编译并链接成 `creo_worker.exe`，共用预编译头 `native/pch.h`。`worker.cpp` 是进程入口；操作分派在 `generic_dispatch.cpp`（`execute_operation` 及按 `op` 展开的 if/else 链），特征实现在对应领域的 `.cpp`。跨翻译单元共享的声明放 `worker_core.h`、`generic_api.h`、`generic_internal.h`，其余 helper 保持内部链接，实现文件之间不得文本包含。`blend_sync.cpp`、`blend_loader.cpp` 不进执行器，各自编译为 DLL，见[回调生命周期](../CALLBACK_LIFECYCLE.md)。新增建模操作的分派、特征文件和 include 顺序见 [Toolkit 接入指南](CREO_TOOLKIT_GUIDE.md#4-把能力接入当前项目)。

`tools/check_native_layout.py`（`tests/unit/test_native_layout_gate.py` 对当前检出运行）检查翻译单元清单、实现文件之间的文本包含、行数上限（`generic.cpp` 1500 行，其余 2000 行）和身份覆盖：除 `pch.cpp` 和两个回调 DLL 的源文件外，每个 `.cpp` 都要在 `NATIVE_TUS` 里，`server._SOURCE_NAMES` 要覆盖全部 worker 翻译单元。新增 `.cpp` 时两处同步登记，否则它不参与构建或让门禁失败。

DEV-133 新增 `native/toolkit_raii.h`：Worker TU 的 `ProArrayAlloc` / `ProSelectionAlloc` / `ProElementAlloc` / `ProElempathAlloc` 句柄统一由 `ProArrayHandle<T>` 与 `ScopedHandle<T, FreeFn>` 守卫，异常或提前返回路径自动释放；所有权交给元素树或调用方时显式 `release()`。`ProAsmcompconstraintArrayFree`、`ProReferencearrayFree`、`ProArgumentProarrayFree` 等深释放 API 保留各自的专用守卫。现有 50 个域翻译单元均在行数预算内，本轮不新增拆分；后续增长触发 2000 行上限时再按域另立拆分条目。

DEV-003 提取了 Toolkit 连接、当前模型、输出目录、特征别名、操作结果等执行上下文，明确资源归属和函数声明。

DEV-004 在此基础上把各模块逐个转为独立编译，维护头文件依赖、符号可见性、SDK include 顺序以及执行器与同步 DLL 的边界，并同步了构建脚本、源码指纹和打包规则。构建仍走 MSVC 构建桥接，没有引入 CMake；两个条目的余项以[台账](../BACKLOG.md)为准。

## 布局演进

DEV-001–DEV-004 完成了文档门禁、Python 包化、C++ 执行上下文和独立编译迁移；历史批次记录保留在 Git 历史与 [DEV-002 工作卡](../work-items/DEV-002.md)。当前布局以上文模块边界为准，日常检查见 [开发入口](../DEVELOPMENT.md)。
