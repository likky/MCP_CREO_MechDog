# 开发台账完成事项归档

归档建立：2026-10-15；最近追加：2026-12-17（[DEV-140](work-items/DEV-140.md) 轻量化治理，废止 WorkBuddy/多版本对照门槛并按功能域重构，历史版本卡与 0.87.0 及更早记录均完整保留于 rchive/pre-feature-ledger-v0.87.1）；2026-12-17（[DEV-138](work-items/DEV-138.md) 批量台账收敛，按发布记录与工作卡移入 BUG-308、DEV-130、BUG-301、DEV-129、DEV-117、BUG-243、DEV-120）；2026-11-29（DEV-114 按台账规则由主台账移入本档案：卡尾“剩余无”、两次绿色托管 CI 已回填、无保留范围）；2026-11-26 登记：DEV-103 随 0.46.1 完成交付（文档目录治理与历史归档，纯文档整理，无剩余范围与未测项；随 v0.46.1 合入发布），按台账规则由主台账移入本档案。2026-10-28 登记：DEV-049 随 0.7.2 完成交付（0.6.1 两份反馈后续 PATCH，T00—T08；标签 `v0.7.2`，四附件，发布验收记录见 Git 历史），按台账规则由主台账移入本档案，未测范围原样保留。2026-10-28 登记：DEV-048 随 0.7.1 完成交付（0.6.0 四份反馈，T00—T05；main `ffa0a43`，附注标签 `v0.7.1`，四附件），按台账规则由主台账移入本档案，未测范围原样保留。2026-10-27 登记：DEV-047 随 0.7.0 完成交付（0.5.2 三份反馈完整交付，T00—T13；main `2a78358`，附注标签 `v0.7.0`，四附件与 Release 核对一致），按台账规则由主台账移入本档案。2026-10-26 登记：0.6.0 第二批交付（第二批可靠装配重建管线，FEAT-012/BUG-045 矩阵子项、FEAT-048 按路径/批量收养、FEAT-008 第二批配套，开发者实机已通过，WorkBuddy 黑盒经用户决定取消、未执行不记通过）。本轮各卡均有剩余开放范围（FEAT-012 源件更新/嵌套、FEAT-008 首批三项、FEAT-048 准入分支泛化、DEV-046 第三批），无整卡完成，不移动任何行；本批交付状态见[主台账](BACKLOG.md)与 release-notes/RELEASE_NOTES_0.6.0.md。当前排期与状态统一查看[主台账](BACKLOG.md)；本文件保留完成摘要、证据与历史来源，不承担当前排期。后续完成事项追加到本文件，主台账移除对应行。

## 已完成事项

以下保留原验收范围与目标版本，不因当前源码版本变化而改写历史受测身份。2026-10-15 用户取消全项目 Creo 10 独立验收门槛，历史交接/复测安排不再作为当前要求；朋友反馈具体问题后再跟进。BUG-022 按已有本机证据完成并归档；DEV-015 的历史主干集成已核实，公开交付由 DEV-025 / v0.3.2 累计承接。BUG-038/042/043/044 于 2026-10-16 按用户决定采信 0.3.2 外部报告转已完成，均标注"本仓库无对应提交可核实、本机复现失败须重开"，不代表本机复验通过。

