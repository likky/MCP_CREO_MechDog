# 发布记录 v0.100.0

2026-12-22 MINOR，公开工具 130（默认 `compact` 暴露 20），内置种子 12 枚，重编 `creo_worker.exe`。上一版本：0.99.0（`v0.99.0`，提交 `62a331685d3d6d227373c6afa4b84ff7ee7a9fdc`）。

## 验收范围

基于 `main` 发布提交（见 `v0.100.0` 标签）。Windows x64 / Python 3.12.10 / Creo 10.0.0.0（release 42）。本版交付 5 项：`BUG-333`、`BUG-334`、`BUG-335`、`FEAT-215`、`FEAT-216`（按 DEV-140 轻量规范在主台账与完成档案登记）。

## 验证

冻结源码后运行 `tools/check_backlog_counts.py`、`tools/check_doc_links.py`、`tools/check_doc_drift.py`、`tools/check_native_layout.py`、`tools/check_release_records.py --version 0.100.0`、`tools/dev_check.py`（风格基线 + 离线验收 + 全量单元测试）；打包绑定的全量单测报告在发布提交上生成，源码指纹由 `tools/package.py` 发布记录门禁逐字核对（BUG-144），`CLEAN_TREE_SMOKE_MODULES` 5 套件解压冒烟随包执行。

| 项目 | 结果 |
| --- | --- |
| 原生构建（`creo_worker.exe`） | 更新 `round_per_edge.h`、`generic_round.cpp`、`generic_solid.cpp`、`cut_diagnostics.h`、`stl_export_io.h`、`placement.cpp`、`geometry_selectors_filter.cpp`、`feature_state.cpp` 后重编 `creo_worker.exe` 成功（SHA256 `7b131ae2e3576ca630efcaea35aefc04ee60696c2cebbf914036262def5fd17b`，14,626,816 bytes）；`check_native_layout` 0 问题 |
| 风格与离线门禁 | `ruff check` / `ruff format --check` / `clang-format` 0 回归；`tools/dev_check.py` 通过 |
| 台账、文档链接、漂移与发布记录门禁 | `check_backlog_counts` / `check_doc_links` / `check_doc_drift` / `check_release_records` 0 问题 |
| Creo 10 实机回归（`test_v0100_drone_feedback_live.py`） | 3/3 通过：`BUG-333` + `FEAT-215`（正交 Ø40 圆柱 R80 凹圆角 `dry_run` 检出 `concave_overlap_risk=true` 与 12 条 `concave_fillet_overlap_risk` 告警，`edge_filter_matches` 返回 `effective_length_window_mm=[19.95, 200.05]` 与 `matched_length_range_mm=[38.202, 38.202]`）；`BUG-334`（圆周 4×90° `job_id=4aa95097353f45319033c948132f299b` 实测 `8000.000 mm³`、线性 3×25 mm `job_id=8187a0d95a2844569fa459ee65eadf79` 实测 `3000.000 mm³`，均无面数翻倍且 `saved_file_reloaded_and_verified=true`）；`BUG-335`（2.54 mm 厚板 R1.26 未误报 `degenerate_full_round`、R1.27 准确告警、`full_round` 边对 `job_id=63e235a8620b4a77a8ec2cb836a3ffe9` 一次成功 `2018.154755 mm³` 解析零误差，`saved_file_reloaded_and_verified=true`） |
| 全量单元测试（`tools/test_unit.py`） | 全量单测通过（报告绑定至 `tools/package.py` 校验通过，0 失败） |

未测范围：未重跑 `tools/blackbox` 其余场景与 Creo 9/12.4 实机对照。

## 逐 ID 状态核对

[主台账](../BACKLOG.md) · [开发入口](../DEVELOPMENT.md) · [版本说明](../release-notes/RELEASE_NOTES_0.100.0.md)

