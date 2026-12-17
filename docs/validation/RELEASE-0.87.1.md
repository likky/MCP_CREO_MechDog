# 发布记录 v0.87.1

2026-12-17 PATCH，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚。上一版本：0.87.0（`v0.87.0`，提交 `bd000f23adc2a1b6385f1c857b5f4dbc64d21fc7`）。

## 验收范围

基于 `main` 发布提交（见 `v0.87.1` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0。本版交付 1 张工作卡：[BUG-308](../work-items/BUG-308.md)。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.87.1`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report <本轮回填路径>`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），DEV-130 解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 生产代码 | 无变更（仅对 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 执行 Ruff 排序与格式化；工具面、原生二进制与模型语义同 `0.87.0`） |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 0 回归；`tools/dev_check.py --skip-unit` 风格 0 回归、离线验收 3/3 通过 |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：沿用 0.87.0（WorkBuddy 黑盒、Creo 9/12.4 对照、非轴对齐面 D1/D2 倒角方向、`aabb_overlaps` 身份装饰）。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.87.1.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 卡首页 | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- | --- |
| [BUG-308](../work-items/BUG-308.md) | 已有修复但待验收 | 0.87.1 | v0.87.1 | 已有修复但待验收 | 已有修复但待验收 | 实机测试脚本 Ruff 修复与本地全门禁通过；最终验收=v0.87.1 推送后 GitHub Actions `Development checks` 全绿。 |

## 附件

- `MCP_CREO_MechDog-0.87.1-source.zip`
- `MCP_CREO_MechDog-0.87.1-source.zip.sha256`
- `MCP_CREO_MechDog-0.87.1-seed-library.zip`
- `MCP_CREO_MechDog-0.87.1-seed-library.zip.sha256`

种子包 SHA256 为 `cbaa6b6130b4ffcac225714ee8fcb29a7e4c793805549e3979227d03d9b0bc7c`（种子库内容未变更，仅种子清单版本随 0.87.1 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.87.1)

## 相对上一正式包核对（上一版本：0.87.0）

| 项目 | 本机核对值 | 对 0.87.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.87.0 一致（`json.hpp` 与 `LICENSE.nlohmann-json`） | 无变化 |
| loader DLL | 与 0.87.0 一致 | 无变化，直接复用 |
| callback DLL | 与 0.87.0 一致 | 无变化，直接复用 |
| worker EXE | 与 0.87.0 一致（未重编） | 无变化，直接复用 |
| `protk.dat` 与注册路径 | 与 0.87.0 一致 | 直接沿用 |