| ID | 优先级 | 状态 | 目标版本 | 完成摘要与证据 |
| --- | --- | --- | --- | --- |
| BUG-330 | P0 | 已完成（0.96.1 交付） | 0.96.1 | `sketch_primitives.py` 对 `constant_normal_follow_axis` 实体/切除多段内部接缝（`c > 0`）自动引入 `<=0.02 mm` 轴向微小重叠以消除共面布尔再生失败（首尾端面零超界），并在 `helical_sweep` 回执直出 `profile_frame_base_u_axis`/`profile_frame_base_v_axis`/`profile_frame_source`/`segment_overlap_mm`；单测与 Creo 10 实机 `test_bug330_helical_profile_frame_live.py`（6 段显式 `profile_frame` + 10× 阵列 + XY 镜像）通过。 |
| FEAT-208 | P1 | 已完成（0.96.1 交付） | 0.96.1 | 在 `schemas/solid.py`、`schemas/pattern.py`、`schemas/datum_shell.py` 补齐 `revolve.axis`、`mirror.plane`、`datum_axis.references`、`helical_sweep.profile_frame` 的精炼合法 JSON 示例（≤135 字符，compact 截断下完整可见）；单测通过。 |
| FEAT-209 | P1 | 已完成（0.96.1 交付） | 0.96.1 | 更新 `.agents/skills/creo-modeling/` 至 `0.96.1` 基线，在 `sweep.md`/`sketch.md`/`assembly.md`/`lessons.md` 补齐 `constant_normal_follow_axis` 截面基与内部微重叠、回转草图首选 `centerline` 及 `P_root = A·P_local + T` 对应 `rotation_convention="column"` 规则；单测通过。 |
| BUG-328 | P0 | 已完成（0.96.0 交付） | 0.96.0 | 在 `generic_bridge.py` 中将 `expand_helical_sweep_ops` 提前至 `adapt_feature_mirrors` 之前并自动重写多段 `axis_pattern`/`mirror` 引用，打通同计划 `mirror` 展开 `helical_sweep` 及其 `axis_pattern`，并更新 `plan_mirror.py` 过期报错文案；单测与 Creo 10 实机 `test_v096_rover_feedback_live.py` 通过。 |
| BUG-329 | P1 | 已完成（0.96.0 交付） | 0.96.0 | `native/mirror_draft_sweep.cpp` 在 `sweep(mode="add", new_body=false)` 后自动调用 `ProSolidBodyDelete` 清理模板残留的 `without_material` 孤立默认空体；Creo 10 实机首特征 90° 弯头扫掠 `bodies=1, without_material=0` 通过。 |
| FEAT-205 | P0 | 已完成（0.96.0 交付） | 0.96.0 | `helical_sweep` 新增 `frame_mode="constant_normal_follow_axis"` 与 `twist_segments`（1..32），按各段中点角绕轴旋转 `profile_frame`，端面保持平齐且将轮胎 45° 花纹径向外飘由 +0.94 mm 降至 +0.17 mm，自动兼容 `axis_pattern` 与 `mirror`；单测与 Creo 10 实机通过。 |
| FEAT-206 | P1 | 已完成（0.96.0 交付） | 0.96.0 | `helical_sweep` 新增可选 `start_direction` 钉死 0° 基准，并在回执显式输出 `local_u_axis`/`local_v_axis`/`axis_unit`/`start_point_mm`/`end_point_mm`；单测与 Creo 10 实机通过。 |
| FEAT-207 | P1 | 已完成（0.96.0 交付） | 0.96.0 | 更新 `.agents/skills/creo-modeling/` 至 `0.96.0` 基线，补充 `revolve` 浅弧优先 `centerline`、`mirror` 支持 `helical_sweep` 阵列与 `constant_normal_follow_axis`/`start_direction` 规则；单测通过。 |
| BUG-326 | P1 | 已完成（0.95.0 交付） | 0.95.0 | `native/mirror_draft_sweep.cpp` 中 `sweep_geometry.profile_point_to_world_mapping.sample_points_world_mm` 补齐对 `arc`/`spline`/`b_spline` 顶点世界坐标采样，并在 `helical_spring_and_fastener.md` 补充 Front 平面截面螺旋扫掠官方示例；单测与 Creo 10 实机 `test_v095_acceptance_live.py` 通过。 |
| BUG-327 | P2 | 已完成（0.95.0 交付） | 0.95.0 | 将草图退化微段默认自动清理容差提升至 `0.005 mm`（保留 `endpoint_policy="reject"` 拒绝语义），扩展 `_repair_degenerate_segments` 桥接 `polyline`/`spline`/`b_spline` 端点，并统一 `schema.py`/`static_preflight.py` 预检路径；单测与 Creo 10 实机 3 μm 微段草图通过。 |
| FEAT-199 | P0 | 已完成（0.95.0 交付） | 0.95.0 | `session_candidates` 新增 `session_groups`（`parametric.exe`+`xtop.exe` 配对）与 `Not Responding` 告警；`creo_startup_status` 新增受控参数 `close_unresponsive_sessions=true`（须配 `retry=true`）仅终止可见窗口无响应会话组并重连；单测与 Creo 10 实机通过。 |
| FEAT-200 | P0 | 已完成（0.95.0 交付） | 0.95.0 | `mirror` 跨计划原生（`native/mirror_draft_sweep.cpp`）与同计划展开（`results/annotations.py`）回执完整输出 `expansion_map` 并在 compact 视图保留；`plan_mirror.py` 兼容归一化后的 `increment_deg` 整圆阵列；单测与 Creo 10 实机通过。 |
| FEAT-201 | P1 | 已完成（0.95.0 交付） | 0.95.0 | `creo_callback_status(enable_autostart=true)` 受控写入 `config.json` 并重发 `protk.dat`（`delay_start false`）；`loft`/`surface_loft` 未加载拦截附完整原因、恢复步骤与免回调替代路线；单测通过。 |
| FEAT-202 | P1 | 已完成（0.95.0 交付） | 0.95.0 | `creo_capabilities` 新增 `detail="full", section="operations_index"`，动态输出全部 `creo_execute_plan` 操作的紧凑速查索引（必填/可选字段与最小示例）；单测通过。 |
| FEAT-203 | P1 | 已完成（0.95.0 交付） | 0.95.0 | 新增 `model_replay.py` 与 `creo_execute_plan(replay_from_model_id=...)`，沿 `last_job` 链确定性提取历史成功建模计划重建新模型并输出体积/面积差值；单测与 Creo 10 实机（`diff=0.000000 mm³`）通过。 |
| FEAT-204 | P2 | 已完成（0.95.0 交付） | 0.95.0 | `creo_inspect_model` 新增 `cross_cad_surface_summary` 与 `surface_type_aliases`，将 Creo `tabulated_cylinder`/`fillet`/`b_spline` 等面型映射归并至跨 CAD/SolidWorks `bspline` 类别；单测与 Creo 10 实机通过。 |
| BUG-323 | P1 | 已完成（0.94.0 交付） | 0.94.0 | 统一 `HelicalSweepOp` 与 `SweepOp` 参数 schema，接受 `constant_normal_direction`、`pivot_direction`、`profile_frame`（含互斥校验）并在 `expand_helical_sweep` 透传；单测与 Creo 10 实机 `test_v094_rover_p17_live.py` 通过。 |
| BUG-324 | P1 | 已完成（0.94.0 交付） | 0.94.0 | `feature_state(action="delete")` 新增 `clean_orphan_bodies: bool = True`，删除特征并再生后自动调用 `ProSolidBodyDelete` 清理 `without_material` 孤立空体；Creo 10 实机 3 轮删特征重建 `cleaned_counts_per_cycle=[1,1,1]`、最终保持 2 体通过。 |
| BUG-325 | P1 | 已完成（0.94.0 交付） | 0.94.0 | 修复 `creo_startup.py` 中 `force_new_session` 在 Windows 双进程（`parametric`+`xtop`）下丢失 `launched_process` 并补齐 `-36` 多会话恢复指引；单测通过。 |
| FEAT-195 | P0 | 已完成（0.94.0 交付） | 0.94.0 | `mirror` 特征级镜像回放扩展支持 `sweep`（`curve_from_points`/草图轨迹）与 `axis_pattern`（递归镜像源特征 + 反射轴/手性），同计划（`plan_mirror.py`）与跨计划原生（`mirror_draft_sweep.cpp`/`spatial_curve.cpp`/`placement.cpp`）全打通；Creo 10 实机 P17 `n13` 跨计划直接镜像 `n12` 及同计划镜像全部通过。 |
| FEAT-196 | P0 | 已完成（0.94.0 交付） | 0.94.0 | `sweep_geometry` 新增 `section_frame.origin_mm`/`u_world`/`v_world`/`normal_world` 与 `profile_point_to_world_mapping`（含公式、平行平移说明与样本 3D 世界坐标 `sample_points_world_mm`）；Creo 10 实机 P17 样本点与 TXT n10 精确吻合。 |
| FEAT-197 | P2 | 已完成（0.94.0 交付） | 0.94.0 | 草图 preflight（`endpoint_welding.py`/`static_preflight.py`/`schemas/sketch.py`）新增 `repair_degenerate_segments` 与默认微段自动清理桥接，直接通过 TXT P17 `n5` 的 `0.000175 mm` 退化段 `l7`；单测与 Creo 10 实机通过。 |
| FEAT-198 | P2 | 已完成（0.94.0 交付） | 0.94.0 | `capabilities._attach_usable_now` 对 `usable_now=false` 能力族补充 `unusable_reason`，并同步更新 `.agents/skills/creo-modeling/` 至 `0.94.0`；单测与文档门禁通过。 |
| BUG-321 | P1 | 已完成（0.93.0 交付） | 0.93.0 | 修复 `native/round_preview.h::detect_duplicate_circle_pairs` 未校验端点相连（`arcs_share_endpoint`）导致断开同圆弧段在 `dry_run` 中被误报为 `duplicate_circle_pairs` 的缺陷；单测与 Creo 10 实机 `test_v093_round_edgefilter_live.py`（job `dd128b4f…`）通过。 |
| BUG-322 | P1 | 已完成（0.93.0 交付） | 0.93.0 | `native/round_preview.h` 在 `classify_edge_convexity` 标注圆弧半径 `arc_radius_mm`，`collect_feasibility_warnings` 对凸圆弧 `size >= arc_radius_mm` 发出 `round_size_reaches_arc_radius` 警告与 `max_feasible_size_mm`；单测与 Creo 10 实机（job `56f5180d…`，4/4 告警）通过。 |
| FEAT-193 | P1 | 已完成（0.93.0 交付） | 0.93.0 | `edge_filter` 新增 `convexity: "convex" | "concave"` 凹凸边过滤（`native/edge_dihedral.h` + `geometry_selectors.py`/`cpp` + `results/limits.py`），并允许 `exclude_tangent_edges=true`/`exclude_coplanar_edges=true` 单独作为合法过滤条件；单测与 Creo 10 实机（jobs `d7cfe651…`、`6d4d60e3…`）通过。 |
| FEAT-194 | P2 | 已完成（0.93.0 交付） | 0.93.0 | 更新 `.agents/skills/creo-modeling/` 至 `0.93.0`：补注 `compact` 模式下 `check_interference` 走 `creo_execute_plan`、`revolve.axis` `sketch_points` 的 `start_mm`/`end_mm` 字段名、`edge_filter.convexity`/`round_size_reaches_arc_radius`/`duplicate_circle_pairs` 核对及低版本服务降级提示。 |
| BUG-317 | P1 | 已完成（0.92.0 交付） | 0.92.0 | 修复 `Arc` 在 `sweep`/`helical_sweep` 转发至 `SketchOp` 时的 Pydantic 二次校验互斥误报（`PrivateAttr _span_normalized`），并修复 `native/mirror_draft_sweep.cpp` 中 `transform_entity_2d`/`reflect_entity_v` 漏旋转 `start_angle`/`end_angle` 与 `det < 0` 双重翻转补弧缺陷；单测与 Creo 10 实机 `test_v092_rover_gearpump_feedback_live.py` 通过。 |
| BUG-318 | P1 | 已完成（0.92.0 交付） | 0.92.0 | `native/generic_refs.cpp` 的 `point_on_face` 匹配失败时输出最近 5 个候选平面摘要并在外法向反号（`dot <= -0.99`）时明确提示 `OPPOSITE outward normal`；Creo 10 实机通过。 |
| BUG-319 | P1 | 已完成（0.92.0 交付） | 0.92.0 | `capability_pages._compact()` 将本会话已验证 family 提升为 `callable` 并计入 `callable_family_count`，新增 `submittable_family_count` 消除 `callable_family_count=0` 误导；单测通过。 |
| BUG-320 | P2 | 已完成（0.92.0 交付） | 0.92.0 | `creo_startup.status()` 在 `checking` 且底层 Toolkit 已连通时返回 `admission_open=true`、`recommended_action="proceed_or_wait"` 与 `estimated_remaining_seconds`；单测通过。 |
| FEAT-190 | P0 | 已完成（0.92.0 交付） | 0.92.0 | `sweep` 新增 `constant_normal_direction`（Creo `PRO_FRAME_CONST_Z_DIR`），`helical_sweep` 新增 `frame_mode="constant_normal"` 与外部 `trajectory` 直通，增强 `profile_frame_alignment` 不共面提示并更新配方与手册；Creo 10 实机 `section_normal=[0,0,1]`、`z_range=[0.0, 12.5]` 零超差通过。 |
| FEAT-191 | P2 | 已完成（0.92.0 交付） | 0.92.0 | `Rectangle` 兼容 `center+width+height` 输入，`profile_diagnostics._arc_seat_advice` 给出 `suggested three_points` 推荐中点，`edge_filter` 新增 `merged_same_circle_count`；单测与 Creo 10 实机通过。 |
| FEAT-192 | P1 | 已完成（0.92.0 交付） | 0.92.0 | `revolve` 持久化 `revolve_spec` 并在 `generic_mirror` 优先于内部曲线匹配回放跨计划 `revolve` 镜像；Creo 10 实机体积 `2356.1945 -> 4712.3890 mm³`（2.0×）通过。 |
| BUG-313 | P0 | 已完成（0.91.0 交付） | 0.91.0 | `extrude(mode="cut")` 零去料诊断补齐 `feature_extent_mm`、`extrude_tree_readback` 与活动零面特征重叠告警（`native/cut_diagnostics.h`、`native/generic_solid.cpp`），回应 0.90.0 四旋翼反馈 `ISSUE-01`。 |
| BUG-314 | P1 | 已完成（0.91.0 交付） | 0.91.0 | 修复 `round(dry_run=true)` 预检 >10 边截断、凹圆角 `+ΔV` 符号、同面圆弧 `half_thickness_warning` 误报、相切链/凹圆角告警、`round_failure_summary` 摘要缺项及 `sequential` 去重边对账（`tests/unit/test_bug313_bug314_feat187_v090_feedback.py`）。 |
| BUG-315 | P0 | 已完成（0.91.0 交付） | 0.91.0 | 修复 `chamfer` 内凹边预检 `+ΔV` 符号，新增同心环形台阶真实径向宽度 `compute_annular_step_width_mm` 与 `concave_chamfer_exceeds_step_width` 警告、倒角失败 `propagate='chain'` / `revolve(cut)` 指引，以及 `on_reference_failure="skip_failed"` 跳过零匹配 `edge_filter` 不回滚；Creo 10 实机 `test_v091_h845_feedback_live.py`（jobs `8090a74f…`、`93ce259b…`）通过。 |
| BUG-316 | P2 | 已完成（0.91.0 交付） | 0.91.0 | 清理 `creo_capabilities` 字段类型 `Annotated`/`BeforeValidator` 内存地址泄露并精简 `transform_13` 描述至 140 字符预算内，`server.py` instructions 移除隐藏工具 `creo_check_update`，`JpegOptions` 传 `view_matrix` 时省略默认 `"view":"isometric"`，`summary_job` 保留 `preview_file`/`preview_status`；单测与 Creo 10 导出 `48112fc7…` 验证通过。 |
| FEAT-187 | P2 | 已完成（0.91.0 交付） | 0.91.0 | `creo_inspect_model(detail="full", section=..., fields=[...])` 支持字段投影并在 `native/preview.h` 补齐 Creo 10 `DISPLAY_COORD_SYS` 等真实隐藏选项；单测与实机验证通过。 |
| FEAT-188 | P2 | 已完成（0.91.0 交付） | 0.91.0 | 全面更新 `.agents/skills/creo-modeling/` 至 `0.91.0`：修正 `visual_check.md` 中转置的 Y-up `view_matrix` 表、补充 `revolve.direction` 相对 `+normal` 手性、内凹倒角超宽/多面角倒角/`skip_failed`/dry_run 回执路径与 H-845 实战教训。 |
| FEAT-189 | P1 | 已完成（0.91.0 交付） | 0.91.0 | `chamfer(chamfer_type="distance_angle")` 新增 `reference_mode="sequential"` 逐边 `angle_reference` 与 `angle_reference="auto_planar_neighbor"` 自动邻面解析；`edges` 原生与 Python 统一补充可读 `type_name` 与 `midpoint_mm`；Creo 10 六角 25° 倒角实机 `6644b010…` 实测 `ΔV=-229.715389 mm³`（与解析误差 `0.000000 mm³`），统一边摘要 36/36 通过。 |
| BUG-312 | P1 | 已完成（0.90.0 交付） | 0.90.0 | 修复 `expand_assembly_pattern` 丢弃 `rotation_matrix` 与欧拉角线性相加错误：改为精确 SO(3) Rodrigues + `transpose(Rz Ry Rx)` 行矩阵合成，线性模式完整保留 `rotation_matrix`/convention/input，新增 `full_circle`、`total_angle_deg`、`skip_instances`；单测与 Creo 10 实机 `v090_asm_live`（job `c42578cc339e4b539fa9447bebc22bdf`）通过。 |
| FEAT-183 | P1 | 已完成（0.90.0 交付） | 0.90.0 | `AssemblyPose` 新增 `transform_13` / `transform_13_length_unit`（默认 `"m"` 自动 ×1000、校验 scale=1.0 与互斥项，复用 `rotation_convention`/`orthonormalize`）；`_rotation_matrix` 与 `orthonormalize_rotation_matrix` 对 `det ≈ -1` 抛出 `CHIRAL_MIRROR_TRANSFORM` 并给出另建镜像 `.prt` 指引；Creo 10 实机 `v090_asm_live` 通过。 |
| FEAT-184 | P2 | 已完成（0.90.0 交付） | 0.90.0 | 新增 4 项高频建模便利能力：`arc_slot` 草图弧形槽图元（4 段 G1 相切圆弧零间隙展开，同步登记坐标求解/偏差/预检/镜像）、`extrude.start_offset` 偏移起始适配（`XY:+Z`/`YZ:+X`/`XZ:-Y`/解析平面 `+n`）、`axis_pattern.full_circle`/`total_angle_deg` 与同计划 `revolve` 镜像展开（`det=-1` 自动翻向与 `thin_side`）；Creo 10 实机 `v090_part_live`（job `efb1ff27d522481b8975713acded5c24`）体积差 `0.0010 mm³` 通过。 |
| FEAT-185 | P2 | 已完成（0.90.0 交付） | 0.90.0 | `creo_inspect_model`（`model_queries.inspect_page`）新增 `surface_type_summary`，按 `ProSrftype`（`ProSurfacedata.h` 枚举值解码 + 字符串兼容）输出各面型计数与面积求和（不改 `inspection_summary` 与 golden 快照）；Creo 10 实机 `v090_part_live` 验证 `cylinder=18/2137.679268`、`plane=12/21943.866814`，总和误差 `0.000000 mm²`。 |
| FEAT-186 | P2 | 已完成（0.90.0 交付） | 0.90.0 | 新增 3 篇配方（`cross_software_assembly_poses`、`helical_spring_and_fastener`、`rib_slot_and_curve_array`，总数 11→14，镜像至 `templates/recipes/`），升级 `.agents/skills/creo-modeling/` 至 0.90.0（新增 `references/assembly.md`、`spec_parsing.md`、`features.md` 并更新 `SKILL.md`/`sketch.md`/`cut.md`/`job_results.md`）；单测与示例 schema 校验通过。 |
| BUG-311 | P1 | 已完成（0.89.1 交付） | 0.89.1 | 修复 0.89.0 `FEAT-113` 500 条目查询索引基准单测默认硬编码 `<0.5x` 相对耗时导致的普通 Windows 确定性失败：改为读盘/索引解析计数等确定性断言并支持 `CREO_MCP_ENFORCE_PERF_BENCH`/`CREO_MCP_SKIP_PERF_BENCH` 环境变量开关，新增慢 `os.stat` 确定性回归用例；优化 `query_index._scan_target_files` 延迟构造 `Path`；将 `test_feat113_query_index` 纳入 `tools/package.py` `CLEAN_TREE_SMOKE_MODULES` 解压冒烟；同步 `creo-mechdog-dev` 与 `creo-modeling` skill。 |
| FEAT-113 | P3 | 已完成（0.89.0 交付） | 0.89.0 | 新增 `query_index.py` 增量侧车索引缓存，加速 `creo_list_jobs`/`creo_list_models`（500 目录基准测试 `list_models` 磁盘命中 9.1x / 内存 16.3x、`list_jobs` 4.2x–4.5x），原子写入、35ms racy window 防护与损坏自愈；Creo 10 公开 MCP 端到端通过。 |
| FEAT-137 | P2 | 已完成（0.89.0 交付） | 0.89.0 | `creo_capabilities(detail="full")` 的 `cursor` 同时兼容不透明游标与 `"offset:limit"` 简写（如 `"0:5"`）；单测 12 项与 MCP stdio 端到端验证通过。 |
| FEAT-182 | P2 | 已完成（0.89.0 交付） | 0.89.0 | 扩充 5 篇高频机械零件族实战配方（台阶轴/法兰盘/薄壁壳体/钣金支架/装配干涉，总数 6→11，镜像至 `templates/recipes/`），并在 `.agents/skills/creo-modeling/references/visual_check.md` 建立多视角 JPEG + 几何回执视觉自检闭环。 |
| DEV-141 | P1 | 已完成（0.89.0 交付） | 0.89.0 | 运行时与架构三项升级：新增 200 条有界飞行记录器 `flight_recorder.py`（超时/`unknown_outcome`/异常自动落盘 `flight_timeline.json`）、`results/projector.py` 统一声明式 `ResultProjector`（golden 快照逐字节不变）、`native/generic_dispatch.cpp` 84 操作改为静态 `op -> handler` 注册表并重编 `creo_worker.exe` 通过全量 56 场景 Creo 10 实机回归（`run_id=c5dd1e`）。 |
| [DEV-140](work-items/DEV-140.md) | P1 | 已完成（0.88.0 交付） | 0.88.0 | 轻量化治理：废止 WorkBuddy/Creo 9/12.4 门槛，建立 9 大功能域 [功能能力地图](CAPABILITY_MATRIX.md) 与轻量台账，裁剪 478 旧卡与 `0.82.0`–`0.87.0` 发布记录（留存 `archive/pre-feature-ledger-v0.87.1`），并精简 `release_integrity` 仅守四道硬安全门禁。 |
| [DEV-139](work-items/DEV-139.md) | P1 | 已完成（0.88.0 交付） | 0.88.0 | 扩充 DEV-136 公开 MCP 黑盒场景库第二批 32 场景（`s25`–`s56`，总量 24→56），Creo 10.0.0.0 全量 56/56 通过（`run_id=5b0c68`，317.953s）。 |
| [BUG-309](work-items/BUG-309.md) | P1 | 已完成（0.88.0 交付） | 0.88.0 | 新增 `CompiledIR.raw_operations` 修复 `creo_execute_ir` 二次 `validate_operations` 必拒（`defaulted_fields`），单测与实机 `s30`（job `e168698b…`）通过。 |
| [BUG-310](work-items/BUG-310.md) | P1 | 已完成（0.88.0 交付） | 0.88.0 | 修复 `release_integrity._work_item_problems` 在已核验发布交付 ID 事后归档时仍拒绝冻结 `主台账` 单元格字面差异；正反回归单测与 `SeedPackagingGateTests` 通过。 |
| [DEV-136](work-items/DEV-136.md) | P1 | 已完成（0.88.0 交付） | 0.88.0 | 新增仅走公开 MCP stdio 协议的黑盒回归代理 `tools/blackbox/`、断言框架、报告生成与打包集成。 |
| [DEV-137](work-items/DEV-137.md) | P2 | 已完成（0.88.0 交付） | 0.88.0 | 新增只读待验收分诊工具 `tools/triage_acceptance.py`，支持规则分桶并联动黑盒回归覆盖。 |
| [DEV-138](work-items/DEV-138.md) | P2 | 已完成（0.88.0 交付） | 0.88.0 | 完成首轮历史待验收台账收敛（21 项转待抽检、10 项转观察中、7 项归档），为 DEV-140 轻量化改版提供干净基线。 |
| [BUG-308](work-items/BUG-308.md) | P1 | 已完成（0.87.1 交付） | 0.87.1 | 修复 `tools/live_tests/test_bug306_feat179_feat180_bug307_live.py` 的 2 处 Ruff 导入排序与格式回归，恢复全库风格 0 回归与 GitHub Actions `Development checks` 全绿。v0.87.1 已正式发布并完成发布后核对（Release `485907229`，`check_release_assets --tag v0.87.1` 退出码 0；`docs/releases/0.87.1.json` `remote_verification=verified`、`delivery_ids=["BUG-308"]`）；无未完成代码/实机/黑盒余项、无保留范围，按台账规则归档。 |
| DEV-130 | P2 | 已完成（0.85.0 交付） | 0.85.0 | 发布门禁新增官方 source ZIP 解压后 golden 快照单测冒烟（`GOLDEN_SMOKE_MODULES` 4 套件），正例过、篡改 golden 负例红并点名失败用例。v0.85.0 发布后核对（Release `485264607`，退出码 0）记录 DEV-130 解压冒烟在 `tools/package.py` 内实跑通过，CI run `49871337086` 全绿；`docs/releases/0.85.0.json` `remote_verification=verified`、`delivery_ids` 含 DEV-130；无保留范围，按台账规则归档。 |
| BUG-301 | P1 | 已完成（0.84.1 交付） | 0.84.1 | `tests/unit/test_worker_daemon.py` 两个 `run_generic_via_daemon` 用例补 `bridge.native_environment` 桩，单测全环境自洽、CI 不再读取本机 `config.json`。v0.84.1 发布后核对（Release `485004399`，退出码 0）记录 GitHub Actions Development checks run `49829971493` 全绿、`unit_tests=passed`；`docs/releases/0.84.1.json` `remote_verification=verified`、`delivery_ids=["BUG-301"]`；无保留范围，按台账规则归档。 |
| DEV-129 | P1 | 已完成（0.84.0 交付） | 0.84.0 | `tools/dev_check.py` 门禁改为阶段汇总：风格回归/离线验收失败不再提前退出，单测照跑并汇总进 `report["error"]`，CI 上 `unit_tests` 不再 `not_run`。v0.84.0 发布后核对（Release `484939808`，退出码 0）；v0.84.1 发布后核对记录 CI run `49829971493` 全绿并明确确认 DEV-129 门禁汇总使 `unit_tests` 不再被风格回归短路；`docs/releases/0.84.0.json` `remote_verification=verified`、`delivery_ids` 含 DEV-129；无保留范围，按台账规则归档。 |
| DEV-117 | P2 | 已完成（0.61.1 交付） | 0.61.1 | 优化计划 Phase 1 落地：整合 `BUG-243` 并清理本地旧分支、`git gc` 回收碎片、新增 `tools/cleanup_local_artifacts.py` 及单测、清理 `build/` 历史测试产物、`models/` 安全盘点并落盘 `docs/development/OPTIMIZATION_PLAN.md`。v0.61.1 正式发布并完成发布后核对（Release `473124952`，`check_release_assets --tag v0.61.1` 退出码 0；历史 `docs/releases/0.61.1.json` `remote_verification=verified`、`delivery_ids` 含 DEV-117）；无保留范围，按台账规则归档。 |
| BUG-243 | P2 | 已完成（0.61.1 交付） | 0.61.1 | `release_integrity._LINK_PATTERN` 支持一层嵌套标签，新增嵌套断链、越出包根与正常放行 3 项单测；真实 0.59.0 发布说明门禁匹配 6→10，零问题。v0.61.1 正式发布并完成发布后核对（Release `473124952`，退出码 0；历史 `docs/releases/0.61.1.json` `remote_verification=verified`、`delivery_ids` 含 BUG-243）；卡内“未测”均为不适用项或历史标签不回改，无待办范围，按台账规则归档。 |
| DEV-120 | P2 | 已完成（0.61.1 交付） | 0.61.1 | 优化计划 Phase 2 完成：127 个历史实机脚本迁入 `tools/live_tests/`、12 份已关闭工作卡经 `archive/pre-workitems-cleanup-v0.61.0` 归档、删除零引用 `docs/validation_install_fix.json`、修复原生布局门禁对 `constants.inc` 的误判。v0.61.1 正式发布并完成发布后核对（Release `473124952`，退出码 0；历史 `docs/releases/0.61.1.json` `remote_verification=verified`、`delivery_ids` 含 DEV-120）；无未完成代码/实机/黑盒余项，按台账规则归档。 |
| DEV-114 | P1 | 已完成（0.50.1 交付） | 0.50.1 | 修正 `spawn_detached_runner` 按实际选用的进程工厂判断 Explorer 脱离路径，消除托管 Windows CI 作业临时目录清理的 `WinError 32/5`；本机 200 次并发复现 0 错误，0.49.0 外部反馈两次全量单测 run ID 与发布/回填提交 `2779c367`、`2670da41` 的托管 Windows CI 均绿色。2026-11-29 核实：工作卡卡尾写“剩余无”，无保留范围与未测项，按“已完成且无保留范围的行移入完成档案”规则归档。 |
| DEV-112 | P2 | 已完成（0.48.4 交付） | 0.48.4 | 精简开发指引及七条台账摘要，统一 Toolkit 授权和发布后核对入口。 |
| DEV-108 | P1 | 已完成（0.48.3 交付） | 0.48.3 | 修复 Windows 15.625 ms 时钟刻度内 `retry_id` 重复与 `_run()` 误采用旧 `state.json` 的缺陷，补齐同刻度冻结时钟与跨进程协调单测并在托管 Windows CI 首轮通过。 |
| DEV-109 | P2 | 已完成（0.48.3 交付） | 0.48.3 | 扩展 `backlog_counts.py` 按状态标题逐组校验台账行数，88/62→87/63 等同总数错组可准确报错，零条目分组通过。 |
| DEV-110 | P2 | 已完成（0.48.3 交付） | 0.48.3 | 只读核实本机主检出 `D:\my\MCP_CREO_MechDog` 与 WorkBuddy `MCP_CREO_MechDog` 加载来源，校正 `AGENTS.md` 与 `docs/DEVELOPMENT.md` 指引及运行期核查方法。 |
| DEV-111 | P2 | 已完成（0.48.3 交付） | 0.48.3 | 去重 `docs/BACKLOG.md` 近期动态并保留全部章节与显式锚点；新增 `doc_links.py`/`tools/check_doc_links.py` 动态校验活跃非冻结文档链接与 `#锚点` 并接入 Windows CI。 |
| DEV-107 | P1 | 已完成（0.48.2 交付） | 0.48.2 | Windows CI 在整个 Python 作业中启用 UTF-8，使离线检查能输出中文 JSON 并继续运行全量单测。 |
| DEV-106 | P2 | 已完成（0.48.1 交付） | 0.48.1 | 2026-11-27：完成三批台账与活跃文档治理——复核部分交付待验组 23 张 P1（归档 `DEV-052`/`DEV-065`，2 项转待规划）、复核待验收组 51 项 P1（按 0.47.1 外部两轮 60/60 复测归档 `BUG-175` 并收窄 4 项余项）、清零 `开发中` 存量 10 项（归档 `DEV-079`，重分类 8 项并校正 `DEV-091`），并修复全量 115 份活跃非冻结文档 364 处迁移断链（303 份活跃文档 `broken_files=0`/`broken_anchors=0`），随 v0.48.1 合入发布。 |
| DEV-079 | P1 | 已交付 0.19.2（余项交接 DEV-080） | 0.19.2 | 0.19.0 三份 Creo 10 反馈归档与离线契约补漏（`quilt_merge` 说明、曲率默认摘要/`include_samples`、`surface_group` 结构化失败、`profile.method`、POSTCHECK 清理与 8 项回归）已随 v0.19.2 交付；剩余原生/实机 H01—H09 已由 DEV-080 接手跟踪。 |
| BUG-175 | P1 | 已完成（0.47.1 外部复测） | 0.43.2（补修交付） | 两段启动单测共用假时钟。补修候选解包 120/120、慢探测 3/3；报告方随后在官方干净源码树两轮各 60/60 通过，补齐最后一项验收。0.43.2 发布记录 · 0.47.1 反馈 §2.3 |
| DEV-052 | P1 | 已完成（0.10.0 交付） | 0.10.0 | N00—N13 归档、集成和发布完成。Phase B 已回填主干、标签及远端四附件核验。后续反馈由 DEV-053 接续，原件、会话与几何余项仍按各技术卡跟踪。 |
| DEV-065 | P1 | 已完成（0.11.6 交付） | 0.11.6 | R13 五份原件已归档，四项夹具在 Creo 12.4 完成批次验收，标签及附件已核对。真实停滞、刚体平移放行和失败确认成功分支分别由 BUG-109、BUG-108、BUG-110 跟踪，BUG-111 已另行归档。 |
| DEV-105 | P1 | 已完成（0.48.0 交付） | 0.48.0 | 2026-11-27：补齐 `v0.47.0`（Release `459454832`）与 `v0.47.1`（Release `459515636`）远端四附件核对实证至 `RELEASE-POSTCHECK-2026-11-07.md` 及 `0.47.1.json`（`verified`），新增 `release_integrity.validate_post_release_backfill` 与 `tools/check_release_records.py --post-release` 门禁及 `PostReleaseBackfillGateTest` 单测，随 v0.48.0 交付并同步回填。 |
| DEV-104 | P2 | 已完成（0.47.1 交付） | 0.47.1 | 2026-11-26：统一 `CLAUDE.md`/`README.md`/`docs/DEVELOPMENT.md`/`docs/development/ARCHITECTURE.md` 开发入口，完成四批 P1/P2 台账复核与分类校正（归档 `BUG-133`/`BUG-080`，对齐 `BUG-146/148/149/132/129/102/108/193`、`FEAT-078/001/009/055`、`DEV-076/081/095` 归属与计数）。随 v0.47.1 合入发布。 |
| BUG-080 | P1 | 验收完成（0.5.2） | 0.5.2 | 单层英寸装配与毫米组件的变换、原始矩阵及只读重复查询已通过第三轮 WorkBuddy 黑盒。多级嵌套、缺件、父变换失败、子装配遍历失败仅有离线覆盖，实机范围见 0.5.2 发布记录。 |
| BUG-133 | P1 | 已交付 0.35.4 | 0.35.4 | Python 与原生旋转矩阵准入容差统一为 `1e-7`，Creo 10 已实测边界；其他 Creo 版本及 WorkBuddy 未测。 |
| DEV-103 | P2 | 已完成（0.46.1 交付） | 0.46.1 | 2026-11-26：新增 docs/README.md 文档目录与维护规范，AGENTS.md 历史演进抽离至 docs/development/GOVERNANCE_HISTORY.md，70 个过程文档零改动归档至 docs/archive/（stage-notes、superpowers）；受发布完整性约束的台账与发布文档保留原路径。随 v0.46.1 合入发布。未测：无（纯文档整理）。 |
| BUG-151 | P2 | 已完成（0.36.1 协议契约修复；0.37.1 实机与全链路收口） | 0.37.1 | 2026-11-23：归档 0.35.8 反馈原件 test-mcp-capabilities-drift.md。0.36.1 已把 `tools/test_mcp.py` 的 `creo_capabilities` 断言迁移至共享模块 `src/creo_mechdog/mcp_contract.py` 并新增 `--protocol-only`；0.37.1 复测实机发现该脚本未等待 `creo_startup_status` 即直调 `creo_session_status` 必命中 `building_worker` 失败，遂补齐 `wait_for_startup`、`tools/mcp_readiness.py` 对齐 `creo_startup.ACTIVE`（补 `connecting`/`waiting_for_channel`）、新增无 Creo/网络副作用的 `--offline` 模式纳入 `dev_check.OFFLINE_ACCEPTANCE_SCRIPTS`、显式打印异常回溯避开 TaskGroup 遮蔽、支持 `--create` 分页 `result_entries` 兜底与 `cancelled` 终态；同时排查并修复其余 9 个 `tools/` 脚本对 compact `creo_capabilities({})` 残留读取 `runtime`/`references`/`seed_library`/`tools` 的漂移，在 `tests/unit/test_mcp_contract.py` 增加静态护栏，并按反馈 §3 放宽 `test_startup_reboot` 2s 等待至 10s。本机 Creo 10.0.0.0（release 42）实机全模式通过：`--offline`、`--protocol-only`、默认、`--classic`（均 111 工具/2 页/契约通过）、`--create --simple`（job `55adbac9…`，7560 mm³，保存重载 true）与 `--create`（job `3390da54…`，81535.537 mm³、1 拉伸/1 圆角/5 孔，保存重载 true）；`tools/live_tests/test_reference_contract.py` 协议面通过。未测：Creo 9/12 实机与 WorkBuddy 黑盒。发布记录见 Git 历史。 |
| BUG-144 | P1 | 已完成（0.35.5 交付） | 0.35.5 | 2026-11-21：修复打包单测跨轮次污染。`tools/test_unit.py` 运行前原子写 `build/unit_test_run.json`（`running`/`completed`/`interrupted`、`run_id`、PID、源码身份；`O_EXCL` 锁仅在死 PID 时接管），报告带 `run_id` 并以 `.tmp`+`os.replace` 发布；`release_integrity.UNIT_EVIDENCE_ENFORCED_FROM=(0,35,5)` 起要求状态与报告共同支撑“全量通过”声明（`completed`、版本、`run_id`、两侧指纹等于当前受测源、`tests_run>0`），更早版本保持仅 `success=true`；`tools/package.py` 新增 `--source-root`/`--unit-report`，门禁移到写 ZIP、sidecar、stage 之前。`SeedPackagingGateTests` 在临时 checkout 副本上覆盖显式/默认/stage 三条路径与六类拒绝；新增 `tests/unit/test_unit_evidence.py`。修复前在 `5b32ef7` 临时 worktree 用陈旧失败报告复现 exit 1 与 `release record gate rejected ... success=False`（`build/bug144_repro_old_failure.txt`）。未测：外部反馈环境（Windows 10/Python 3.13/Creo 9 SDK）复跑。 |
| DEV-099 | P3 | 已完成（0.35.5 交付） | 0.35.5 | 2026-11-21：README 特性段固定“109 个公开工具”改为引用 `creo_capabilities.tool_count`，去掉重复静态计数并保留隐藏工具说明；复用 BUG-138 两条离线验收，`tools/test_update_check.py --network-failure` exit 0（`tool_count=110`）、`tools/test_model_reconciliation.py --offline` exit 0。范围限文档，不涉及 Creo 实机与 WorkBuddy。 |
| BUG-142 | P1 | 已完成（0.35.5 交付） | 0.35.5 | 2026-11-21：补做真实 disconnect 阻塞路径。`native/result_delivery.h` 增加默认关闭的 `MECHDOG_TEST_DISCONNECT_DELAY_MS`（上限 60000 ms），在预断开 checkpoint 后、`ProEngineerDisconnect` 前休眠；本机 Creo 10.0.0.0 / release 42 作业 `9a73ad5e6a50466c8b4c2d3fdf6fc583` 在延迟窗口内写出预发布 `native_result.json`（`delivery_complete=false`、`before_disconnect`、`success=true`、保存重载 true、无 `.tmp`），对 worker pid 25844 发 `SIGTERM` 后转 `unknown_outcome`（模型 `revision=0`、`pending_job` 保留、无残留 `.tmp`）；对照作业 `8d84a22553f14c5583338b7330cd1959` `succeeded` 证明会话仍可用。证据 `build/bug142_live_disconnect.json`；原生 `delay` 模式与 Python 用例 12 项通过。未测：其他 Creo 版本、WorkBuddy 黑盒与 0.32.0 原模型。 |
| DEV-098 | P2 | 已完成（0.35.2 交付；2026-11-21 补齐装配坐标实机） | 0.35.2 | 2026-11-21：0.35.1 的通用 `geometry_selector` 零候选 `nearest_edges`（本机 Creo 10 方块 `candidate_count=12`、候选 ids 54/55/56/59/60）与 0.35.2 的 `target="surface"` 零匹配 `nearest_surfaces`（方块 6 候选、列 5 条 ids 65/67/58/53/63）及装配坐标 `requested_coordinate_space` 溯源已随版本发布。2026-11-21 本机 Creo 10.0.0.0 / release 42 补齐装配坐标实机：60×40×10 基板固定于装配 `x=100`，`coordinate_space="assembly"`、`points_mm=[[1000,1000,1000]]` 的 mate 面选择器零匹配，作业 `6eae1dd56414441a904fa5b6ce431681` 失败于 `constraint_stage="reference"`，诊断保留 `requested_coordinate_space="assembly"`、`candidate_count=6`、`matched_ids=[]`，`nearest_surfaces` 5 条（ids 65/69/67/58/53）；面 `origin_mm` 的 x 为 `0`/`60` 而非装配坐标 `100`/`160`（纯平移不改变点面距离，帧别以原点判定；最近 `points_offset_mm=840` 与换算后的组件坐标 `(900,1000,1000)` 到 x=60 面一致），证明候选按 occurrence 放置换到组件帧测量且绝不自动选中。证据 `build/dev098_assembly_space.json`。未测：Creo 12.4/9 同一诊断、圆边轴与其他选择器组合、WorkBuddy 黑盒。 |
| BUG-137 | P1 | 已完成（0.34.0 交付） | 0.34.0 | 2026-11-21：隔离 `tests/unit/test_inspection_only_admission.py` 的真实 `subprocess.Popen`，消除 `runner.log` 继承句柄导致的 teardown WinError 32；发布记录出现全量单测通过声明时必须由 `build/unit_test_report.json` 的 `success=true` 支撑。全量 4229 项通过、0 failures、0 errors、6 skipped，完整 dev_check exit 0；已随 v0.34.0 发布。证据所在发布记录见 Git 历史。 |
| BUG-138 | P1 | 已完成（0.34.0 交付） | 0.34.0 | 2026-11-21：去除独立验收脚本硬编码工具数 82/84，改为 `creo_capabilities` 与实际工具列表一致性校验并保留可见断言上下文；`dev_check` 每次执行两项离线验收门禁，当前均 exit 0，完整 dev_check 通过。已随 v0.34.0 发布，证据所在发布记录见 Git 历史。 |
| DEV-097 | P2 | 已完成（0.34.0 交付） | 0.34.0 | 2026-11-21：自 0.34.0 起强制 Release 正文列出四附件名与 sidecar 指引，正文出现的每个 SHA256 均须匹配真实 sidecar；历史版本祖父化。v0.34.0 远端执行 `tools\check_release_assets.py --tag v0.34.0` exit 0，四附件、两个 sidecar 与正文自证全部通过；v0.33.0 回归无误报。证据见[发布后核对](development/RELEASE-POSTCHECK-2026-11-07.md)。 |
| DEV-093 | P2 | 已完成（0.31.1 交付） | 0.31.1 | 2026-11-19：`AGENTS.md` 实机联调补充改为 2026-11-19 常设授权，可直接启动/重启 Creo 与 nmsd、结束卡死或异常进程、确认后清理残留 `toolkit.lock` 与 unknown 保护状态、编译执行器、建模、GUI 操作与几何/保存重载验收，不再逐次确认；授权延续到后续会话。数据边界（不删除或改写用户模型、历史证据与已发布产物）与 Toolkit 单通道、busy 拒绝、revision 保护、保存重载核验不变。`docs/DEVELOPMENT.md` 中“实机确认制”表述同步。仅文档/规则变更，未改代码与原生，公开工具仍 109；无实机验收项。 |
| BUG-125 | P1 | 已完成（0.24.1 交付） | 0.24.1 | 2026-11-13：`config.json` 新增 `creo_startup_args`，参数以 `list2cmdline` 拼在 PSF 之后交给 `parametric.exe`（PSF 内 `RUN=` 追加会被丢弃）；数组/非空字符串/禁控制字符校验；`build_native` 的 `startup_keys` 排除该键与 `creo_worker_launch`，改启动选项不触发重编。Creo 12.4 实机：`xtop.exe -g:no_graphics -i:rpc_input -ppid 5100`、无界面、`toolkit_code=0`。离线 5 项单测。未测 Creo 13.4/9/10。证据 STARTUP-HEADLESS-2026-11-13。 |
| BUG-126 | P1 | 已完成（0.24.1 交付） | 0.24.1 | 2026-11-13：无图形会话中 `create_plate()` 的 `ProWindowActivate=-8` 原被判为整任务失败（几何、存盘、重载均已通过）；改为记录 `window_activate_code` 并进结果 JSON，其余窗口步骤保持严格。Creo 12.4 无图形 job `907995ee…` succeeded（12475.327397219 / 12475.3274122872 mm³、`window_activate_code=-8`、预览生成），GUI job `3e57c202…` succeeded（`window_activate_code=0`）。未测 `generic.cpp`/`drawing.cpp` 同类调用与 Creo 13.4。证据 STARTUP-HEADLESS-2026-11-13。 |
| BUG-127 | P1 | 已完成（0.24.1 交付） | 0.24.1 | 2026-11-13：新增 `desktop_worker.py`，经 `Shell.Application`（explorer.exe 内执行）以 `SW_HIDE` 启动 worker 并回收 stdout/退出码，校验会话/映像/用户 SID，许可环境不一致时放弃该路径；`creo_worker_launch` 支持 `auto`/`direct`/`desktop`，`auto` 仅在直连 `-4` 时复核一次，失败回退并附 `desktop_retry`，返回值新增 `worker_launch`。Creo 12.4：无会话时两路径均 `-4` 并正确回退；有会话时 `direct`/`desktop` 均 `toolkit_code=0`。报告宿主（Creo 13.4 + WorkBuddy）未验，BUG-005 状态不变。离线 22 项。证据 STARTUP-HEADLESS-2026-11-13。 |
| BUG-128 | P2 | 已完成（0.24.1 交付） | 0.24.1 | 2026-11-13：`session_status` 新增 `toolkit_hint`，覆盖 `0`/`-4`/`-8`/`-36`/`-38` 与未知码，`-4` 明示「不是许可或版本问题」、`-38` 明示「先看 xtop 窗口标题」、退出码 20 说明为探针约定；`creo_startup` 的 `launch_failed` 引用该提示；文本不含路径/许可值/命令行。未构造 `-38` 模态框，不改既有错误码语义（FEAT-006 独立）。证据 STARTUP-HEADLESS-2026-11-13。 |
| DEV-089 | P2 | 已完成（0.24.1 交付） | 0.24.1 | 2026-11-13：`docs/INSTALL.md` 新增编译工具链实物预检（`cl.exe`/`windows.h`/`kernel32.lib` 三条 `Test-Path`、`vs_installer --quiet` 无输出不等于卡死、`-VcVars64` 包装脚本与 SDK 升级同步）、`creo_startup_args` 无图形示例与 `creo_worker_launch` 说明、四条排错项；`docs/COMPATIBILITY.md` 新增 Creo 13.4.0.0 编译层实测分节并声明不作支持。未改 `setup.ps1`/CI，未复现 Creo 13.4 安装。证据 STARTUP-HEADLESS-2026-11-13。 |
| DEV-088 | P2 | 已完成（本地离线资料） | 未排期 | 2026-11-13：skill/指南明确由开发 AI 自主发现参照、取树对照、重绑与重建验收；责任、授权不足/缺参照/已知提取失败/中间状态分支及独立几何判据完整。静态解析、四情境只读试用、格式/链接/台账与终审通过。本次仅资料，无真实 Creo 取样或重建，未改产品/实机/发布。 |
| DEV-087 | P2 | 已完成（本地离线资料） | 未排期 | 2026-11-13：新增面向软件维护者的白话说明和历史示例，skill 默认先讲行为/因果/独立证据，区分软件、几何、工程；结构/链接/台账核验、独立只读试用和终审通过，修正试用中等体积的过度概括。仅资料，未改产品/实机或发布；不承诺 AI 试用替代用户理解反馈。 |
| DEV-086 | P2 | 已完成（本地离线资料） | 未排期 | 2026-11-13：参考后台建模案例，独立补充设计意图/几何/坐标/任务效果/重载/装配依赖与工艺证据边界，skill 薄路由和指南入口同步；离线校验、独立试用/终审通过。未引入 Java 后端/第二会话/教材，未动其它任务产品现场，未编译、实机或发布；命令、指纹与未测范围见工作卡。 |
| DEV-085 | P2 | 已完成（本地离线资料） | 未排期 | 2026-11-12：评估 CSCTACG/creo-dev 固定提交，从本机 12.4 SDK 独立补充 API 模式专题及 skill 路由；9 个 API 页面、7 个正式头文件与示例辅助头查证，格式/链接/台账检查、独立只读试用/终审通过。未复制上游原文/代码，未改产品/打包，未编译、实机、合 main 或发布；来源、指纹与未测范围见工作卡。 |
| DEV-084 | P2 | 已完成（本地离线资料） | 未排期 | 2026-11-12：新增中文 TOOLKIT 开发指南、项目 `creo-mechdog-dev` skill 与开发入口；本机 12.4.0.0 SDK 三条查证路径、skill 格式/文档链接/台账检查、独立只读试用与终审通过。仅 Git 检出的本项目资料，未编译/实机/WorkBuddy，未改产品和打包，未合 main 或发布；具体命令、指纹与未测范围见工作卡。 |
| BUG-118 | P1 | 已完成（0.21.1 交付） | 0.21.1 | 2026-11-11：3 截面 + 2 导线曲面放样（FEAT-065/M2）在 `detail=compact` 下整条 `surface_loft` 记录只剩 `detail_truncated`，`surface_area_mm2`/`guide_count`/`quilt_count`/`quilt_closed_native` 全缺（job `6510998c…`），而同一作业 `detail=full` 有 `section_count=3`、`guide_count=2`、`quilt_count=1`、`surface_area_mm2=1599.9999999999995`。根因：`src/creo_mechdog/operation_results.py::enforce_compact_budget` 第 2 阶段自最后一条记录倒序剥可选字段，放样恰为计划末条且测量字段不在保护集合。修复：新增 `OUTCOME_OPERATION_KEYS`（面积/闭合/计数/曲线与夸特 ID 等标量）并入 `_status_core` 保护集合，大块 `profile`/`surface_group`/`native_section` 仍可裁、`RESPONSE_BUDGET` 上限不变。验证：`tests/unit/test_large_plan_result_budget.py` 30 项 OK（含新增 `test_a_trimmed_surface_receipt_keeps_its_measurements`）、全量 3314 项 OK；实机 `tools\live_tests\test_surface_loft_guides.py --live --confirm-session-usable` 离线 12 项 + 实机 22 项全 PASS（3 截面 job `2a2ee086…`、单张开放 quilt、bbox 40.12/40.12 mm、保存重载 verified）。未测：其他可能被整体剥掉的 op 类型、保护标量后的极端预算压测、Creo 9/10 与 WorkBuddy。见版本说明与发布记录。 |
| DEV-075 | P1 | 已完成（0.18.2 交付） | 0.18.2 | 2026-11-07：0.18.0 升级复核反馈的离线修复批。新增 `creo_mechdog.git_evidence`，t07 与另外 7 个离线驱动在无 git / 非仓库目录降级为文件遍历并标记 `git_unavailable`，官方 `source.zip` 解压后全量单测 2835 项 0 失败 0 错误（此前 t07 13 项 ERROR）；`release_download` 增加 `api.github.com` asset API 二级通道；`RELEASING` 补源码包解压门禁、「当前版本为 X」逐 ID 行与 DEV-072 表；新增 [发布后附件核对](development/RELEASE-POSTCHECK-2026-11-07.md) 实测 v0.17.4/v0.18.0/v0.18.1；修正 RELEASE-0.18.0 文件名、FEAT-059 状态与 2744 口径。门禁提交 `9e57b05`（dirty=false、指纹 `e3afe4a9…`）。未测：Creo 实机（无原生改动）、asset API 真实直连失败、WorkBuddy 与 Creo 9/10。见版本说明与发布记录。 |
| DEV-068 | P3 | 已完成（交付核对见 PR） | 0.12.1 | 用户 README 改版单独合入，校正版本/97 工具与示例；补 离线测试隔离准备。业务/原生实现与种子 PRT 字节不变；本轮未连接 Toolkit。检查及远端四附件核对见 [PR #12](https://github.com/wudahua/MCP_CREO_MechDog/pull/12)、发布记录。 |
| DEV-049 | P1 | 已完成（已随 0.7.2 交付并发布） | 0.7.2 | 2026-10-28：0.6.1 两份反馈后续 PATCH（T00—T08）随 0.7.2 交付：T00 原件逐字节归档与 32 章节映射；T01 断连事故离线核对结论为证据不足、根因未定（BUG-085，13 正例 + 2 负例编辑闭环缺口保留）；T02 `dev_check --unit-timeout-seconds` 默认 900 秒（DEV-050）；T03 PS5.1 安装 stderr 误报修复与 T08 批内补充 `Invoke-ExternalStep` 统一 8 处外部调用（BUG-086）；T04 原斜槽六例经 BUG-087 修复后实机 6/6（autodim run `20261028T102858_b2d5e5c9`、coordinates run `20261028T104324_57f20a2d`）与 Right 面 ±Z 回归无退化；T05 多环/预览查缺与替代夹具离线就绪（差项实机未跑，原输入缺失）；T06 种子 15+2 实机全部通过（FEAT-030 转已验收未收口）；T07 文档收口；T08 集成与发布（main 合并、附注标签 `v0.7.2`、Release 四附件，逐件下载哈希核对）。全量 `dev_check --work-item DEV-049` 1128 项单元通过、无 timed_out；新目录 `setup.ps1` 以 `2> err.log` 重定向形式安装验证通过（exit 0、九种子 SHA256 与清单一致、原生执行器编译成功）；公开工具保持 94。GAP-1/GAP-2（0.7.1 后主干回填 `d2e37b0` 差异）由本版覆盖。未测：WorkBuddy 按用户 2026-10-26 决定未执行、外部 Creo 9/10 未复测、BUG-085 根因未定、BUG-066 待复现、Creo 9 实机编译与建模未验收、未做新 Toolkit 连接与故障注入。发布验收记录与版本说明见 Git 历史。 |
| DEV-047 | P1 | 已完成（已随 0.7.0 交付并发布） | 0.7.0 | 2026-10-27：0.5.2 三份外部反馈完整交付（T00—T13）。main 合并提交 `2a7835808e1ea2981df411c7e2a4e94d1fd4d92d`，附注标签 `v0.7.0` peeled 指向同一提交；[GitHub Release v0.7.0](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.7.0)（424956318，非草稿、非 prerelease）四附件与正文 SHA256 一致。本机 966 项单元测试、dev_check、SDK 构建、Creo 12.4 实机矩阵（T05 毫米 18/18+英寸、T06—T09、T12、装配专项 38 作业、T07 图像目视）及全新目录 setup.ps1 安装冒烟通过；公开工具 92→94。未测：WorkBuddy 按用户 2026-10-26 决定未执行、外部 Creo 9/10 未复测、unknown 单位仅离线覆盖、BUG-078 三现场未 apply、BUG-066 原始失真未复现、FEAT-050/嵌套回放/新约束类型/世代二进制可复现性等父卡范围保留。历史阶段记录与未测项保持原日期，发布验收记录与版本说明见 Git 历史。 |
| DEV-048 | P1 | 已完成（已随 0.7.1 交付并发布） | 0.7.1 | 2026-10-28：0.6.0 四份反馈批次（T00—T05）随 0.7.1 交付。main 提交 `ffa0a433736917812d1040dba7c6d7190b5f82f6`，附注标签 `v0.7.1` peeled 指向同一提交；[GitHub Release v0.7.1](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.7.1)（非草稿、非 prerelease，四附件；源码包 5 365 479 B、种子包 493 394 B，与发布记录核对表一致）。T01 收养侧车完整性与原子发布、T02 拒绝后引用生命周期、T03 工作卡与发布检查回填、T04 Right 面 ±Z 定向实机（实际帧、800 mm³、八点 AABB 与重心、保存重载 true、平行法向原生拒绝并回滚）、T05 集成与 PATCH 发布；公开工具保持 94，本机 1017 项单元测试。未测：WorkBuddy 按用户 2026-10-26 决定未执行、外部 Creo 9/10 未复测、T04 只覆盖 Right 面 ±Z（`native_acceptance=partial`，未重跑 DEV-047 完整矩阵）、倾斜面/多轮廓/纯 Z u_axis 历史现象不在本版范围、未做真实 worker 超时与文件锁注入。工作卡历史与未测项保持原日期，发布验收记录与版本说明见 Git 历史。 |
| DEV-045 | P2 | 已完成（外部确认关闭） | 未排期 | 2026-10-23：RELEASING 第 7 项"Release body 必含两包文件名与完整 SHA256 并核对远端"已两次实际执行通过（0.4.7 首次、0.5.1）；0.5.0 外部报告三 §4确认两包命名自 0.4.7 起按 `MCP_CREO_MechDog-{version}-source.zip`/`-seed-library.zip` 定名执行、Release body 附两包完整 SHA256 与 `.sha256` 附件且远端下载复核一致（源码包 `dd8b49bb…`/种子包 `fb84a37d…`）。按报告关闭移入本档案，工作卡历史保留。 |
| DEV-041 | P1 | 已完成（Release 发布与附件核对通过） | 0.3.6 | 2026-10-18：PR #11 合并 `ca105b9`、指纹链提交 `1f38069`（种子清单版本与 seeds.py 指纹同步），`v0.3.6` 标签指向该提交；[Release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.3.6)（Pre-release）附源码包（588 文件，SHA256 `6cf1d925…`）与种子包（9 种子，`829474ed…`），远端下载核对一致，核对回填 [PR #11](https://github.com/wudahua/MCP_CREO_MechDog/pull/11#issuecomment-6245231613)。范围：DEV-040 的 BUG-059 修复、BUG-057 随版诊断脚本、六份 0.3.5 反馈补录与台账重构；无 C++ 改动故无原生回归。验收：dev_check 356/356、隔离黑盒三场景、复核 12/12；未测范围见版本记录。 |
| DEV-040 | P1 | 已完成（本机诊断与 Python/MCP 修复阶段） | 未排期 | 2026-10-18：BUG-057 本机未复现，交付纯文件竞争/错误分类诊断，原环境根因保留；BUG-059 修复原生前自身占位悬挂并澄清原生后 unknown 阶段；BUG-058 仅静态核对。完整开发检查 356/356，WorkBuddy 隔离 A/B/C 补齐拒绝、保护、幂等与 compact/full，标准 stdio 复核 12/12。按用户收尾要求归档已交付阶段，G2 原环境机制与 G3 锁修复未完成仍归 BUG-057；真实 Creo 恢复、几何与并发未测（该阶段收尾时未合入/发布，修复已随 0.3.6/DEV-041 交付）。见复核与隔离报告。 |
| BUG-059 | P1 | 已修复（Python/MCP 隔离契约验收） | 未排期 | 原生派发前拒绝为 failed/reconciliation_refused，附 reason/failure_phase，锁内仅释放自身 recovery_pending；原生连接后指纹拒绝保留 unknown 与保护。WorkBuddy A 验证实际 Python 拒绝、占位释放与状态不变，B/C 明确合成边界，幂等与 compact/full 一致；标准 stdio 12/12。真实会话切换/中断与原生恢复未测，FEAT-018 继续验收；未合入/发布。见收尾记录。 |
| DEV-039 | P2 | 已完成 | 未排期 | 2026-10-18 重读最新台账，将原 37 项待核实分为 20 待复现、10 规则核对、2 待开发、2 工程规划、1 剩余验收、2 历史观察。全部 87 个 ID、原优先级、目标版本和范围保留；同步 19 份既有任务卡、补 BUG-019 卡并更新模板和开发入口。最新反馈、兼容矩阵及原有未提交修改保留，文档一致性检查通过；没有把分类当作修复或新增测试。 |
| DEV-036 | P1 | 已完成 | 未排期 | BUG-056 执行卡，四轮闭环（未合入 main/未发布，开发基线 0.3.5）：①定位跨批次遗留 nmsd 会话信息失效（trail 证明失败请求未达 Creo），「40 秒周期」为轮询伪影，服务侧无缺陷，`creo_session_status` 增只读 `creo_process_snapshot`（7 例单测+dev_check）；②用户处置环境后 38 次探测跨 7.5 分钟+建模闭环无掉线（T03～T05）；③T08 M2 经 live 取证 abandon_new 收尾（跨会话指纹保护一次正确拒绝后成功，幂等/审计保留）；④WorkBuddy 黑盒全部通过（新字段、3 次间隔稳定、MCP 建模 rev 0→2、T07 空值协议含字面 "null" 完整终态补齐 BUG-055 遗留、M2 终态确认），开发者核对 9/9。证据见核实记录、WorkBuddy 验收及提示词。遗留观察：未知参数键静默忽略未立卡；`creo_process_snapshot` 失败场景黑盒表现待自然出现。 |
| BUG-056 | P1 | 已完成（用户确认关闭） | 未排期 | Toolkit 通道验证通过后约 37～41 秒静默失效（-4/exit 20），Creo 存活、用户确认非人为。2026-10-17 DEV-036 两轮核实：定位为跨批次遗留 nmsd（名字服务）会话信息失效——失败请求未到达 Creo（trail 无 IPC 初始化记录），「40 秒周期」为客户端轮询+快照 30 秒 stale 期伪影，服务侧探测/快照/分类无缺陷；`creo_session_status` 增只读进程快照（服务重启后生效）。清理遗留 nmsd 并重启 Creo 后，38 次探测跨约 7.5 分钟+空闲对照与建模闭环（rev 0→2、保存重载、体积精确一致）全部通过。nmsd 内部触发器为黑盒残余假设；T07/T08、WorkBuddy 黑盒由 DEV-036 跟踪。证据见核实记录。 |
| DEV-038 | P2 | 已完成 | 未排期 | 2026-10-17 按 humanizer-zh 改写主台账的 85 项任务说明，解释常见术语，保留任务编号、优先级、目标版本和证据链接。同步另一次 DEV-036 调查的最新进度，未自行关闭任务。任务、表格、链接和其他文件摘要检查通过；本次只改文字，未执行建模或发布。 |
| DEV-037 | P2 | 已完成 | 未排期 | 2026-10-17 核对较早完成事项均已归档，迁入旧进展与 10 段反馈补录并折叠显示，主台账从 56,381 缩至 34,736 字节（减少 38.4%）。原有 85 项未完成行、39 项完成行及其状态/验收边界保持；ID、链接/入站锚点、表格、历史原件/上一轮修改摘要和 diff 检查通过。仅文档整理，未连接 Toolkit、未升版或发布。 |
| DEV-035 | P1 | 已完成（发布候选） | 0.3.5 | 用户指定统一交付DEV-033/BUG-054、DEV-034/BUG-055及反馈/BUG-056登记；两目录各307项单元/增量检查、84工具、SDK实际编译/6521常量、12项ABI、独立安装和9种子ZIP通过。已知通道问题和M2未取得范围保留；实际main/Release/四附件SHA256在[PR #10](https://github.com/wudahua/MCP_CREO_MechDog/pull/10)回填，见验收。 |
| BUG-054 | P1 | 已完成（本机实机及WorkBuddy已测范围） | 0.3.5 | 拉伸/旋转切除零去料曾静默成功。2026-10-17 在 0.3.4 复现并按 DEV-033 修复：cut 前后测体积，零去料抛错回滚（revision 不变、别名无残留），成功返回 material_removed_mm3；T01～T08 实机与 WorkBuddy 5 场景黑盒均通过，revolve 正反例纳入。外部 Creo 10/9、thin/装配/钣金 cut 未测；BUG-016 不随本项关闭。证据见验收记录与黑盒记录。 |
| BUG-055 | P1 | 已完成（WorkBuddy核心范围，M2未完成） | 0.3.5 | 根因链闭环：WorkBuddy 实测客户端把显式 null 降级为空串（服务端回显 received ''），服务端各层无转换；修复后空串精确拒绝、省略字段替代路径端到端成功。M1 abandoned 闭环+幂等+历史保留全过；M2 终态与稳定通道字面 null 对照因通道静默掉线未取得（保护按契约保留），外部 Creo 9 未复测。2026-10-17 补录：BUG-056 关闭后 M2 已按用户确认经 live 取证 abandon_new 收尾（abandoned/rev 0/保护清除），字面 null 稳定通道对照仍归 DEV-036 T07。 |
| DEV-033 | P1 | 已完成（本机实机及WorkBuddy已测范围） | 0.3.5 | 2026-10-17 按 G0～G5 执行 BUG-054：会话条件核对后复现、确定孔类一致契约、最小修复（native 守卫+docstring+compact 白名单+4 项单元回归）、实机 T01～T08 与 WorkBuddy 5 场景黑盒全通过（revolve 正反例纳入），台账/能力说明同步。未测边界（外部 Creo 10/9、thin/装配/钣金 cut）保留；未合入 main、未发布。 |
| DEV-034 | P1 | 已完成（WorkBuddy核心范围，M2未完成） | 0.3.5 | G0～G4 完成后 WorkBuddy 核心验收通过（客户端 null→空串降级实证、M1 闭环、空串精确拒绝、字面 null 接受、unknown 保护保留），开发者只读核对一致。未取得：M2 终态与稳定通道对照（通道 37–41 秒静默掉线三次，环境异常，是否另立条目待用户定）、外部 Creo 9。事实边界：同名残留模型触发 abandon owned 保护、journal 临时名过深数据根逼近 260 路径上限。不升版、不合入、不发布。 |
| DEV-032 | P1 | 已完成（发布候选） | 0.3.4 | 用户指定版本并要求汇总七个待合分支；BUG-001按用户决定关闭，FEAT-018/029仍验收中。两目录各297项单元/增量语言、独立SDK编译、12项ABI、84工具、源码分发及九种子ZIP安装通过；实机/WorkBuddy本轮未执行。实际main/标签/Release/四附件SHA256回填[PR #9](https://github.com/wudahua/MCP_CREO_MechDog/pull/9)，见本版记录。 |
| BUG-001 | P0 | 已完成（用户决定关闭） | 0.3.4 | 2026-10-17用户要求先关闭并将待合分支一并交付main。正式恢复实现及部分实机证据保留；IPC初始化通信失败/Creo无响应根因未定，完整恢复与WorkBuddy未完成，不代表全部验收通过。详见离线排查；后续复现沿用本ID重开，FEAT-018/029仍验收中。 |
| DEV-029 | P1 | 已完成 | 0.3.3 | main@9ee923c、v0.3.3 与公开 [Pre-release](https://github.com/wudahua/MCP_CREO_MechDog/releases/tag/v0.3.3)一致；两目录各263项、原生回归和主干CI通过，四份主干附件已回下载核对SHA256；最终交付见 [PR #8](https://github.com/wudahua/MCP_CREO_MechDog/pull/8)，候选验收及未测范围保留。 |
| DEV-015 | P1 | 已完成（历史主干准备与集成） | 0.3.1 | 已核实 main@515d50b；未存在的 0.3.1 Release 不补造，累计公开交付由 DEV-025 / 0.3.2 承接。 |
| DEV-025 | P1 | 已完成（发布候选验收） | 0.3.2 | 三批代码及完成文档集成，新目录独立安装、247 项单元、匹配 SDK 构建、8 成功/1 预期回滚作业、82 工具/9 种子和种子 ZIP 实际安装通过。见本次证据；实际 main/标签/公开附件交付在 [PR #6](https://github.com/wudahua/MCP_CREO_MechDog/pull/6) 回填。 |
| DEV-028 | P1 | 已完成 | 未排期 | 2026-10-16 Creo 9 编译与安装闭环：统一 BUG-033、DEV-019～022；14 项新增定向回归、260 项完整单元/语言守卫、本机 Creo 12.4 SDK 构建、显式环境真实 x64 编译运行及七个原生作业全部保存重载通过。本批证据明确桌面启动环境、普通宿主 -4、此前失败与未测范围；Creo 9 实机编译/运行时未验收，版本 0.3.1，一个本地提交，不推送/发布。 后续 WorkBuddy 的部署/通用单孔/通孔+盲孔已测范围通过，底板专用入口参数受阻仍未覆盖；本次仅补录，不改公共接口。 |
| BUG-033 | P1 | 已完成 | 未排期 | 本机 SDK 生成 MECHDOG_HAS 探针，geometry/generic 两孔调用在两探针均存在时走原路径；常量表包含位置前移。缺失/部分/完整 SDK 夹具及 Creo 12.4 通用孔/底板孔的几何与保存重载通过，见 DEV-028；本机无 Creo 9 SDK，不外推实际旧版编译或运行时。 |
| DEV-019 | P2 | 已完成 | 未排期 | 构建失败只读日志尾部 128 KiB、最多 15 条 error 摘要；仅实际 C2065 的 PRO_ 标识符提示 SDK 版本方向。纯函数与 bridge 失败路径夹具通过，不改变 MCP stdout，见 DEV-028。 |
| DEV-020 | P2 | 已完成 | 未排期 | INSTALL 补微软官方 --includeRecommended 命令、静默缺组件症状及与显式环境/Python 占位一致的排错表；官方来源和文档检查通过，未运行 VS 安装器，见 DEV-028。 |
| DEV-021 | P2 | 已完成 | 未排期 | config.json + setup.ps1 -VcVars64Env 两层完整 INCLUDE/LIB/PATH，校验/回写/环境检查/前置自检与默认路径兼容；PowerShell/cmd 夹具及真实 x64 编译运行通过，受限机器完整安装未验证，见 DEV-028。 |
| DEV-022 | P2 | 已完成 | 未排期 | WindowsApps Python 在执行前提示 Microsoft Store placeholder 和 -Python；自动发现/显式路径夹具及真实 Python -CheckOnly 通过，真实商店交互未验证，见 DEV-028。 |
| BUG-008 | P0 | 已完成 | 未排期 | 2026-10-16 按本机 Creo 12.4 已验证范围关闭：246 项单元，断开/探针有界保护，同实现真实冷态自动归档/重建/单次启动，以及新 WorkBuddy 单次/重叠 retry、120 mm³ 建模/保存重载和 unknown 保护通过；见关闭复核。WorkBuddy 冷态/异常环境和历史完整故障链仍未验证；未知任务不解锁，BUG-001/005/011 保留，未推送或发布。 |
| BUG-009 | P0 | 已完成 | 未排期 | 模型锁内收尾、释放后发布终态；busy 保留协议错误并补占用/重试诊断。210 项开发检查及本机 Creo 12.4 WorkBuddy 验收已测范围通过；报告 33 个作业只读核对一致，协议疑点及即时性边界已复核。真实挂死/失联恢复及其他宿主范围不外推，服务仍 0.3.1，未另发布。 |
| BUG-002 | P1 | 已完成 | 0.2.6 | Windows 共享读取、单步原子替换、有界重试及自有临时文件清理；90 项单元、4,000 次压力写入与 Creo 12.4 并发/MCP 验收通过；原外部复测安排已随 DEV-018 取消。本次证据 |
| BUG-006 | P1 | 已完成 | 0.3.0 | 修复提交 `ccc7366`：axis_pattern 兼容 datum_feature 轴标签，补齐逐工具引用契约与可操作错误；9 项新回归、158 项检查、stdio schema 与全新安装通过。用户 N1 确认后，本轮报告 P0-1 再次记录别名归一化通过及 by_tool 15 工具；仍无完整任务/模型 ID 清单，其他包装差异归 FEAT-008。开发者 timeout 保留；见 证据、[引用说明](REFERENCE_SYNTAX.md) 与 复测步骤 |
| BUG-007 | P0 | 已完成 | 未排期 | 本环境核心验收通过：标签引用两/三截面straight/smooth、已有底座追加、计划入口、几何/原生参数/保存重载/revision/回滚及后续通道；最终WorkBuddy报告。整数公开引用失败单列BUG-028，开发者stdio整数成功证据保留；Creo10/并发/外部模态/策略未测，不外推 |
| BUG-022 | P1 | 已完成 | 未排期 | 本机 Creo 12.4 边参考定位修复及 WorkBuddy 四场景通过，0.3.1 报告补真实去料正例；用户取消 Creo 10 独立验收门槛后按本机已测范围关闭。原报告来源、根因未确认及未测事实保留，收到新反馈再沿用本 ID 跟进。 |
| FEAT-019 | P1 | 已完成 | 0.2.6 | 用户接受 WorkBuddy / Creo 12.4 最终 MCP 验收：自动启动与真实 Toolkit 就绪、新建/草图/拉伸/尺寸驱动/倒角、保存重载通过；Codex MCP 只读复核 6 个成功修改任务与 revision=6 / volume=9980 mm³；121 项 Windows 单元/语言检查通过；Creo 10 及真实多客户端并发/退出后重连未测，Codex 冷启动失败单列 BUG-005；见 证据 |
| DEV-001 | P1 | 已完成 | 0.2.6 | 开发入口、台账、模板、语言基线与守卫、Windows CI 配置、源码分发同步；本批验收 |
| DEV-010 | P2 | 已完成 | 0.2.6 | 根 AGENTS.md 与[开发入口](DEVELOPMENT.md#workbuddy-测试约定)统一 WorkBuddy 最终 MCP 黑盒测试约定，不查看源码、不运行本地源码测试；2026-10-13 Windows 文档引用与约定一致性检查通过，未执行 WorkBuddy 测试 |
| DEV-011 | P1 | 已完成 | 0.2.6 | 合并近两日三个开发分支至 main；121 项单元/语言守卫、SDK 构建、协议、解压与九种子 ZIP 安装通过；v0.2.6 预发布，源码/种子附件及 SHA256；本轮 Toolkit 超时、Creo 10 未测、BUG-005 保留，见 发布证据 |
| DEV-012 | P2 | 已完成 | 0.2.6 文档补充 | 根据用户确认与已有 Creo 12.4 实机证据，统一 Creo 10 / Creo 12 可用性说明并补充 12.4 安装示例；文档链接与范围一致性检查通过，GitHub Release 正文已修改并回读核对；历史测试日期、未测分支、BUG-005、标签及附件保持原样；本次未执行新实机测试，见 记录 |
| DEV-013 | P1 | 已完成 | 0.3.0 | PR #3 普通合并保留历史，v0.3.0 Pre-release 已公开；本地/全新安装各 158 项及 Windows CI 通过，82 工具/九种子、四份附件回下载与摘要、公开更新发现通过；FEAT-020 未测场景、DEV-002 后续批次及 BUG-005 保留；见 发布证据 |
| DEV-014 | P2 | 已完成 | 0.3.0 文档补录 | 原报告归档与原件 SHA256 一致，补录统计/覆盖边界并映射固定 ID，P0 三项建立独立卡；BUG-006/FEAT-020 同步本轮证据与未测范围。文档链接、ID/来源映射、表格和 diff 检查通过，见 检查记录；仅文档整理，未修复缺陷或新做建模测试 |
| DEV-016 | P2 | 已完成 | 未排期 | 2026-10-15 精简主台账并归档原有 10 项完成记录，合并三项重复登记；原有 62 个 ID 的状态、优先级与目标版本保留，文档完整性及链接检查通过。 |
| DEV-017 | P2 | 已完成 | 未排期 | 原样归档0.3.1全量报告，17个问题及部署建议完成去重映射；新增4项待核实缺陷与4项能力建议，同步复验和覆盖边界。报告字节/哈希、ID保留、映射与本次引用检查通过，见文档证据；DEV-002同期链接单独记录，未修复程序或新增建模测试。 |
| DEV-018 | P2 | 已完成 | 未排期 | 按用户要求取消全项目 Creo 10 独立复测、双版本验收及正式基线门槛，同步当前规则、台账和任务卡；DEV-002 第二批按开发与 WorkBuddy 已测范围完成，BUG-022 按本机证据归档。历史报告与未测事实保留，收到朋友新反馈再跟进；文档检查通过，无新程序或实机测试。 |
| DEV-023 | P2 | 已完成 | 流程规范（不升版） | 2026-10-16 按用户要求，将每次合入 main 必须发布对应版本 GitHub Release 写入[根级规范](../AGENTS.md#提交合入-main-与-release项目全局)、[开发入口](DEVELOPMENT.md)与[发布规则](development/RELEASING.md#合入-main-必须同步发布)，同步 PR 模板；覆盖文档/配置变更，要求版本、主干提交、标签及附件一致，发布未完成则交付未完成。Windows 下 9 项规则检查、13 个本地文档链接及定向 git diff --check 通过；仅文档变更，版本仍为 0.3.1，未执行合并、实际发布或原生测试。 |
| DEV-024 | P2 | 已完成 | 未排期 | 2026-10-16 阅读并原样归档下载目录4份Markdown，41个编号问题及构建线索去重映射；新增14项待核实缺陷BUG-034～047、2项能力候选FEAT-029～030，同步已有工作卡及证据边界。文档检查核对原件/哈希、ID、来源、链接与表格；保留同期BUG-008外部更新，仅同步文档，未复现、修复或执行新建模测试。 |
| BUG-038 | P2 | 已完成 | 未排期 | 2026-10-16 按用户决定采信 0.3.2 报告 B 的 Creo 9.0.0.0 实测（`true` 存为 `BOOLEAN(53)=True`，0.3.0 为 REAL(52)=1）转已完成：本仓库无对应修复提交可核实，未在本机复验布尔映射与保存重载；本机复现失败须重开本 ID。 |
| BUG-042 | P1 | 已完成 | 未排期 | 2026-10-16 按用户决定采信 0.3.2 报告 A P1（100×100×10 底块 + 2 个互不相邻矩形一次 add，体积 103 000 逐项吻合，job `7fee41d0c5604db2b80b06497c30fb11`）转已完成：本仓库无对应修复提交可核实，未在本机复验多区域增料；本机复现失败须重开本 ID。 |
| BUG-043 | P1 | 已完成 | 未排期 | 2026-10-16 按用户决定采信 0.3.2 报告 A P2（面贴合 add 成功并入同一实体 `bodies:1`、体积 +1 000，job `194f59d6ff9e40559d1aa9d1f82313e9`）转已完成：本仓库无对应修复提交可核实，未在本机复验共面合并；本机复现失败须重开本 ID。 |
| BUG-044 | P2 | 已完成 | 未排期 | 2026-10-16 按用户决定采信 0.3.2 报告 A P4（闭合 `polyline` 截面拉伸成功、体积 +1 000）转已完成：开放链不可作实体截面属预期限制；本仓库无对应修复提交可核实，未在本机复验 polyline 截面；本机复现失败须重开本 ID。 |
| DEV-026 | P2 | 已完成 | 未排期 | 2026-10-16 归档并映射下载目录 3 份 0.3.2 报告（A/B/C 与原件逐字节一致），新增 DEV-027、BUG-048、FEAT-031；按用户决定把 BUG-038/042/043/044 转入本归档并标注外部证据边界；Creo 9 与 Toolkit 9 纳入文档支持范围。文档检查核对原件/哈希、编号覆盖、ID 与链接；仅同步文档，未复现、修复或执行新建模测试。 |


> 2026-10 历史来源索引与早期进展映射已归档至 完成档案历史记录。

## 2026-11-07：DEV-073 归档与历史进展

本节仅为日期档案，不是当前任务入口。以下进展保留原日期与当时结论；部分“已发布”声明在本地集成快照中写早，交付事实以对应发布核对为准。当前状态只看 [BACKLOG](BACKLOG.md)。本轮纯文档复核，未重新运行历史测试。

### 本轮完成项

| ID | 优先级 | 状态 | 目标版本 | 完成摘要与证据 |
| --- | --- | --- | --- | --- |
| BUG-111 | P1 | 已完成（2026-11-07 复核归档） | 0.11.6（已发布） | 选集语义和几何重合/交叠已定因；诊断与文案修正已发布；历史范围与证据见工作卡。 |
| DEV-055 | P2 | 已完成（2026-11-07 复核归档） | 未排期 | BACKLOG 明示 2026-11-02 已完成；四头文件已加入并在本机 SDK 核对；无独立卡；历史范围与证据见工作卡。 |
| BUG-077 | P0 | 已完成（2026-11-07 复核归档） | 0.4.7 | 注册表治理及迁移/收养主线已交付，外部原环境已验证；健康会话 accept 两动作各 3/3；历史范围与证据见工作卡。 |
| DEV-060 | P2 | 已完成（2026-11-07 复核归档） | 0.11.2（已发布） | 归档/对账任务随 0.11.2 发布；BUG 子卡余项不属 DEV-060；历史范围与证据见工作卡。 |
| DEV-062 | P2 | 已完成（2026-11-07 复核归档） | 0.11.3（已发布） | 归档/登记任务随 0.11.3 发布；BUG/FEAT 子卡余项另列；历史范围与证据见工作卡。 |
| BUG-104 | P1 | 已完成（2026-11-07 复核归档） | 0.11.3（已发布） | 0.17.3 实机 15/15 完成补基线、拒绝及 adopted_live；旧检查点样本和失败注入属补证；历史范围与证据见工作卡。 |
| FEAT-056 | P2 | 已完成（2026-11-07 复核归档） | 0.11.3（已发布） | 0.17.3 随机与标签色板实机成功，核心能力完成；80 组件夹具归 FEAT-052；历史范围与证据见工作卡。 |
| BUG-112 | P1 | 已完成（2026-11-07 复核归档） | 0.15.0+ | ProQuiltInit 返回码修复与面积来源保护已交付；偏置计量实机范围由 FEAT-039 承接；历史范围与证据见工作卡。 |
| DEV-064 | P1 | 已完成（2026-11-07 复核归档） | 0.11.4（已发布） | R12 批已随 0.11.4 发布、附件核验；原件缺失属各子卡；历史范围与证据见工作卡。 |
| BUG-096 | P1 | 已完成（2026-11-07 复核归档） | 0.11.1 | 新零件/装配失败清理 S1–S4 实机断言通过；历史范围与证据见工作卡。 |
| BUG-097 | P1 | 已完成（2026-11-07 复核归档） | 0.11.1 | L1/L2 斜面草图修复已于 0.11.1 本机实机通过；历史范围与证据见工作卡。 |
| BUG-099 | P1 | 已完成（2026-11-07 复核归档） | 0.11.1 | 失败 worker 含未提交代码，本树源码不可复现，源码归因已定；历史范围与证据见工作卡。 |
| BUG-100 | P2 | 已完成（2026-11-07 复核归档） | 0.11.1 | 背靠背/并发 busy 与预约释放 0.11.1 实机复验通过；历史范围与证据见工作卡。 |
| BUG-092 | P2 | 已完成（2026-11-07 复核归档） | 0.10.1 | 驱动退出后 server.py 残留 0，实机尾项已收口；历史范围与证据见工作卡。 |
| BUG-093 | P2 | 已完成（2026-11-07 复核归档） | 0.10.1 | 五非法例及恢复编辑实机通过，体积同源证据补齐；历史范围与证据见工作卡。 |
| BUG-089 | P1 | 已完成（2026-11-07 复核归档） | 0.8.2 | 版本/摘要修复、防复发闸门与远端正式附件核对已完成；历史范围与证据见工作卡。 |
| BUG-087 | P1 | 已完成（2026-11-07 复核归档） | 0.7.2 | 重复第二参照修复 0.7.2 已发布并六例实机通过；后续 T06 属 BUG-064 顺序调查；历史范围与证据见工作卡。 |
| BUG-086 | P1 | 已完成（2026-11-07 复核归档） | 0.7.2 | PS 5.1 stderr 判断修复、回归与真实新目录安装验证通过；历史范围与证据见工作卡。 |
| FEAT-034 | P1 | 已完成（2026-11-07 复核归档） | 0.8.0/0.8.3/0.10.0 | BUG-093 后续五非法例及恢复编辑实机通过，原卡首页滞后；历史范围与证据见工作卡。 |
| DEV-061 | P2 | 已完成（2026-11-07 复核归档） | 0.11.2 | 种子包仓库摘要闸门已随 0.11.2 交付；远端附件人工核验属于发布流程；历史范围与证据见工作卡。 |
| DEV-050 | P2 | 已完成（2026-11-07 复核归档） | 0.7.2 | 默认 900 秒配置已实现，后续多版 dev_check 全量记录已覆盖 T08 目标；历史范围与证据见工作卡。 |
| DEV-073 | P2 | 已完成（独立本地文档交付，未合 main） | 未排期 | BUG 分类复核与入口精简、历史字节及链接/状态检查、独立审查完成；未做产品/实机验证，本批仅本地提交。 |

### 存量无独立工作卡的登记

这些 ID 早于工作卡规范，保留原登记和证据；本批按用户要求仅新增 DEV-073，不批量补卡。当前剩余仍在 BACKLOG，一旦实施可在既有相关卡中接续。

<a id="legacy-dev-055"></a>

**DEV-055（原登记）**：`tools/generate_constants.py` 的 HEADERS 已包含 `Probbl.h`、`ProTrim.h`、`ProStdSection.h`、`ProMerge.h`（轮1 `efb0676` 已加入），供后续三曲面操作探测使用；2026-11-02 复核四头文件在本机 Creo 12.4.0.0 SDK `protoolkit/includes` 均存在。

<a id="legacy-bug-003"></a>

**BUG-003（原登记）**：检查倾斜草图的尺寸是否正确：用 30° 矩形拉伸 4 mm，核对体积是否为 800 mm³。还要测试尺寸编辑、保存后重新打开，以及失败时能否恢复修改前的模型。 0.5.2反馈映射：T05以倾斜10×20×4=800独立夹具作受影响对照，不关闭本项全部历史范围。

<a id="legacy-bug-004"></a>

**BUG-004（原登记）**：在实验环境检查 Creo 12 的两截面种子。先核对 Blend 引用、对象句柄和种子文件身份，再对比直线、平滑及三截面情况。完成要求包括几何、尺寸编辑和保存后重新打开均正确。

<a id="legacy-bug-015"></a>

**BUG-015（原登记）**：t30_probe 中，对 body id=52 做 translation=[0,0,15]，特征创建后保存失败，干净模型的对照测试却成功。用查询得到的真实 body ID，分别测试 group、pattern、shell 与 transform 的组合，查清保存阶段的问题。成功时体积不变、位置正确且能重载；失败时保留保存点和 revision，并检查模型是否仍可用。返回字段的含义另由 BUG-012 处理。

<a id="legacy-bug-011"></a>

**BUG-011（原登记）**：通道异常时，状态查询有时给空错误或仍显示旧 ready。已有会话首次查询还出现 building_worker/connected=false，跨日出现 checking 不结束，建模返回 connect=-4。需要说明结果来自实时检查还是旧快照，并显示验证时间和是否过期；查询、提交都应在规定时间内返回明确原因。TimeoutExpired/launch_reserved 的新反馈尚未复测，关联 FEAT-001；异常通道恢复与未知任务保护按现行恢复契约处理。

<a id="legacy-bug-012"></a>

**BUG-012（原登记）**：transform 失败后，几何和 revision 没变，模型却被标为 failed；0.3.1 还有成功作业返回 rollback_succeeded=false，履带报告也出现同样误读。0.3.5/Creo 10 实机再现：新建零件失败（自交轮廓）时 inspection=null、rollback_succeeded=false 并残留 failed/revision 0 的登记与 .prt.1——新件无检查点可回滚是事实，但 false 易被误读为"回滚失败"，反馈建议改 null/not_applicable；另守卫触发时作业级 toolkit_code=-1 属异常路径汇总码（disconnect_code=0、通道健康），建议与真实 Toolkit 故障区分。需要分别说明回滚未尝试、成功、失败和无法确认时的含义，以及模型还能否使用，并检查保存点和旧字段兼容性。false 本身不能证明模型损坏，unknown_outcome 保护也不能直接清除。关联 FEAT-018。

<a id="legacy-bug-016"></a>

**BUG-016（原登记）**：solidify(cut) 用 z=30、positive 侧的基准面裁剪 z=20..40 的实体后，体积和 bbox 未变，却显示特征成功。先查清 side、pull_direction 和引用是否适用，再对比两侧裁剪并检查重载。应区分允许不改材料的操作、无效输入和真正切除，不能把所有零变化都判失败。

<a id="legacy-bug-018"></a>

**BUG-018（原登记）**：旧报告中 export/dump_tree/update_sketch_geometry 的结果重复；0.3.1 和 0.3.2 的失败计划又只返回 null 或空 operations。每个请求应对应一条带序号的结果，说明已执行、已回滚、失败、未执行或结果未知，并带上文件、特征和参数。0.3.5 钣金回归中 5 次失败计划仍均返回空 operations 数组，调用方无法知道哪些已成功、只能整批重发。核对成功及失败时的数量、顺序和失败位置；operation_outcomes 的接口建议仍待评估，不能据此自动重跑后半段。关联 FEAT-006。 0.5.2反馈R1 §4.4续报重复；T02按DEV-047接口基线固定零基index、execution_status/effect_status及每输入一结果，离线实现完成（T02记录），实机与集成由T13收口。

<a id="legacy-bug-010"></a>

**BUG-010（原登记）**：旧报告中 drawing_view_update(scale=2) 失败，但 0.3.1 已成功把 v_front 从 1 放大到 2。还要查清两次测试的差异，测试位置更新、图纸保存重载和 revision；失败时应保留原图。  本次只调整为剩余验收，不认定位置更新和保存重载已通过。

<a id="legacy-feat-002"></a>

**FEAT-002（原登记）**：遇到 DLL 提示等需要人工处理的情况时，说明正在等什么。测试等待超时后，任务上下文是否保留、相关模块能否清理。

<a id="legacy-feat-003"></a>

**FEAT-003（原登记）**：支持并测试带单位的关系式，例如 `8[mm]`。确认它能真实驱动尺寸、带动相关参数变化，并保留用户对单位的检查设置。

<a id="legacy-feat-005"></a>

**FEAT-005（原登记）**：revision 冲突时，返回 model_id、current_revision 和 expected_revision，让调用者看到哪个版本不一致。继续拒绝过期请求，拒绝时不创建 job。 **2026-11-07**：`generic_bridge` 过期 revision 拒绝文本改为 `Stale revision: model_id=… current_revision=… expected_revision=…; no job was created`；`tests/test_registry_io.py` 精确断言三字段。纯 Python、无原生依赖。

<a id="legacy-feat-011"></a>

**FEAT-011（原登记）**：增加复合轨迹、可变截面和螺旋扫掠，分别明确范围并测试。

<a id="legacy-feat-013"></a>

**FEAT-013（原登记）**：增加剖视、局部放大、装配图和 BOM（物料清单），逐项检查模型变化后图纸能否同步更新。

<a id="legacy-feat-015"></a>

**FEAT-015（原登记）**：评估模具、NC 加工和仿真能力，先选一个最小场景做完整流程，暂不承诺支持全部模块。

<a id="legacy-feat-016"></a>

**FEAT-016（原登记）**：增加翼型凸度和 NACA 四位数系列，检查能否通过原生参数编辑，并验证实际几何。

<a id="legacy-feat-017"></a>

**FEAT-017（原登记）**：分别复现并测试布尔、曲面和拔模中尚未测过的用法，再决定扩大哪些支持范围。

<a id="legacy-feat-021"></a>

**FEAT-021（原登记）**：设计受控取消任务，先说明 queued、running、unknown_outcome 各能否取消，再检查执行器和模型状态。不能安全中断时说明原因。取消后要检查最终状态、保存点、revision、锁和下一次任务是否正常；不能把杀 worker 或清 pending_job 当作取消成功。与未知结果恢复分别验收，任务状态名称不表示当前已有排队能力。

<a id="legacy-feat-024"></a>

**FEAT-024（原登记）**：lookup_constants 没找到结果时，说明没有匹配，并提示可用前缀。测试不存在的前缀、空条件、合法前缀及旧返回规则；保留正常命中的行为。当前按体验改进处理，不直接把空字典认定为缺陷。

<a id="legacy-feat-025"></a>

**FEAT-025（原登记）**：评估 creo_loft 在回调未就绪时，能否用 2～6 截面种子完成部分操作。先说明支持哪些截面和模式、怎样保留模型身份，再检查已有特征、编辑、revision、保存重载和失败恢复。种子能新建零件，不代表能追加到已有零件；不自动加载 DLL 或改变策略，也不预先承诺实现成本低。

<a id="legacy-feat-026"></a>

**FEAT-026（原登记）**：提供 create_feature_tree 能运行的最小 dict 示例，说明 dump XML 能否转换或导入。先让示例建模、参数、几何和重载通过，非法树能指出问题元素，再评估导出后重新导入。无效示例失败不能证明工具不可用。

<a id="legacy-feat-027"></a>

**FEAT-027（原登记）**：说明删除实体后是否保留 label，以及何时可以安全释放或重新绑定。测试创建、删除、同名重用和旧引用、历史作业、revision 的关系，防止旧别名误指新对象。先说明现有规则，再评估可选接口，不默认允许覆盖。 0.5.2反馈R3 §6.3归T08/0.7.0子项；共享基线固定删除墓碑、抑制保留身份，禁止旧别名重新绑定。T08 已实现墓碑登记与旧标签新建/引用拒绝（专项与回归见记录），T13 在 Creo 12.4 实机验证删除、墓碑登记与删除后用旧标签建新草图被拒。剩余：显式释放/重绑定接口与跨版本历史作业核对，仍待规划，不默认允许覆盖。

<a id="legacy-feat-028"></a>

**FEAT-028（原登记）**：create_plate为一次性产物，未注册为可继续编辑的模型；0.4.7黑盒再次确认1000mm³成功但无model_id，属既有边界。评估是否返回 one_shot/registered 或支持可选注册。若增加后续编辑，须检查列表和 inspect 能找到模型、revision 正确、编辑和保存重载通过，失败后可恢复。计数问题仍由 BUG-014 处理。

<a id="legacy-feat-038"></a>

**FEAT-038（原登记）**：提供不建立 Toolkit 连接的安装自检路径：校验部署产物与配置一致性（常量表、执行器与源码指纹、种子哈希与清单、protk/loader 注册文件），让按约束停止 Toolkit 连接的受限环境也能确认安装正确性，不必冒卡死风险连 Creo。先确定自检覆盖哪些项、怎样判定"一致"，以及自检通过与实机就绪的关系（自检通过不等于通道可用）。来源见Creo 10 反馈，关联 FEAT-022。

<a id="legacy-bug-020"></a>

**BUG-020（原登记）**：STEP 导出会留下 *_out.log.N。需要说明哪些文件是交付产物、哪些是诊断附件，只清理本作业生成的副产物。检查 STEP 仍有效、用户文件未受影响。文件清理由开发者检查，MCP 黑盒只验证返回的文件说明。

**2026-11-17 离线补录（BUG-020）**：新增 `creo_mechdog.export_artifacts`，在作业终结时只扫描本作业 `output` 目录：名称含 `_out.log` 的 Creo 诊断摘录移动到 `output/diagnostics/`，作业结果新增 `export_artifacts`、`export_diagnostics` 与 `export_diagnostics_note`；`.stp/.step/.igs/.iges/.stl` 与调用方其它文件不移动、不删除。非导出计划完全不动文件。4 项单测通过。真实 Creo STEP/IGES 导出与用户文件归属仍待实机复测。

**2026-11-17 实机通过（BUG-020，本机 Creo 12.4.0.0）**：30×20×10 方块执行 `export(step)`，job `defe4eb0b...` `succeeded`；`.stp` 8622 字节、头部 `ISO-10303-21`；`b020step_880934__out.log.1`（4401 字节）已移动到 `output/diagnostics/`，`export_artifacts=["output/b020step_880934.stp"]`、`export_diagnostics=["output/diagnostics/b020step_880934__out.log.1"]`，`saved_file_reloaded_and_verified=true`；`preview.jpg` 等其它文件未被移动。证据 `build/live_bug020/20261117T100224_defe4eb0/report.json`（SHA256 `c5dae447f4658c44cf54c9effbbde199a3382a1767ccd647d1002f01eca4568e`）。STEP/IGES 与用户文件归属在真实导出上闭环。

<a id="legacy-dev-003"></a>

**DEV-003（原登记）**：整理 C++ 的执行上下文、模块接口和资源由谁创建、释放，再用受影响的 SDK 构建并运行原生测试。

<a id="legacy-dev-004"></a>

**DEV-004（原登记）**：在 DEV-003 完成后，让各模块可以独立编译，并整理原生测试目录。检查构建缓存、安装、保存重载和失败回滚。

<a id="legacy-dev-005"></a>

**DEV-005（原登记）**：按工具和参数用法记录本机哪些测过、哪些没测，并注明真实环境，同步安装和能力说明。其他环境收到具体反馈再补；不要求双版本验收，也不能拿“82 工具测过”的汇总代替每种用法的兼容性测试。

<a id="legacy-dev-006"></a>

**DEV-006（原登记）**：补测会话、中断、真正并发、倾斜草图、两截面和 Creo 12 直接混合。0.3.1 还缺回调就绪的 loft、有效 UDF 和元素树、种子 directory/archive、JPEG 和图纸 PDF 的成功用例。记录完整输入、ID、几何、编辑、重载和回滚。Creo 9 的种子、筋和放样冒烟测试要有实际环境再做；新工具还须经真实 stdio MCP 测试空值、省略、非法字段、错误传递及 inspect→apply。模拟协议、原生和 WorkBuddy 结果分别记录，不能用输入被拒绝或工具总数代替成功用例，也不新增双版本发布门槛。

<a id="legacy-dev-007"></a>

**DEV-007（原登记）**：与 DEV-006 共用一份回归清单，在发布候选上执行，避免维护两套记录。包括 0.3.3 提出的 Creo 9 最小冒烟，以及新工具的空值、省略和非法字段 MCP 调用检查，逐环境标明已测、未测。外部编译通过或一个孔成功，不能代表全部运行时可用；本地 Python 直调也不能代替 MCP 协议测试。

<a id="legacy-dev-008"></a>

**DEV-008（原登记）**：查清旧清单第 5/6/7/9 项分别来自哪里、现在归哪个任务，补上对照关系。来源是 NEXT_STEPS_025 的“完善建议 5”。

<a id="legacy-dev-009"></a>

**DEV-009（原登记）**：按模块分别整理代码格式，每批完成后做回归检查，不自动增加历史问题的豁免项。2026-10-14 的历史统计为 67 条 Ruff 问题、36 个 Python 和 14 个 C++ 文件，见[历史记录](BACKLOG_COMPLETED.md)。


> 原台账日期进展（截至基点 `1cf9d3f`）已归档至 完成档案历史记录。


## 历史批次归档索引（DEV-140，2026-12-17）

以下历史条目在 DEV-140 台账轻量化改革时统一结项归档（原卡正文、历史实机记录与分段台账完整保留在 Git 标签 rchive/pre-feature-ledger-v0.87.1）：

| ID / 批次 | 优先级 | 状态 | 目标版本 | 归档索引 |
| --- | --- | --- | --- | --- |
| 历史归档：历史已发版与验收债结项（BUG） | — | 已完成（历史归档） | <=0.87.1 | 完整原卡见标签 rchive/pre-feature-ledger-v0.87.1：BUG-013, BUG-017, BUG-021, BUG-028, BUG-029, BUG-030, BUG-031, BUG-032, BUG-034, BUG-035, BUG-036, BUG-037, BUG-039, BUG-040, BUG-041, BUG-046, BUG-047, BUG-049, BUG-050, BUG-051, BUG-052, BUG-053, BUG-060, BUG-061, BUG-062, BUG-063, BUG-065, BUG-072, BUG-074, BUG-075, BUG-076, BUG-079, BUG-081, BUG-082, BUG-083, BUG-084, BUG-088, BUG-090, BUG-091, BUG-094, BUG-095, BUG-098, BUG-101, BUG-102, BUG-103, BUG-105, BUG-106, BUG-107, BUG-113, BUG-114, BUG-115, BUG-116, BUG-117, BUG-119, BUG-120, BUG-121, BUG-122, BUG-123, BUG-124, BUG-129, BUG-130, BUG-131, BUG-132, BUG-134, BUG-135, BUG-136, BUG-139, BUG-140, BUG-141, BUG-143, BUG-145, BUG-147, BUG-148, BUG-149, BUG-150, BUG-152, BUG-153, BUG-154, BUG-155, BUG-156, BUG-157, BUG-158, BUG-159, BUG-160, BUG-161, BUG-162, BUG-163, BUG-164, BUG-166, BUG-167, BUG-168, BUG-169, BUG-170, BUG-171, BUG-172, BUG-173, BUG-174, BUG-176, BUG-177, BUG-178, BUG-179, BUG-180, BUG-181, BUG-182, BUG-183, BUG-184, BUG-185, BUG-186, BUG-187, BUG-188, BUG-189, BUG-190, BUG-191, BUG-192, BUG-193, BUG-194, BUG-195, BUG-196, BUG-197, BUG-198, BUG-199, BUG-200, BUG-201, BUG-202, BUG-203, BUG-204, BUG-205, BUG-206, BUG-207, BUG-208, BUG-209, BUG-210, BUG-211, BUG-212, BUG-213, BUG-214, BUG-215, BUG-216, BUG-217, BUG-218, BUG-219, BUG-220, BUG-221, BUG-222, BUG-223, BUG-224, BUG-225, BUG-226, BUG-227, BUG-228, BUG-229, BUG-230, BUG-231, BUG-232, BUG-233, BUG-234, BUG-235, BUG-236, BUG-237, BUG-238, BUG-239, BUG-240, BUG-241, BUG-242, BUG-244, BUG-245, BUG-246, BUG-247, BUG-248, BUG-249, BUG-250, BUG-251, BUG-252, BUG-253, BUG-254, BUG-255, BUG-256, BUG-257, BUG-258, BUG-259, BUG-260, BUG-261, BUG-262, BUG-263, BUG-264, BUG-265, BUG-266, BUG-267, BUG-268, BUG-269, BUG-270, BUG-271, BUG-272, BUG-273, BUG-274, BUG-275, BUG-276, BUG-277, BUG-278, BUG-279, BUG-280, BUG-281, BUG-282, BUG-283, BUG-284, BUG-285, BUG-286, BUG-287, BUG-288, BUG-289, BUG-290, BUG-291, BUG-292, BUG-293, BUG-294, BUG-295, BUG-296, BUG-297, BUG-298, BUG-299, BUG-300, BUG-302, BUG-303, BUG-304, BUG-305, BUG-306, BUG-307 |
| 历史归档：历史已发版与验收债结项（FEAT） | — | 已完成（历史归档） | <=0.87.1 | 完整原卡见标签 rchive/pre-feature-ledger-v0.87.1：FEAT-004, FEAT-007, FEAT-009, FEAT-010, FEAT-014, FEAT-023, FEAT-029, FEAT-033, FEAT-035, FEAT-036, FEAT-037, FEAT-041, FEAT-042, FEAT-043, FEAT-044, FEAT-045, FEAT-046, FEAT-047, FEAT-049, FEAT-051, FEAT-053, FEAT-054, FEAT-055, FEAT-057, FEAT-058, FEAT-060, FEAT-061, FEAT-062, FEAT-063, FEAT-064, FEAT-066, FEAT-067, FEAT-068, FEAT-069, FEAT-070, FEAT-071, FEAT-072, FEAT-073, FEAT-074, FEAT-075, FEAT-076, FEAT-077, FEAT-079, FEAT-080, FEAT-081, FEAT-082, FEAT-083, FEAT-084, FEAT-085, FEAT-086, FEAT-087, FEAT-088, FEAT-089, FEAT-090, FEAT-091, FEAT-092, FEAT-093, FEAT-095, FEAT-096, FEAT-097, FEAT-099, FEAT-100, FEAT-102, FEAT-103, FEAT-104, FEAT-105, FEAT-106, FEAT-107, FEAT-108, FEAT-109, FEAT-110, FEAT-111, FEAT-112, FEAT-115, FEAT-116, FEAT-117, FEAT-118, FEAT-120, FEAT-121, FEAT-122, FEAT-125, FEAT-126, FEAT-127, FEAT-128, FEAT-129, FEAT-130, FEAT-131, FEAT-132, FEAT-133, FEAT-134, FEAT-135, FEAT-136, FEAT-138, FEAT-139, FEAT-140, FEAT-141, FEAT-142, FEAT-143, FEAT-144, FEAT-145, FEAT-146, FEAT-147, FEAT-148, FEAT-149, FEAT-150, FEAT-151, FEAT-152, FEAT-153, FEAT-154, FEAT-155, FEAT-156, FEAT-157, FEAT-158, FEAT-159, FEAT-160, FEAT-161, FEAT-162, FEAT-163, FEAT-164, FEAT-165, FEAT-166, FEAT-167, FEAT-168, FEAT-169, FEAT-170, FEAT-171, FEAT-172, FEAT-173, FEAT-174, FEAT-175, FEAT-176, FEAT-177, FEAT-178, FEAT-179, FEAT-180 |
| 历史归档：历史已发版与工程整理结项（DEV） | — | 已完成（历史归档） | <=0.87.1 | 完整原卡见标签 rchive/pre-feature-ledger-v0.87.1：DEV-030, DEV-031, DEV-044, DEV-051, DEV-054, DEV-056, DEV-057, DEV-058, DEV-059, DEV-063, DEV-066, DEV-067, DEV-069, DEV-070, DEV-071, DEV-074, DEV-077, DEV-078, DEV-081, DEV-082, DEV-083, DEV-090, DEV-092, DEV-094, DEV-095, DEV-096, DEV-100, DEV-101, DEV-102, DEV-113, DEV-115, DEV-116, DEV-118, DEV-119, DEV-121, DEV-122, DEV-123, DEV-124, DEV-125, DEV-126, DEV-127, DEV-128, DEV-131, DEV-132, DEV-133, DEV-134, DEV-135 |
