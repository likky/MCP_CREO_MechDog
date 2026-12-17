# 发布记录 v0.89.0

2026-12-17 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.88.0（`v0.88.0`，提交 `fcea8083281b861af1efcbee31c79b494e3a0841`）。

## 验收范围

基于 `main` 发布提交（见 `v0.89.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0 + MSVC x64。本版交付 4 项：`FEAT-113`、`FEAT-137`、`FEAT-182`、`DEV-141`（按 DEV-140 轻量规范不单建独立工作卡）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.89.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），DEV-130 解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生重编与公开 MCP 黑盒 | `bridge.py build` 编译生成 `creo_worker.exe`（SHA256 `CB67513C475C577688CB0185EF79D146686BEB523F62D006FF1A5DBE278EF7DA`）；Creo 10.0.0.0 上 `python -m tools.blackbox --all`（`run_id=c5dd1e`，`338.578s`）**56/56 通过**；真实 MCP stdio 验证 11 配方、`offset:limit` 分页与 `list_jobs`/`list_models` 一致性 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 风格 0 回归（C++ + Python 0 违规）、离线验收 3/3 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：Creo 9 / 11 / 12.4 未在本机实机运行（DEV-140 起按事件驱动跟进）；飞行记录器真实进程超时/daemon Named Pipe 路径已由离线单测充分验证，未在实机人为制造挂死。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.89.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| FEAT-113 | 已实现并单测/MCP端到端验证 | 0.89.0 | v0.89.0 | 已完成（0.89.0 交付） | `query_index.py` 增量索引缓存使 500 条目查询提速 4.2x–16.3x；MCP stdio 端到端通过。 |
| FEAT-137 | 已实现并单测/MCP端到端验证 | 0.89.0 | v0.89.0 | 已完成（0.89.0 交付） | `creo_capabilities` `cursor` 兼容 `offset:limit`；12 项单测与 MCP stdio 端到端通过。 |
| FEAT-182 | 已实现并校验 | 0.89.0 | v0.89.0 | 已完成（0.89.0 交付） | 5 篇零件族配方（`recipes/` + `templates/recipes/`）与 `visual_check.md` 视觉自检闭环。 |
| DEV-141 | 已实现并重编/黑盒实机验证 | 0.89.0 | v0.89.0 | 已完成（0.89.0 交付） | 飞行记录器、`ResultProjector` 与 `generic_dispatch.cpp` 静态注册表；已重编并通过 56/56 黑盒。 |

## 附件

- `MCP_CREO_MechDog-0.89.0-source.zip`
- `MCP_CREO_MechDog-0.89.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.89.0-seed-library.zip`
- `MCP_CREO_MechDog-0.89.0-seed-library.zip.sha256`

种子包 SHA256 为 `a32b6ca35e09449e895cc85586750480b05c1923fdeb903cfae7b9654b2fce66`（种子库内容未变更，仅种子清单版本随 0.89.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.89.0)

## 相对上一正式包核对（上一版本：0.88.0）

| 项目 | 本机核对值 | 对 0.88.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.88.0 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.88.0 一致 | 无变化，直接复用 |
| callback DLL | 与 0.88.0 一致 | 无变化，直接复用 |
| worker EXE | `native/generic_dispatch.cpp` 改用静态注册表后已重编（`SHA256: CB67513C475C577688CB0185EF79D146686BEB523F62D006FF1A5DBE278EF7DA`） | 源码升级用户需运行 `bridge.py build` 重编 |
| `protk.dat` 与注册路径 | 与 0.88.0 一致 | 直接沿用 |
