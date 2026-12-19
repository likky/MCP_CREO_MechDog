# 发布记录 v0.91.0

2026-12-19 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.90.0（`v0.90.0`，提交 `4a1cf1384f917e6ca797fe598981ebb104dbed97`）。

## 验收范围

基于 `main` 发布提交（见 `v0.91.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 7 项：`BUG-313`、`BUG-314`、`BUG-315`、`BUG-316`、`FEAT-187`、`FEAT-188`、`FEAT-189`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_release_records.py --version 0.91.0`、`tools/dev_check.py --skip-unit`（风格 + 离线验收）与全量单元测试 `tools/test_unit.py --report build/release-0.91.0/unit_report_0.91.0_r2.json`；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`bridge.py build`） | 重编 `build\creo_worker.exe`（14,444,032 bytes，SHA256 `8473983f36f4b8de77e50c292e69e86f80faea03e45d338554d44a31f3c20dca`）通过；`generic_round.cpp` 1,994 行、`geometry_selectors.cpp` 2,000 行、`generic_refs.cpp` 1,109 行、`generic_inspection.cpp` 1,805 行（均 `<= 2000`） |
| 风格与离线门禁 | `ruff check` / `ruff format --check` 与 `clang-format` 0 回归；`tools/dev_check.py --skip-unit` 通过（116 C++ + 927 Python 文件 0 违规，离线验收 3/3 通过） |
| 台账、文档链接与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_release_records` 0 问题 |
| 专项单测与黄金快照 | `test_v091_h845_feedback`、`test_bug313_bug314_feat187_v090_feedback`、`test_compact_tool_surface`（更新 2 项描述 hash）、`test_result_projection_golden`、`test_ir_contract_golden`、`test_feat113_query_index`、`test_capability_pages` 全部通过 |
| Creo 10 实机 `test_v091_h845_feedback_live.py` | 5/5 通过：① 台阶轴内凹倒角预检（job `8090a74f350044a7af8fd6bed8a58f4b`，model `ac7b9bdd984a4019b183b18dab54dda0`）：`approx_surface_width_mm=18.5`、`max_feasible_size_mm=17.57`、`estimated_material_delta_mm3=+20088.9142`、`kind=concave_chamfer_exceeds_step_width`（`severity=warning, advisory=false`）；② 六棱柱 6 边 `distance_angle` 倒角（job `6644b0104d2e4c4395bc26365ba947fb`，model `5fbe1e6e63824077b6c94e6089a5df4c`，`auto_planar_neighbor` + `sequential`）：`ΔV=-229.715389 mm³`（与解析误差 `0.000000 mm³`），`saved_file_reloaded_and_verified=true`；③ 零匹配 `edge_filter` + `skip_failed`（job `93ce259b309248b7bc8c0c591f102868`）：未回滚，返回 `degraded=true`、`degradation_reason=edge_filter_matched_zero_edges_skipped`、`skipped_reference_count=1`；④ `edges` 字段投影（36 条边）：每条仅含 `id/type_name/length_mm/midpoint_mm` 且均为可读字符串 `"line"`；⑤ Y-up 俯视图导出 `h845_main_asm`（job `48112fc7581e4a8c8a27fae37e9ab2a5`，`view_matrix=[[1,0,0],[0,0,1],[0,-1,0]]`）：`requested_view=custom_matrix`、`view_matrix_matches=true`、`summary_job` 直出 `preview_file`/`preview_status=written`，目视确认自 `+Y` 俯视上平台位于下平台之上 |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 全量 56 场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.91.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-313 | 已实现并经单测与离线验证 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | `extrude(mode="cut")` 零去料诊断补齐 `feature_extent_mm`、`extrude_tree_readback` 与重叠告警。 |
| BUG-314 | 已实现并经单测与实机验证 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | `round(dry_run=true)` 全边预检、凹凸 `+ΔV` 符号、同面圆弧区分、失败摘要补齐与 `sequential` 去重对账。 |
| BUG-315 | 已实现并经单测与 Creo 10 实机验证 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | `chamfer` 凹边 `+ΔV` 预检、环形台阶径向宽度 `radial_step_width_mm` 与超宽警告、倒角失败指引、`skip_failed` 跳过零匹配 `edge_filter`。 |
| BUG-316 | 已实现并经单测与 Creo 10 实机验证 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | 清理 `creo_capabilities` 类型泄露与截断、`instructions` 移除 `creo_check_update`、`JpegOptions` 省略默认 `view`、`summary_job` 输出 `preview_file`/`preview_status`。 |
| FEAT-187 | 已实现并经单测与 Creo 10 实机验证 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | `creo_inspect_model(detail="full", section=..., fields=[...])` 与 Creo 10 预览隐藏坐标系选项。 |
| FEAT-188 | 已实现并经文档/链接校验与目视核对 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | 升级 `creo-modeling` 至 `0.91.0`，修正 Y-up `view_matrix` 表、`revolve.direction` 手性及 H-845 实战教训。 |
| FEAT-189 | 已实现并经单测与 Creo 10 实机验证 | 0.91.0 | v0.91.0 | 已完成（0.91.0 交付） | `distance_angle` 逐边 `angle_reference` / `auto_planar_neighbor` 与 `edges` 统一 `type_name`/`midpoint_mm`。 |

## 附件

- `MCP_CREO_MechDog-0.91.0-source.zip`
- `MCP_CREO_MechDog-0.91.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.91.0-seed-library.zip`
- `MCP_CREO_MechDog-0.91.0-seed-library.zip.sha256`

种子包 SHA256 为 `0a5905fc138beac187136e2b8694a2e96ff919bb3819ce22b7d3fa1f94b8365f`（种子库内容未变更，仅种子清单版本随 0.91.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。发布后执行，当前未验证。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.91.0)

## 相对上一正式包核对（上一版本：0.90.0）

| 项目 | 本机核对值 | 对 0.90.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.90.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `8473983f36f4b8de77e50c292e69e86f80faea03e45d338554d44a31f3c20dca`（14,444,032 bytes，已重编） | **需重新运行 `bridge.py build` 并重启 MCP 服务** |
| `protk.dat` 与注册路径 | 与 0.90.0 一致 | 直接沿用 |