| ID | 技术状态 | 交付版本 | 实际 Release | 主台账 | 差异说明 |
| --- | --- | --- | --- | --- | --- |
| BUG-333 | 已实现并经单元测试与 Creo 10 实机验证 | 0.100.0 | v0.100.0 | 已完成（0.100.0 交付） | `round dry_run` 新增 `concave_fillet_overlap_risk` / `precheck.concave_overlap_risk`，圆角落地增加质量属性与面求值校验，切槽区分质量查询失败与几何退化，STL 断链报错附带 `open_boundary_edges` 与 `anchor_mm`。 |
| BUG-334 | 已实现并经单元测试与 Creo 10 实机验证 | 0.100.0 | v0.100.0 | 已完成（0.100.0 交付） | `body_pattern` 通过 `surface_snapshot_group` 一次性快照原实体面列表，消除 `flex_move` 多实例指数翻倍导致的 `unregenerated`；极复杂实体失败时给出 `axis_pattern`/`linear_pattern` 建议。 |
| BUG-335 | 已实现并经单元测试与 Creo 10 实机验证 | 0.100.0 | v0.100.0 | 已完成（0.100.0 交付） | 收紧 `find_all_degenerate_full_round_pairs` 间隙判据至 `5 µm` 消除 2.54 厚板 R1.26 误报，保持 R1.27 准确告警并置顶开放端面 `full_round` 边对指引。 |
| FEAT-215 | 已实现并经单元测试与 Creo 10 实机验证 | 0.100.0 | v0.100.0 | 已完成（0.100.0 交付） | `edge_filter_matches` 新增 `tolerance_mm`/`effective_length_window_mm`/`matched_length_range_mm` 及相切链总数说明；`creo_erase_session_models`/`feature_state` 补齐报错最小示例与一键复制提示；`creo_capabilities` 支持关键字分页与精确 op 名优先。 |
| FEAT-216 | 已实现并经单元测试与文档门禁验证 | 0.100.0 | v0.100.0 | 已完成（0.100.0 交付） | 同步 `creo-modeling` 手册至 `0.100.0`，补齐大半径凹圆角退化、`transform_13` 行向量约定、无图 `component_bounds` 闭环、`body_pattern` 与 `edge_filter` 长度容差规则。 |

## 附件

- `MCP_CREO_MechDog-0.100.0-source.zip`
- `MCP_CREO_MechDog-0.100.0-source.zip.sha256`
- `MCP_CREO_MechDog-0.100.0-seed-library.zip`
- `MCP_CREO_MechDog-0.100.0-seed-library.zip.sha256`

种子包 SHA256 为 `f3b7c30a02b0e5be9466f6b598080b3e6039a712b1184fefaed5d463bf5dea22`（种子库内容未变更，仅种子清单版本随 0.100.0 对齐），12 枚种子共 30 个文件，两次独立构包一致。源码包与种子包的摘要分别位于同名 sidecar。已通过 `tools/check_release_assets.py --tag v0.100.0` 远端逐个下载核对并自证通过（详见 `docs/development/RELEASE-POSTCHECK-2026-11-07.md`）。[GitHub Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.100.0)

## 相对上一正式包核对（上一版本：0.99.0）

| 项目 | 本机核对值 | 对 0.99.0 用户的影响 |
| --- | --- | --- |
| 第三方头与许可 | 与 0.99.0 一致（`native/third_party` 无变更） | 无变化 |
| loader DLL | `831c0fd54584adaa60e443cb4a7983ea7c07bac5861a9478d2ae0303d7fa40a1`（3,267,584 bytes） | 无变化，直接复用 |
| callback DLL | `c59d191fa82cebdfcd8ee4600c66bad5b9a21574f1430a2f1cea3415e898b9e8`（453,632 bytes） | 无变化，直接复用 |
| worker EXE | `7b131ae2e3576ca630efcaea35aefc04ee60696c2cebbf914036262def5fd17b`（14,626,816 bytes，更新 `round_per_edge.h`/`generic_round.cpp`/`generic_solid.cpp`/`cut_diagnostics.h`/`stl_export_io.h`/`placement.cpp`/`geometry_selectors_filter.cpp`/`feature_state.cpp` 重编） | 升级后重启 MCP 服务并允许首次重编 `creo_worker.exe` |
| `protk.dat` 与注册路径 | 与 0.99.0 一致 | 直接沿用 |
