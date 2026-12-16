# 发布记录 v0.82.1

2026-12-16 PATCH，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.82.0（`v0.82.0`，提交 `9a24a5db7fd9599705736e11197396d8956019e3`）。

## 验收范围

基于 `main` 发布提交（见 `v0.82.1` 标签）。Windows x64 / Python 3.12.10。本版交付 2 张工作卡：[BUG-299](../work-items/BUG-299.md)、[DEV-126](../work-items/DEV-126.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.82.1`、`ruff check`/`ruff format --check` 与全量单元测试 `tools/test_unit.py`（报告绑定至 `tools/package.py` 校验通过）。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 本版不涉及 `native/` 与 C++ 变更，沿用 0.82.0 的 `creo_worker.exe` |
| Lint / 未格式化 | 改动 Python 文件 0 / 0；改动 C++ 文件 0 格式回归 |
| 台账、文档链接与发布记录门禁 | `consistent: true`，0 断链，0 问题 |
| Creo 10.0.0.0 原生实机（release 42） | 不适用（纯 Python compact 投影层修复与离线回归；真实 native 返回体逐字段实机对照保留为后续验收项） |
| 全量单元测试（`tools/test_unit.py`） | 全量单元测试通过（见 `tools/package.py` 绑定本轮报告，0 失败） |

未测范围：Creo 实机与真实 `native_result.json` 逐字段对照、Creo 9 / 11 / 12.4 实机（本机无对应 SDK）与本版 WorkBuddy 黑盒复测。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.82.1.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-299](../work-items/BUG-299.md) | 已有修复但待验收 | 0.82.1 | v0.82.1 | 已有修复但待验收 | 已有修复但待验收 | 离线全链路 compact 回归通过；未测实机 native 返回体逐字段对照。 |
| [DEV-126](../work-items/DEV-126.md) | 已有修复但待验收 | 0.82.1 | v0.82.1 | 已有修复但待验收 | 已有修复但待验收 | 离线契约与预算防线通过；未测实机 native 返回体逐字段对照。 |

## 附件

- `MCP_CREO_MechDog-0.82.1-source.zip`
- `MCP_CREO_MechDog-0.82.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.82.1-seed-library.zip`
- `MCP_CREO_MechDog-0.82.1-seed-library.zip.sha256`

种子包 SHA256 为 `5dfcc136f1238344f789da977a95fb81e1dc05f91efbc50ea9ef14e8630f8c2f`，12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.82.1)

## 相对上一正式包核对（上一版本：0.82.0）

上一正式源码包已按 v0.82.0 发布后核对记录验证。本版仅更新 Python 服务端投影白名单、离线测试与文档，`native/`、第三方头与许可及常驻回调 DLL 无变更。

| 项目 | 本机核对值 | 对 0.82.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | `json.hpp` 与 `LICENSE.nlohmann-json` 相对 `v0.82.0` 无变更 | 原文件随包分发 |
| loader DLL | 与 `v0.82.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| callback DLL | 与 `v0.82.0` 发布后核对记录一致 | 与上一版一致，直接复用 |
| worker EXE | 相对 `v0.82.0` 无 C++ 源码变更 | 沿用上一版编译产物，无需重编 |
| `protk.dat` 与注册路径 | 与上一版一致 | 直接沿用现有原生注册 |
