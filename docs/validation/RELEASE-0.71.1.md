# 发布记录 v0.71.1

2026-12-13 PATCH，公开工具 130（默认 `compact` 暴露 16），内置种子 12 枚。上一版本：0.71.0（`v0.71.0`，提交 `12b7886b22a86a62d9cf614c65c5eab8ad2b098f`）。

## 验收范围

基于 `codex/bug281-v0711-compact-inline-surfaces` 合入 `main` 后的工作树（发布提交见 `v0.71.1` 标签）。Windows x64 / Python 3.12.10 / Creo Parametric 10.0.0.0（release 42）。本版交付 1 张工作卡：[BUG-281](../work-items/BUG-281.md)。

## 验证

在冻结源码后运行 `tools/dev_check.py --skip-unit`、`tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.71.1` 与全量单元测试 `tools/test_unit.py`（作为单测证据绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| Lint / 未格式化 | 0 / 0（Python 868 文件 + C++ 113 文件零回归） |
| 离线验收（`test_update_check` / `test_model_reconciliation` / `test_mcp`） | 3 / 3 PASS（公开工具 130 / compact 16，Token 削减 91.81%） |
| 台账、文档链接与发布记录门禁 | `consistent: true`（439 唯一 ID，0 断链，0 问题） |
| Creo 10.0.0.0 原生实机（release 42） | 1.0 mm 薄板对边 R0.5+R0.5 满板厚圆角复测（job `ab6919bcd8a54e5f88b8f81dd8d9f5af`，`saved_file_reloaded_and_verified=true`）：`rnd_top` `evaluated_surface_count=2` / `created_surface_area_mm2=62.83185307`，`rnd_bot` `evaluated_surface_count=0` / `created_surface_area_mm2=null`（含合并说明，不再误报 `0.0`），`step_verifications` 带 `label` 准确区分 `ext`（6 面）→ `rnd_top`（8 面）→ 最终 `counts.surfaces=6` |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.71.1.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-281](../work-items/BUG-281.md) | 已有修复但待验收 | 0.71.1 | v0.71.1 | 已有修复但待验收 | 已有修复但待验收 | 单测 14/14、全量 `dev_check` 与 Creo 10 实机复测（重载 true）通过；待 Creo 9/12.4 与 WorkBuddy 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.71.1-source.zip`
- `MCP_CREO_MechDog-0.71.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.71.1-seed-library.zip`
- `MCP_CREO_MechDog-0.71.1-seed-library.zip.sha256`

种子包 SHA256 为 `6bdd575567e6fd64adb0c78e164425024ffd5e51e23e960d8b7fbbc608a4b28d`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后核对：四附件已于 2026-12-13 通过 `gh release download v0.71.1` 从远端 Release 逐个下载复核，`tools/check_release_assets.py --tag v0.71.1 --dir ... --body-file ...` 退出码 0，两个 sidecar 与 ZIP 摘要一致且 Release body 双摘要自证通过。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.71.1)

## 相对上一正式包核对（上一版本：0.71.0）

上一正式源码包已按 v0.71.0 发布后核对记录验证。本版更新了 `native/generic_round.cpp`、`native/generic_dispatch.cpp`、`native/generic_run.cpp`，第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.71.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.71.0` 无变更 | 原文件随包分发 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1` | 与上一版一致，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8` | 与上一版一致，直接复用 |
| worker EXE | `ffb39b08f4106fbf2405f7702f57962e862cd45f1cd41468778d03d95985fc1b` | 升级源码后需执行 `python bridge.py build` 重编执行器并重启 MCP |
| `protk.dat` 与注册路径 | 与上一版一致 | 覆盖源码并重编 worker 后直接沿用现有原生注册 |
