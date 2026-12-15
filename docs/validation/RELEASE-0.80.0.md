# 发布记录 v0.80.0

2026-12-15 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.79.0（`v0.79.0`，提交 `06f935ba0ac8cd0fa349198f04845b2a537b80d0`）。

## 验收范围

基于 `main` 发布提交（见 `v0.80.0` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 2 张工作卡：[BUG-293](../work-items/BUG-293.md) 与 [FEAT-169](../work-items/FEAT-169.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.80.0`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 改动 Python 文件 0 / 0（本版无 C++ 原生源码变更） |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| Creo 10.0.0.0 原生实机（release 42） | job `5f570db7…` / `45a5d717…`（3 点三次 `b_spline` + 端点切矢，`geometry_deviation=1.22e-18 mm`，`section_area_agreement` `delta_pct=-0.0006%`、`circle.diameter` 14 位一致、`surface_filter.normal` 有向/无向）、job `326c89c3…`（`round dry_run` compact 直出完整 `precheck` 与 `matched_count`），均 `saved_file_reloaded_and_verified=true` |
| WorkBuddy 黑盒复测（Creo 10） | P04 上夹全件（job `947b9685…`）体积 −0.123%、面积 −0.006%、质心偏差 0.059 mm（≤0.1 mm）三项同时达标；compact 预检、32 KiB 裁剪、`surface_filter.normal`、`circle.diameter` 全部通过 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.80.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-293](../work-items/BUG-293.md) | 已有修复但待验收 | 0.80.0 | v0.80.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机与 WorkBuddy 黑盒通过；Creo 9/12.4 待验。 |
| [FEAT-169](../work-items/FEAT-169.md) | 已有修复但待验收 | 0.80.0 | v0.80.0 | 已有修复但待验收 | 已有修复但待验收 | Creo 10 实机与 WorkBuddy 黑盒 P04 全件通过；Creo 9/12.4 待验。 |

## 附件

- `MCP_CREO_MechDog-0.80.0-source.zip`
- `MCP_CREO_MechDog-0.80.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.80.0-seed-library.zip`
- `MCP_CREO_MechDog-0.80.0-seed-library.zip.sha256`

种子包 SHA256 为 `54349b742150367da7ed130a56c90e552c39b42a7b3db851982d07750962e323`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.80.0)

## 相对上一正式包核对（上一版本：0.79.0）

上一正式源码包已按 v0.79.0 发布后核对记录验证。本版仅更新 Python 服务端（`src/creo_mechdog/`）、调用端 Skill（`.agents/skills/creo-modeling/`）与单测/文档，无任何 C++ 原生源码、第三方头与许可或常驻回调 DLL 变更。

| 项目 | 本机核对值 | 对 0.79.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.79.0` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.79.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.79.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | 无 C++ 改动，与 `v0.79.0` 兼容 | 覆盖 Python 源码并重启 MCP 即可生效 |
| `protk.dat` 与注册路径 | 与上一版一致 | 直接沿用现有原生注册 |
