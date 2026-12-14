# 发布记录 v0.76.0

2026-12-14 MINOR，公开工具 130（默认 `compact` 暴露 19），内置种子 12 枚。上一版本：0.75.0（`v0.75.0`，提交 `fd60b52c80587b756cf94313684fad17d2664b2b`）。

## 验收范围

基于 `codex/feat164-bug286-drone-round2-fixes` 合入 `main` 后的工作树（发布提交见 `v0.76.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 2 张工作卡：[FEAT-164](../work-items/FEAT-164.md) 与 [BUG-286](../work-items/BUG-286.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --work-item FEAT-164`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.76.0`、`python bridge.py build` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 与 C++ 源文件零新增回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 19） |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| 原生增量编译（`python bridge.py build`） | `build/creo_worker.exe` 编译成功（含 `native/generic_round.cpp`、`native/placement.cpp`、`native/surfaces.cpp` 与 `native/round_preview.h`） |
| Creo 10.0.0.0 原生实机（release 42） | 4 / 4 场景通过（工作卡记录，均重载 true）：同圆双弧自动去重圆角 `[55, 56]`（`ΔV=-105.4612 mm³`）；`chamfer(reference_mode="sequential")` 双直边 `[78, 115]`（`ΔV=-120.0 mm³`）；`dry_run` + `radius_too_large` 上限建议（job `01ae265c…`，`limiting_geometry_mm=10.0`、`max_feasible_size_mm=9.5`，回滚 true）；`axis_pattern` 圆角种子 `AXIS_PATTERN_UNSUPPORTED_LEADER`（回滚 true） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：`boolean_bodies(method="union")` 原生 `-1` 实机复现（仅离线诊断包装验证）、Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.76.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [FEAT-164](../work-items/FEAT-164.md) | 已有修复但待验收 | 0.76.0 | v0.76.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 7/7、布局门禁 9/9、compact 门禁 14/14 与 Creo 10 实机 3 场景通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |
| [BUG-286](../work-items/BUG-286.md) | 已有修复但待验收 | 0.76.0 | v0.76.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 7/7 与 Creo 10 轴阵列种子场景通过；`boolean_bodies(union)` 原生复现待测；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.76.0-source.zip`
- `MCP_CREO_MechDog-0.76.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.76.0-seed-library.zip`
- `MCP_CREO_MechDog-0.76.0-seed-library.zip.sha256`

种子包 SHA256 为 `7eff55bb52247a3d38680fc0fd32527cc2e91c007f739873d44db0b72ddc5761`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.76.0)

## 相对上一正式包核对（上一版本：0.75.0）

上一正式源码包已按 v0.75.0 发布后核对记录验证。本版更新了 `native/generic_round.cpp`、`native/placement.cpp`、`native/round_preview.h` 与 `native/surfaces.cpp`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.75.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.75.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `977d5be5e205e9c41d0dbf5725e2775ba35e8a6e3f8c324c483bc9ccb6f9e85d` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
