# MCP_CREO_MechDog 0.76.0 发布说明

发布日期：2026-12-14（MINOR，公开工具 130 / 默认 compact 19，内置种子 12 枚）。上一版本：0.75.0（`v0.75.0`，提交 `fd60b52c80587b756cf94313684fad17d2664b2b`）。
交付条目：[FEAT-164](../work-items/FEAT-164.md)、[BUG-286](../work-items/BUG-286.md)

## 主要更新

### 1. 圆角/倒角多引用执行与上限建议（FEAT-164）
- **`chamfer` 对齐 `reference_mode`**：`ChamferOp` 与原生 `generic_round` 不再忽略 `chamfer` 的模式参数，`single_feature`（默认）与 `sequential`（逐引用建特征、任一失败整体回滚）与 `round` 共用同一套多引用路径，`batch` 作为 `single_feature` 别名。
- **同圆重复弧自动去重**：`round`/`chamfer` 对同一连续圆（含接缝拆分）上的重复弧段自动保留最小边 ID，并在回执 `deduplicated_same_circle_refs` 中列出被去重引用；被打断圆（存在断口）的多段弧保持不变以兼容 `circle_policy="all_arcs"`。显式 `deduplicate_same_circle=false` 仍保持严格拒绝。
- **`max_feasible_size_mm` 保守上限**：`radius_too_large` 失败与 `round(dry_run=true)` 预检在 `min_adjacent_edge_mm` 或相邻面有效宽度超限时输出 `limiting_geometry_mm` 与 `max_feasible_size_mm`，并在 `compact` 与结果限流字段中保留，避免盲试半径。

### 2. 阵列、布尔、回调与草图诊断补齐（BUG-286）
- **轴阵列种子指引**：`axis_pattern` 以独立圆角/倒角为 leader 时，`ProPatternCreate` 失败不再只回原始 `-25`，改为 `AXIS_PATTERN_UNSUPPORTED_LEADER`，说明 Creo TOOLKIT 不支持该种子并给出单次 `round`/`chamfer` + `edge_filter` 覆盖对称边的替代方案；`creo_capabilities` 同步说明。
- **`boolean_bodies(union)` 替代路线**：原生捕获建特征异常并附带 `method`/`target_ids`/`tool_ids`/`bodies_before`，`union` 明确提示优先用 `extrude`/`revolve` 的 `mode="add"` 自动并合，替代 `new_body=true + boolean_bodies(union)`。
- **服务源码漂移重启提示**：`BLEND_CALLBACK_SETUP_REQUIRED` 预检检测到运行进程源码已漂移时，显式提示先重启 MCP 服务并调用 `creo_callback_status`。
- **草图 `branched` 归因**：`profile_diagnostics` 区分零长度自环 `duplicate_vertex`、同端点重边 `duplicate_edge`，其余标注 `t_junction`，并附对应修复提示。
- **回转轴共线拆分拦截**：`revolve` 引用草图存在沿中心线共线拆分的相邻直线段时，提交前以 `REVOLVE_AXIS_COLLINEAR_SPLIT` 拦截并给出合并后的单线段起终点，替代无提示的 `unregenerated`。

### 3. 能力页与调用端 Skill（FEAT-164）
- `creo_capabilities(category="solid")` 暴露 `loft` 与 `sweep` 字段表。
- `.agents/skills/creo-modeling/` 同步本轮 11 件 24 实例实建经验与新能力，基线升级至 0.76.0。

## 验证摘要

- **离线门禁**：`tools/dev_check.py --work-item FEAT-164` 全量通过（代码风格 0 告警、离线 MCP 验收全绿、全部单元测试通过）。
- **Creo 10.0.0.0（release 42）实机验证**（工作卡记录，均 `saved_file_reloaded_and_verified=true` / 失败项 `rollback_succeeded=true`）：
  - 同圆双弧自动去重圆角：`[55, 56]` 自动保留 `55`、回执去重 `[56]`，`material_delta_mm3=-105.4612 mm³`，重载 `true`。
  - `chamfer(reference_mode="sequential")`：双直边顺序生成 `[78, 115]`，`material_delta_mm3=-120.0 mm³`，重载 `true`。
  - `dry_run` + `radius_too_large` 上限建议（job `01ae265c…`）：`limiting_geometry_mm=10.0`、`max_feasible_size_mm=9.5`，失败回滚 `true`。
  - `axis_pattern` 以圆角 `r_dedup_rim` 为种子：返回 `AXIS_PATTERN_UNSUPPORTED_LEADER`（指出 `-25` 并引导单次 `round + edge_filter`），`rollback_succeeded=true`。
