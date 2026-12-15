# 读 job 结果

基线 0.80.0（含 BUG-293）。字段以 `creo_get_job` schema 为准。

## 读法选择

| 目的 | 调用 |
|---|---|
| 等结果 | `detail="poll"`，`sections=["inspection_summary"]`，`wait_seconds=60`（长轮询，不占通道） |
| 只要体积/包络/保存校验 | `detail="summary"` |
| 看各 op 的结果（ΔV、方向、圆角落地数） | `detail="compact"`，`sections=["operations"]`；也可点名单个块，如 `"extrude_depth"`、`"profile"`、`"parameters"` |
| 逐条完整记录 | `detail="full"`，`section="operations_result"`，配 `limit`/`cursor` 翻页 |
| 装配逐组件包围盒/圆柱轴 | `creo_inspect_model(detail="full", section="component_bounds"\|"component_cylindrical_axes")` 读顶层 `data.<section>`（带 `label`/`source_model_id`/`feature_id`/`bounding_box_mm`），或 `creo_get_job(detail="compact", sections=["component_bounds"])` |

- `sections` 只配 compact/poll；`section`/`cursor` 只配 full。写错块名会被拒并列出全部可用名。
- compact 有 32 KiB 预算，可能出现 `detail_truncated: true`（**0.70.0 起**同时输出 `truncated_fields` 与 `truncation_warning`）；**此时 `operations_status_counts` 仍在，别误当完整回执**。**BUG-293 起**即使触发 32 KiB 裁剪，仍保底保留 `round/chamfer` 的 `precheck` 摘要（`non_tangent_edge_count`/`tangent_edge_count`/`estimated_material_delta_mm3`/`half_thickness_warning`）、`edge_filter_matches[].matched_count`、`degenerate_full_round`、`sketch` 的 `section_area_agreement` 与切料 `material_removed_mm3`/`cut_interval_mm`。

## 每次必看字段

- 每个 op：`execution_status` / `effect_status`、`material_delta_mm3`（或 `material_removed_mm3`）
- 圆角：`degraded`、`skipped_reference_count`、`failed_references`、`reference_application.applied_set_count`
- 整体：`revision`、`saved_file_reloaded_and_verified`

## 单条记录超预算

- **0.70.0 起**：单条 op 记录超 32 KiB 预算时不再抛错，而是返回保留标量的超限摘要并附 `drill_down`；直接用 `detail="full", section="operations_result[i]"`（或 `operations_result_entries` / `operations_input[i]`）按字段子树分页读完，无需读盘旁路。
- **0.69.0**：`full` 仅按记录条数分页，单条超预算会报 `Single operations_result record exceeds the response budget`；先用 compact 加更窄 `sections`，仍不行再读 `jobs/<job_id>/native_result.json` 并注明“旁路读盘”。**不要每个作业重写解析脚本**。

## 其他

- **`step_verifications`（0.72.0 起已修复）**：包含 `0..N-1` 全部算子的逐步核查记录（早期 0.70/0.71 版本曾少最后一条，0.72.0 起已补齐）。
- **`counts.surfaces`**：反映圆角/切口落盘后的真实拓扑面数（例如 1.0 mm 薄板上下两侧做 R0.5+R0.5 满板厚圆角时，中间 9 个竖直侧壁会被完全吃掉，29 − 9 = 20 即为正确面数，并非缓存未刷新）。拓扑 id 在特征改动后仍可能重编号，**不要跨作业复用旧 id**（或改用 `edge_filter.on_face: {kind:"plane", normal, offset}` 几何定位）。
- 失败或残留的会话模型：同名重建直接传 `replace_if_exists=true`（`creo_execute_plan` 与 `creo_new_loft_part` 均支持）；需要手动清理 Creo 会话残留时，`compact` 工具集已暴露 `creo_erase_session_models`（FEAT-166 起，20 工具）；模型台账隐藏可用 `creo_set_model_archived(model_id, archived=True)`。
- `jobs/` 下按 `<run_id>/` 分目录并记录 manifest（第几次尝试、为什么、结果），重试时不易拿错文件。
