# 发布记录 v0.84.0

2026-12-16 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.83.0（`v0.83.0`，提交 `f7c511be764b904f40338bae27cded5b8f6c7725`）。

## 验收范围

基于 `main` 发布提交（见 `v0.84.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0。本版交付 4 张工作卡：[FEAT-176](../work-items/FEAT-176.md)、[DEV-128](../work-items/DEV-128.md)、[DEV-129](../work-items/DEV-129.md)、[BUG-300](../work-items/BUG-300.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.84.0`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`。发布准备树（提交 `3028ad68b6a680b076007a98505017f8c4aca26e` + 本版未提交改动）上先跑统一门禁 `tools/dev_check.py`；打包绑定的全量单测报告与运行状态在发布提交（见 `v0.84.0` 标签）上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144）。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | `native/sketch_solver.cpp` 仅 clang-format 23.1.3 空白重排（修 CI 格式回归，无语义变化），重建 `creo_worker.exe`；实机 `tools/live_tests/test_sketch_stability.py --resume` 8/8 用例全过（`PUBLIC_COORDINATES_PASS`，boundary 最大偏差 0.0021 mm < 0.15 mm、`solver.used=coordinates`、`saved_file_reloaded_and_verified=true`，report19/capsule_xy 失败作业回滚实证） |
| Lint / 未格式化 | 本次新增/修改 Python/C++ 文件 `ruff check` 与 `ruff format --check` 全部通过、零新增诊断；`dev_check` 风格门禁对工作区外来未跟踪 `work/*` 用户脚本报 79 条既有风格回归（不属本次改动、不入发布包，按约定不改写他人在制文件） |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 离线 MCP 契约与独立脚本 | `test_mcp.py --offline`（130 工具 / 契约一致）、`test_update_check.py --network-failure`、`test_model_reconciliation.py --offline` 退出码 0 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败）：含 `test_bug300_terminal_job_paging.py` 4 项与 `test_development_workflow.py` 新增 DEV-129 回归 3 项 |

未测范围：WorkBuddy 黑盒验收；Creo 9 / 12.4 环境对照（本机实测 Creo 10.0.0.0）；运行中服务进程内预检实测；分页装饰字段跨页取值漂移的消费端影响专项评估。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.84.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [FEAT-176](../work-items/FEAT-176.md) | 已有修复但待验收 | 0.84.0 | v0.84.0 | 已有修复但待验收 | 已有修复但待验收 | 静态预检与结构化自愈回执单测全绿、`verify_mode` 延迟磁盘重载三例实机对照通过；未测 WorkBuddy 黑盒、Creo 9/12.4 与运行中服务进程内预检实测。 |
| [DEV-128](../work-items/DEV-128.md) | 已有修复但待验收 | 0.84.0 | v0.84.0 | 已有修复但待验收 | 已有修复但待验收 | 驱动读回分页/侧车适配与刚性求解剖面契约适配后实机 8/8 全过；未测 WorkBuddy 黑盒。 |
| [DEV-129](../work-items/DEV-129.md) | 已有修复但待验收 | 0.84.0 | v0.84.0 | 已有修复但待验收 | 已有修复但待验收 | 门禁阶段汇总回归单测通过；最终验收为 v0.84.0 推送后 GitHub Actions Development checks 全绿。 |
| [BUG-300](../work-items/BUG-300.md) | 已有修复但待验收 | 0.84.0 | v0.84.0 | 已有修复但待验收 | 已有修复但待验收 | 游标快照收窄后终态大作业翻页离线 4 项与实机大失败作业取回通过；未测 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.84.0-source.zip`
- `MCP_CREO_MechDog-0.84.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.84.0-seed-library.zip`
- `MCP_CREO_MechDog-0.84.0-seed-library.zip.sha256`

种子包 SHA256 为 `e76c6b62bf69433c785df6c489651045935483c956ad95bbcd9a05820e362988`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.84.0)

## 相对上一正式包核对（上一版本：0.83.0）

上一正式源码包已按 v0.83.0 发布后核对记录验证。本版仅更新 Python 服务端（`job_pages` 游标快照、FEAT-176 静态预检/自愈回执）、测试工具、离线测试与文档，`native/sketch_solver.cpp` 仅空白格式重排，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.83.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.83.0` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.83.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.83.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | `native/sketch_solver.cpp` 仅 clang-format 空白重排，已重建并在实机 8 用例回归通过 | 建议升级后重编或沿用本版附带说明；无几何语义变化 |
| `protk.dat` 与注册路径 | 与上一版一致 | 直接沿用现有原生注册 |
