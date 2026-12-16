# 发布记录 v0.83.0

2026-12-16 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.82.1（`v0.82.1`，提交 `8dd97ea120aff409fa8283184ae48169b73f53df`）。

## 验收范围

基于 `main` 发布提交（见 `v0.83.0` 标签）。Windows x64 / Python 3.12.10。本版交付 2 张工作卡：[DEV-127](../work-items/DEV-127.md)、[FEAT-175](../work-items/FEAT-175.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.83.0`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 本版不涉及 `native/` 与 C++ 变更，沿用 0.82.0 的 `creo_worker.exe` |
| Lint / 未格式化 | 新增/修改 13 个 Python 文件 `ruff check` 与 `ruff format --check` 全部通过 |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| 离线 MCP 契约与独立脚本 | `test_mcp.py --offline`（130 工具 / 契约一致）、`test_update_check.py --network-failure`、`test_model_reconciliation.py --offline` 退出码 0 |
| 全量单元测试（`tools/test_unit.py`） | 全量单元测试通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 10 / 12.4 / 9 实机大截面放样与 ≥20 组件装配 compact 回执、真实 native 返回体逐字段对照与本版 WorkBuddy 黑盒验收。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.83.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [DEV-127](../work-items/DEV-127.md) | 已有修复但待验收 | 0.83.0 | v0.83.0 | 已有修复但待验收 | 已有修复但待验收 | 离线分级降级与模型摘要预算门禁通过；未测实机大放样/大装配 compact 回执与 WorkBuddy 黑盒。 |
| [FEAT-175](../work-items/FEAT-175.md) | 已有修复但待验收 | 0.83.0 | v0.83.0 | 已有修复但待验收 | 已有修复但待验收 | compact schema 23,368 字节与关键词路由离线门禁通过；未测 WorkBuddy 黑盒按需检索建模。 |

## 附件

- `MCP_CREO_MechDog-0.83.0-source.zip`
- `MCP_CREO_MechDog-0.83.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.83.0-seed-library.zip`
- `MCP_CREO_MechDog-0.83.0-seed-library.zip.sha256`

种子包 SHA256 为 `02b9bb9a74280b7a1bd45219367cb399ee24793a8030b07d0f054137d56e1f1d`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.83.0)

## 相对上一正式包核对（上一版本：0.82.1）

上一正式源码包已按 v0.82.1 发布后核对记录验证。本版仅更新 Python 服务端 compact 投影/字段分级、工具 schema 瘦身、离线测试与文档，`native/`、第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.82.1 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.82.1` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.82.1` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.82.1` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | 相对 `v0.82.1` 无 C++ 源码变更 | 沿用上一版编译产物，无需重编 |
| `protk.dat` 与注册路径 | 与上一版一致 | 直接沿用现有原生注册 |
