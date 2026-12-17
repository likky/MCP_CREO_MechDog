# 发布记录 v0.88.0

2026-12-17 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.87.1（`v0.87.1`，提交 `0dc10af4488263e6dfdf5dcaa4356e6324bf8ad1`）。

## 验收范围

基于 `main` 发布提交（见 `v0.88.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0。本版交付 7 项：[BUG-309](../work-items/BUG-309.md)、[BUG-310](../work-items/BUG-310.md)、[DEV-136](../work-items/DEV-136.md)、[DEV-137](../work-items/DEV-137.md)、[DEV-138](../work-items/DEV-138.md)、[DEV-139](../work-items/DEV-139.md)、[DEV-140](../work-items/DEV-140.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.88.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report <本轮回填路径>`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），DEV-130 解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 公开 MCP 黑盒实机 | Creo 10.0.0.0 上 `python -m tools.blackbox --all`（`run_id=5b0c68`，317.953s）**56/56 通过**，含 `s30`（`creo_execute_ir` 实机建模+重载 true，job `e168698b…`）与全部写场景 `saved_file_reloaded_and_verified=true` |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 风格 0 回归、离线验收 3/3 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：Creo 9 / 11 / 12.4 未在本机实机运行（DEV-140 起不再作为关闭/发版前置门槛，收到具体环境反馈再按新缺陷跟进）；C++ 原生执行器未改动未重编。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.88.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| [BUG-309](../work-items/BUG-309.md) | 已修复并实机验证 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | `CompiledIR.raw_operations` 修复 `creo_execute_ir` 二次校验拒绝；单测与 Creo 10 `s30` 实机通过。 |
| [BUG-310](../work-items/BUG-310.md) | 已修复并单测验证 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | `release_integrity` 豁免已核验发布交付 ID 事后归档时的冻结主台账字面差异；正反单测通过。 |
| [DEV-136](../work-items/DEV-136.md) | 已实现并实机验证 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | 公开 MCP stdio 黑盒回归代理 `tools/blackbox/` 基础设施与单测/打包集成落地。 |
| [DEV-137](../work-items/DEV-137.md) | 已实现并验证 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | 只读待验收分诊工具 `tools/triage_acceptance.py` 落地，并与黑盒报告联动产出候选清单。 |
| [DEV-138](../work-items/DEV-138.md) | 已完成归档 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | 完成首轮历史待验收条目收敛，为 DEV-140 轻量化改版奠定基线。 |
| [DEV-139](../work-items/DEV-139.md) | 已实现并实机验证 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | 扩充 Wave 2 32 个黑盒场景（`s25`–`s56`），Creo 10 全量 56/56 通过。 |
| [DEV-140](../work-items/DEV-140.md) | 已完成落地 | 0.88.0 | v0.88.0 | 已完成（0.88.0 交付） | 废止 WorkBuddy/多 Creo 门槛，建 9 域能力地图与轻量台账，裁剪 478 旧卡并瘦身发布门禁。 |

## 附件

- `MCP_CREO_MechDog-0.88.0-source.zip`
- `MCP_CREO_MechDog-0.88.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.88.0-seed-library.zip`
- `MCP_CREO_MechDog-0.88.0-seed-library.zip.sha256`

种子包 SHA256 为 `70a1d16872b19d0eb6f82eb2794f508253415c2a74425a1cbbc479ea7543f658`（种子库内容未变更，仅种子清单版本随 0.88.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.88.0)

## 相对上一正式包核对（上一版本：0.87.1）

| 项目 | 本机核对值 | 对 0.87.1 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.87.1 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.87.1 一致 | 无变化，直接复用 |
| callback DLL | 与 0.87.1 一致 | 无变化，直接复用 |
| worker EXE | 与 0.87.1 一致（未重编） | 无变化，直接复用 |
| `protk.dat` 与注册路径 | 与 0.87.1 一致 | 直接沿用 |
