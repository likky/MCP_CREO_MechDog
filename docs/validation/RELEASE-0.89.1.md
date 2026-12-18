# 发布记录 v0.89.1

2026-12-18 PATCH，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.89.0（`v0.89.0`，提交 `1de202e448ab4955d96f2879169b8880601635ed`）。

## 验收范围

基于 `main` 发布提交（见 `v0.89.1` 标签）。Windows x64 / Python 3.12.10。本版交付 1 项：`BUG-311`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.89.1`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report <本轮回填路径>`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生代码与公开 MCP 黑盒 | 无 C++ 原生源码或工具协议变更，沿用 `v0.89.0` `creo_worker.exe` 与 Creo 10.0.0.0 56/56 黑盒证据 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 风格 0 回归（116 C++ + 924 Python 文件 0 违规）、离线验收 3/3 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| `FEAT-113` 确定性单测与开关验证 | `tests.unit.test_feat113_query_index` 连续 6 轮全通过（5 tests OK）；`CREO_MCP_ENFORCE_PERF_BENCH=1` 与 `CREO_MCP_SKIP_PERF_BENCH=1` 均通过 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：本轮未改动原生 C++ 执行器与公开 MCP 协议，未连接本机 Creo 实机或重跑 `tools/blackbox`。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.89.1.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-311 | 已实现并全量离线单测验证 | 0.89.1 | v0.89.1 | 已完成（0.89.1 交付） | `test_feat113_query_index` 改为零读盘/索引解析计数确定性断言与环境变量开关；`query_index._scan_target_files` 延迟 `Path` 构造；纳入 `CLEAN_TREE_SMOKE_MODULES` 解压冒烟并同步开发/建模 skill。 |

## 附件

- `MCP_CREO_MechDog-0.89.1-source.zip`
- `MCP_CREO_MechDog-0.89.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.89.1-seed-library.zip`
- `MCP_CREO_MechDog-0.89.1-seed-library.zip.sha256`

种子包 SHA256 为 `858df3cab0532ec6f9045916297f06b577c3c234a77d023640775d598267beae`（种子库内容未变更，仅种子清单版本随 0.89.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.89.1)

## 相对上一正式包核对（上一版本：0.89.0）

| 项目 | 本机核对值 | 对 0.89.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.89.0 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.89.0 一致 | 无变化，直接复用 |
| callback DLL | 与 0.89.0 一致 | 无变化，直接复用 |
| worker EXE | 与 0.89.0 一致（未修改 C++，未重编） | 无变化，直接复用 |
| `protk.dat` 与注册路径 | 与 0.89.0 一致 | 直接沿用 |
