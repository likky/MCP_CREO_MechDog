# 发布记录 v0.77.0

2026-12-14 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.76.0（`v0.76.0`，提交 `454e671234f7d7ff23b223d0f6f5230ea0478d0d`）。

## 验收范围

基于 `codex/bug287-feat165-frigate-fixes` 合入 `main` 后的工作树（发布提交见 `v0.77.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 4 张工作卡：[BUG-287](../work-items/BUG-287.md)、[BUG-288](../work-items/BUG-288.md)、[FEAT-165](../work-items/FEAT-165.md) 与 [FEAT-166](../work-items/FEAT-166.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --work-item BUG-287`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.77.0`、`python bridge.py build` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 与 C++ 源文件零新增回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 20） |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| 原生增量编译（`python bridge.py build`） | `build/creo_worker.exe` 编译成功（含 `native/generic_solid.cpp`、`native/cut_diagnostics.h` 与 `native/preview.h`） |
| Creo 10.0.0.0 原生实机（release 42） | 4 项场景通过（工作卡记录，均重载 true）：JPEG tight 整舰居中（job `8afc4fd3…`）；XZ 法向实体跨度 `[-30, -10] mm` 与 `into_material=true` 一次切通（job `3142cfac…`/`13ce723d…`）；`execute_plan(response_detail="summary")` 内联完成（job `e60b36d4…`）；`creo_new_loft_part(plan_file, replace_if_exists)` 首建/覆盖均内联完成、`volume_mm3=7000.0`（job `0be563eb…`/`18469cee…`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：闭合 `b_spline` 切除 `ProFeatStatus=6` 再生失败分支的实机复现（源码合同单测覆盖）、装配 `placement="default"` 拒收的 Creo 10 实机提交级复现（离线准入用例覆盖）、Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.77.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-287](../work-items/BUG-287.md) | 已有修复但待验收 | 0.77.0 | v0.77.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 7/7、布局门禁 9/9、compact 门禁 14/14 与 Creo 10 实机 3 项通过；闭合样条失败分支与 Creo 9/12.4、WorkBuddy 黑盒待验。 |
| [BUG-288](../work-items/BUG-288.md) | 已有修复但待验收 | 0.77.0 | v0.77.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 7/7、compact 门禁 14/14 与 `frigate_asm3` 分区直读复核通过；装配拒收仅离线用例、Creo 9/12.4 与 WorkBuddy 黑盒待验。 |
| [FEAT-165](../work-items/FEAT-165.md) | 已有修复但待验收 | 0.77.0 | v0.77.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 7/7 与 `response_detail="summary"` 内联实机通过；WorkBuddy 黑盒待验。 |
| [FEAT-166](../work-items/FEAT-166.md) | 已有修复但待验收 | 0.77.0 | v0.77.0 | 已有修复但待验收 | 已有修复但待验收 | 单测 7/7、compact 20 工具门禁 14/14 与 `plan_file` 首建/覆盖实机通过；Creo 9/12.4 与 WorkBuddy 黑盒待验。 |

## 附件

- `MCP_CREO_MechDog-0.77.0-source.zip`
- `MCP_CREO_MechDog-0.77.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.77.0-seed-library.zip`
- `MCP_CREO_MechDog-0.77.0-seed-library.zip.sha256`

种子包 SHA256 为 `0df98ef1c34c31ae5bb22e9c89f1fa6cd1c6f187ec2bc8589ecbd05a3bc231be`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.77.0)

## 相对上一正式包核对（上一版本：0.76.0）

上一正式源码包已按 v0.76.0 发布后核对记录验证。本版更新了 `native/generic_solid.cpp`、`native/cut_diagnostics.h` 与 `native/preview.h`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.76.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.76.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `bb930bd716836a75e14d3527febb274a4b2b112fef90e123a1f2eb8187d58269` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
