# 开发台账完成事项归档

本档案记录 `v0.87.1` 及之后已完成并合入发布的事项；`v0.87.0` 及更早历史（含 485 份旧工作卡与早期详细证据）永久保存在 Git 标签 `archive/pre-docs-cleanup-v0.96.1` 与 `archive/pre-feature-ledger-v0.87.1`。当前待办与排期统一查看[主台账](BACKLOG.md)。

## 已完成事项

| ID | 优先级 | 状态 | 目标版本 | 完成摘要与证据 |
| --- | --- | --- | --- | --- |
| BUG-330 | P0 | 已完成（0.96.1 交付） | 0.96.1 | `helical_sweep(constant_normal_follow_axis)` 多段接缝引入 `<=0.02 mm` 轴向微重叠并直出 `profile_frame_base_*`/`segment_overlap_mm`。 |
| FEAT-208 | P1 | 已完成（0.96.1 交付） | 0.96.1 | `creo_capabilities` 补齐 `revolve.axis`/`mirror.plane`/`datum_axis.references`/`helical_sweep.profile_frame` 最小合法 JSON 示例。 |
| FEAT-209 | P1 | 已完成（0.96.1 交付） | 0.96.1 | 更新 `creo-modeling` 手册至 `0.96.1`（截面基与微重叠、回转草图 `centerline`、`rotation_convention="column"`）。 |
| BUG-328 | P0 | 已完成（0.96.0 交付） | 0.96.0 | `expand_helical_sweep_ops` 提前至 `adapt_feature_mirrors` 之前，打通同计划 `mirror` 展开 `helical_sweep` 及其 `axis_pattern`。 |
| BUG-329 | P1 | 已完成（0.96.0 交付） | 0.96.0 | 首特征 `sweep(mode="add")` 后自动调用 `ProSolidBodyDelete` 清理模板残留 `without_material` 孤立空体。 |
| FEAT-205 | P0 | 已完成（0.96.0 交付） | 0.96.0 | `helical_sweep` 新增 `frame_mode="constant_normal_follow_axis"` 与 `twist_segments`（1..32）绕轴旋转扫掠。 |
| FEAT-206 | P1 | 已完成（0.96.0 交付） | 0.96.0 | `helical_sweep` 新增 `start_direction` 并在回执输出 `local_u_axis`/`local_v_axis`/`axis_unit`/`start_point_mm`/`end_point_mm`。 |
| FEAT-207 | P1 | 已完成（0.96.0 交付） | 0.96.0 | 更新 `creo-modeling` 手册至 `0.96.0`。 |
| BUG-326 | P1 | 已完成（0.95.0 交付） | 0.95.0 | `sweep_geometry.sample_points_world_mm` 补齐 `arc`/`spline`/`b_spline` 采样并补充 Front 平面螺旋扫掠示例。 |
| BUG-327 | P2 | 已完成（0.95.0 交付） | 0.95.0 | 草图退化微段自动清理容差提升至 `0.005 mm` 并统一 `schema.py`/`static_preflight.py` 预检路径。 |
| FEAT-199 | P0 | 已完成（0.95.0 交付） | 0.95.0 | 新增多会话 `session_groups` 分组、`Not Responding` 告警与 `close_unresponsive_sessions=true` 受控收敛。 |
| FEAT-200 | P0 | 已完成（0.95.0 交付） | 0.95.0 | `mirror` 跨计划/同计划完整输出 `expansion_map` 并在 compact 视图保留；`plan_mirror.py` 兼容归一化整圆阵列。 |
| FEAT-201 | P1 | 已完成（0.95.0 交付） | 0.95.0 | `creo_callback_status(enable_autostart=true)` 受控重发 `protk.dat`；`loft` 不可用拦截附结构化恢复指引。 |
| FEAT-202 | P1 | 已完成（0.95.0 交付） | 0.95.0 | `creo_capabilities(detail="full", section="operations_index")` 输出全部 `creo_execute_plan` 操作紧凑速查索引。 |
| FEAT-203 | P1 | 已完成（0.95.0 交付） | 0.95.0 | 新增 `model_replay.py` 与 `creo_execute_plan(replay_from_model_id=...)` 基于历史 job 链跨版本重建模型。 |
| FEAT-204 | P2 | 已完成（0.95.0 交付） | 0.95.0 | `creo_inspect_model` 新增 `cross_cad_surface_summary` 与 `surface_type_aliases` 跨 CAD 面型归并。 |
| BUG-323 | P1 | 已完成（0.94.0 交付） | 0.94.0 | 统一 `HelicalSweepOp` 与 `SweepOp` 参数 schema，透传 `constant_normal_direction`/`pivot_direction`/`profile_frame`。 |
| BUG-324 | P1 | 已完成（0.94.0 交付） | 0.94.0 | `feature_state(action="delete")` 默认 `clean_orphan_bodies=True` 自动清理 `without_material` 孤立空体。 |
| BUG-325 | P1 | 已完成（0.94.0 交付） | 0.94.0 | 修复 `creo_startup.py` 中 `force_new_session` 双进程识别与 `-36` 多会话恢复指引。 |
| FEAT-195 | P0 | 已完成（0.94.0 交付） | 0.94.0 | `mirror` 特征级镜像回放支持 `sweep` 与 `axis_pattern`（同计划与跨计划原生全打通）。 |
| FEAT-196 | P0 | 已完成（0.94.0 交付） | 0.94.0 | `sweep_geometry` 输出 `section_frame` 与 `profile_point_to_world_mapping` 样本 3D 世界坐标。 |
| FEAT-197 | P2 | 已完成（0.94.0 交付） | 0.94.0 | 草图 preflight 新增 `repair_degenerate_segments` 与近零长度退化段自动清理桥接。 |
| FEAT-198 | P2 | 已完成（0.94.0 交付） | 0.94.0 | `capabilities` 对 `usable_now=false` 能力族补充 `unusable_reason` 并同步 `creo-modeling` 至 `0.94.0`。 |
| BUG-321 | P1 | 已完成（0.93.0 交付） | 0.93.0 | 修复 `round_preview.h::detect_duplicate_circle_pairs` 未校验端点相连导致断开同圆弧段误报。 |
| BUG-322 | P1 | 已完成（0.93.0 交付） | 0.93.0 | `round_preview.h` 对凸圆弧 `size >= arc_radius_mm` 输出 `round_size_reaches_arc_radius` 预警。 |
| FEAT-193 | P1 | 已完成（0.93.0 交付） | 0.93.0 | `edge_filter` 新增 `convexity: "convex" | "concave"` 凹凸边过滤并支持切线/共面排除独立准入。 |
| FEAT-194 | P2 | 已完成（0.93.0 交付） | 0.93.0 | 更新 `creo-modeling` 手册至 `0.93.0`。 |
| BUG-317 | P1 | 已完成（0.92.0 交付） | 0.92.0 | 修复 `Arc` 二次校验误报与 `transform_entity_2d`/`reflect_entity_v` 圆弧角旋转缺陷。 |
| BUG-318 | P1 | 已完成（0.92.0 交付） | 0.92.0 | `point_on_face` 匹配失败输出最近 5 个候选平面摘要与外法向反号提示。 |
| BUG-319 | P1 | 已完成（0.92.0 交付） | 0.92.0 | `capability_pages._compact()` 将本会话已验证 family 提升为 `callable` 并新增 `submittable_family_count`。 |
| BUG-320 | P2 | 已完成（0.92.0 交付） | 0.92.0 | `creo_startup.status()` 在 `checking` 且底层已连通时返回 `admission_open=true`。 |
| FEAT-190 | P0 | 已完成（0.92.0 交付） | 0.92.0 | `sweep` 新增 `constant_normal_direction`，`helical_sweep` 新增 `frame_mode="constant_normal"` 与外部 `trajectory`。 |
| FEAT-191 | P2 | 已完成（0.92.0 交付） | 0.92.0 | `Rectangle` 兼容 `center+width+height`，`arc_reseat` 推荐 `three_points` 中点，`edge_filter` 输出 `merged_same_circle_count`。 |
| FEAT-192 | P1 | 已完成（0.92.0 交付） | 0.92.0 | `revolve` 持久化 `revolve_spec` 打通跨计划 `revolve` 原生镜像。 |
| BUG-313 | P0 | 已完成（0.91.0 交付） | 0.91.0 | `extrude(mode="cut")` 零去料诊断补齐 `feature_extent_mm`、`extrude_tree_readback` 与零面重叠告警。 |
| BUG-314 | P1 | 已完成（0.91.0 交付） | 0.91.0 | 修复 `round(dry_run=true)` >10 边截断、凹圆角 `+ΔV` 符号、同面圆弧误报与 `sequential` 去重对账。 |
| BUG-315 | P0 | 已完成（0.91.0 交付） | 0.91.0 | 修复 `chamfer` 内凹预检符号，新增环形台阶径向宽度警告与 `skip_failed` 跳过零匹配 `edge_filter`。 |
| BUG-316 | P2 | 已完成（0.91.0 交付） | 0.91.0 | 清理 `creo_capabilities` 类型 `repr` 泄露并修正 `server.py`/`JpegOptions`/`summary_job`。 |
| FEAT-187 | P2 | 已完成（0.91.0 交付） | 0.91.0 | `creo_inspect_model` 支持 `fields` 投影；`preview.h` 补齐 Creo 10 隐藏坐标系选项。 |
| FEAT-188 | P2 | 已完成（0.91.0 交付） | 0.91.0 | 更新 `creo-modeling` 至 `0.91.0`（修正 `visual_check.md` `view_matrix` 表与倒角/圆角策略）。 |
| FEAT-189 | P1 | 已完成（0.91.0 交付） | 0.91.0 | `chamfer(distance_angle)` 支持 `sequential`/`auto_planar_neighbor`；`edges` 统一输出 `type_name`/`midpoint_mm`。 |
| BUG-312 | P1 | 已完成（0.90.0 交付） | 0.90.0 | 修复 `assembly_pattern` SO(3) 旋转合成并支持 `full_circle`/`total_angle_deg`/`skip_instances`。 |
| FEAT-183 | P1 | 已完成（0.90.0 交付） | 0.90.0 | `AssemblyPose` 新增 `transform_13` 直传与 `CHIRAL_MIRROR_TRANSFORM` 手性诊断。 |
| FEAT-184 | P2 | 已完成（0.90.0 交付） | 0.90.0 | 新增 `arc_slot`、`extrude.start_offset`、`axis_pattern.full_circle` 与同计划 `revolve` 镜像。 |
| FEAT-185 | P2 | 已完成（0.90.0 交付） | 0.90.0 | `creo_inspect_model` 新增 `surface_type_summary` 按面型计数与面积求和。 |
| FEAT-186 | P2 | 已完成（0.90.0 交付） | 0.90.0 | 新增 3 篇配方并升级 `creo-modeling` 至 `0.90.0`。 |
| BUG-311 | P1 | 已完成（0.89.1 交付） | 0.89.1 | 修复 `FEAT-113` 查询索引基准单测确定性断言并纳入 `CLEAN_TREE_SMOKE_MODULES`。 |
| FEAT-113 | P3 | 已完成（0.89.0 交付） | 0.89.0 | 新增 `query_index.py` 增量侧车索引缓存加速 `list_jobs`/`list_models`。 |
| FEAT-137 | P2 | 已完成（0.89.0 交付） | 0.89.0 | `creo_capabilities(detail="full")` 游标支持 `"offset:limit"` 简写。 |
| FEAT-182 | P2 | 已完成（0.89.0 交付） | 0.89.0 | 扩充 5 篇机械零件族实战配方并建立 `visual_check.md` 视觉自检闭环。 |
| DEV-141 | P1 | 已完成（0.89.0 交付） | 0.89.0 | 新增 `flight_recorder.py`、统一 `ResultProjector` 与 `generic_dispatch.cpp` 静态分派注册表。 |
| DEV-140 | P1 | 已完成（0.88.0 交付） | 0.88.0 | 轻量化治理：废止 WorkBuddy/多 Creo 前置门槛，建立[功能能力地图](CAPABILITY_MATRIX.md)与四道核心安全门禁。 |
| DEV-139 | P1 | 已完成（0.88.0 交付） | 0.88.0 | 扩充公开 MCP 黑盒场景库至 56 场景（Creo 10 全量 56/56 通过）。 |
| BUG-309 | P1 | 已完成（0.88.0 交付） | 0.88.0 | 新增 `CompiledIR.raw_operations` 修复 `creo_execute_ir` 二次校验误拒。 |
| BUG-310 | P1 | 已完成（0.88.0 交付） | 0.88.0 | 修复已核验发布交付 ID 事后归档时的 `主台账` 单元格门禁误拒。 |
| DEV-136 | P1 | 已完成（0.88.0 交付） | 0.88.0 | 建立仅走公开 MCP stdio 协议的黑盒回归代理 `tools/blackbox/`。 |
| DEV-137 | P2 | 已完成（0.88.0 交付） | 0.88.0 | 新增只读待验收分诊工具 `tools/triage_acceptance.py`。 |
| DEV-138 | P2 | 已完成（0.88.0 交付） | 0.88.0 | 完成首轮历史待验收台账收敛。 |
| BUG-308 | P1 | 已完成（0.87.1 交付） | 0.87.1 | 修复 `v0.87.0` 新增实机脚本 Ruff 回归。 |
