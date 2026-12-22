# 复杂建模实战经验精选（creo-modeling）

> 本文档只保留**代码校验无法自动拦截的建模策略**（基线 `v0.99.0`）。更早版本（`0.70.0`–`0.96.0`）的逐轮复盘流水账已归档至 Git 标签 `archive/pre-docs-cleanup-v0.96.1`。

## 1. 草图与回转策略

- **回转（revolve）浅弧/窄槽首选草图内 `centerline`**：在同一草图中显式画出 `centerline` 作为回转轴，并用 `axis: {"type": "centerline"}`（或按规范填 `sketch_points` 的 `start_mm`/`end_mm`），避免基准轴偏移误差。
- **单平面复杂轮廓优先拆步**：同一草图里嵌套过多相交/相切子环时，拆分为“外轮廓加料 + 内腔/槽口切除”，能显著降低再生失败与端点焊接漂移。
- **圆弧切点优先 `three_points`**：`Arc` 在 `center/radius/angles` 出现微小端点偏差时，按 `profile_diagnostics` 提示改用 `three_points`（显式起/中/终点）可彻底消除缝隙。

## 2. 扫描（sweep）与螺旋扫掠（helical_sweep）

- **螺旋花纹/斜筋用 `frame_mode="constant_normal_follow_axis"`**：绕轴螺旋扫掠默认固定法向会让远离轴线的截面外飘；启用 `constant_normal_follow_axis` 并设置合适 `twist_segments`（如 4–8 段）可保证端面平齐且径向贴合（多段内部接缝会自动引入 `<=0.02 mm` 轴向微重叠以防共面再生失败）。
- **显式钉死 0° 基准**：需要与后续 `axis_pattern` 或 `mirror` 对齐时，给 `helical_sweep` 传 `start_direction`，并核对回执中的 `profile_frame_base_u_axis`/`profile_frame_base_v_axis`/`local_u_axis`/`start_point_mm`。
- **扫掠截面方向检查**：首特征或复杂轨迹扫掠后，先查 `sweep_geometry.section_frame` 与 `sample_points_world_mm` 确认截面在世界坐标中的真实落位，再叠下游特征。

## 3. 切除、布尔与特征编辑

- **切穿与偏移优先显式留余量**：通孔/通槽切除用 `through_all` 或在起止面外各留 `>=1 mm` 偏置，避免精确共面引发零去料或残膜；必要时结合 `extrude.start_offset`。
- **先成型主体再切细部**：先完成大体积加料与主腔体，再做局部槽/孔/筋，最后统一倒角/圆角；遇到 `feature_state(action="delete")` 重建时默认会自动清理孤立空体。

## 4. 圆角与倒角

- **批量圆角/倒角前先 `dry_run=true`**：大批量选边（尤其含内凹台阶或相邻圆弧）先预检，重点看 `round_size_reaches_arc_radius`、`concave_chamfer_exceeds_step_width` 与 `duplicate_circle_pairs`。
- **善用 `edge_filter.convexity` 与 `on_reference_failure="skip_failed"`**：用 `convexity: "convex" | "concave"` 精确隔离内外边；多面角非对称倒角优先 `chamfer_type="distance_angle"` + `reference_mode="sequential"` + `angle_reference="auto_planar_neighbor"`。
- **内凹超大倒角/变截面过渡改用 `revolve(mode="cut")` 或扫掠切除**：当倒角尺寸接近环形台阶径向宽度时，原生倒角极易失真或失败，直接旋转切除更稳。

## 5. 放样、曲面与免回调替代

- **无常驻回调（`loft` 不可用）时的替代路线**：简单变径回转体直接用 `revolve(mode="add")`（一次通过 `creo_execute_plan`），多截面异形体优先看内置种子库（`creo_list_seeds`）或调用 `creo_callback_status(enable_autostart=true)` 启用常驻回调。
- **开放面组封口再实体化**：检查 `quilt_closure` 确认所有开放边已封闭后，再执行 `surface_merge` + `solidify`。

## 6. 装配、位姿与视觉自检

- **跨软件位姿矩阵约定**：外部说明书给出列向量变换 `P_root = A · P_local + T` 时，必须设 `rotation_convention="column"`；若直接提供 13 元组，优先用 `AssemblyPose.transform_13`（注意单位默认 `"m"`）。
- **严禁负行列式镜像矩阵**：若 `det(R) ≈ -1`（`CHIRAL_MIRROR_TRANSFORM`），不能靠装配位姿强行镜像，必须另建镜像零件 `.prt` 后再装配。
- **装配与复杂零件必做多视角视觉自检**：按 [visual_check.md](visual_check.md) 导出正交 + 等轴测 JPEG，结合 `mass_properties`、`bounding_box`、`surface_type_summary` 与 `check_interference` 联合验证。

## 7. 代表性复杂项目实战备忘

- **四旋翼无人机（11 件 / 24 实例，v0.99.0 实战 → v0.100.0 已修复并并入对应手册）**：
  - **跨软件 13 元组位姿直接摄入（已并入 `assembly.md`）**：`assemble_component` 直接传 `transform_13` 原值 + `transform_13_length_unit="m"` + `rotation_input="orthonormalize"`，无需手工转置；用 R 不对称实例的规格书判别点验算全局坐标。
  - **大半径凹圆角退化（已并入 `round.md`，v0.100.0 `BUG-333` 已拦截）**：对向凹谷 R177.8 导致圆角面重叠退化、STL 断链与切槽零去料误报；0.100.0 起 `dry_run` 报 `concave_fillet_overlap_risk`、`round` 落地自检质量属性与面求值、STL 失败附带断链锚点与排障提示。
  - **`body_pattern`（flex_move）多实例修复（v0.100.0 `BUG-334` 已修复）**：0.99.0 及以前因未快照原体面列表导致 `b1→b2→b3` 指数翻倍报 `unregenerated`；0.100.0 已按组快照原体面列表修复，极复杂多特征体仍可退特征级 `axis_pattern`。
  - **`round` 孪生边（已并入 `round.md`，v0.100.0 `BUG-335` 已收紧容差）**：0.100.0 起 2.54 厚板 R1.26 不再误报 `degenerate_full_round`；等半径满板厚开放端面直接用 `full_round` edge-pair。
  - **`edge_filter` 长度扩窗（已并入 `round.md`，v0.100.0 `FEAT-215` 已增强回执）**：默认 `tolerance_mm=0.05` 双向扩窗，0.100.0 回执直出 `tolerance_mm`/`effective_length_window_mm`/`matched_length_range_mm`。
  - **无图装配自检（已并入 `visual_check.md`）**：AI 无法看图时用 `creo_inspect_model(section="component_bounds")` 紧 AABB + 判别点验算替代视觉看图。
  - **回转体与扫掠机身**优先检查 `axis_auto_reordered` 回执。
- **H-845 斯图尔特平台（精密法兰与多面角倒角）**：环形台阶内凹倒角先核对 `radial_step_width_mm`，六角/多边形斜面倒角用 `distance_angle` + `sequential` 逐边指定邻面。
- **火星车结构原型（17 零件 / 4 装配）**：轮胎人字花纹采用 `helical_sweep(constant_normal_follow_axis, points_per_turn=32, twist_segments=6)`（实测体积误差 `-0.024%`、质心误差 `<=0.001 mm`）+ `axis_pattern` + 同计划 `mirror` 一次成型；P14 `cup` 等自洽 TXT 坐标直接按原值执行无需手工重推；T PIPE 等径双圆柱相贯 R3 用 `adjacent_surface_types=["cylinder","cylinder"]` + `exclude_tangent_edges=true` + `propagate_tangent_chain=true` 一次过；跨零件装配走 `rotation_convention="column"`、`placement="fixed_with_constraints"`（保留配合且零漂移）与 `obb_corners_bounding_box_mm` / `check_interference` 闭环核验。

- **简易机械爪夹具（11 零件 / 25 实例，v0.101.0 实战 → v0.102.0 已修）**：
  - **`sweep` 起扫端反转与 `profile_frame`（已并入 `sweep.md`，v0.102.0 `BUG-337` 已修）**：0.102.0 起 `profile_frame_alignment.applied=false` 直接失败回滚并报出实际 `section_frame` 与 `trajectory_reversed`；≤0.101.0 须人工核对 `section_frame.origin`、`applied=true` 与 `sample_points_world_mm`。
  - **贴面凸台先精确试建（已并入 `spec_parsing.md`）**：耳板 5 mm 与扫掠臂 Y=±4 贴面精确并合 `bodies=1`；盲目微伸 0.25 mm 挤入 8 mm 连杆空档导致 50.80 mm³ 干涉，去微伸后 0 干涉。
  - **`full_round` 选边与多组（已并入 `round.md`，v0.102.0 `FEAT-222` 已支持）**：0.102.0 起支持 `edge_filter`、2k 对称孪生边自动配对与多组 `references[]`；≤0.101.0 需先查边 id 再分 job 提交。
  - **`probe_points` compact 与装配支持（已并入 `visual_check.md`，v0.102.0 `BUG-338`/`FEAT-221` 已修）**：0.102.0 起支持装配体根坐标系跨组件探点（带 `hit_components`）并在 compact 直出结果；≤0.101.0 仅支持 part 且需 `detail="full"` 读取。
  - **零件 `replace_if_exists` 后刷新装配（已并入 `assembly.md`，v0.102.0 `FEAT-220` 已支持）**：0.102.0 起可用 `creo_regenerate(reload_components=true, rebind_by_name=true)` 或 `component_source_overrides` 原地重绑新 `model_id`，`creo_new_assembly` 亦支持 `replace_if_exists=true`。
  - **SolidWorks GetBox 包络对账（已并入 `spec_parsing.md` / `assembly.md`）**：总装跨软件包络核对 `obb_corners_bounding_box_mm`（六边界吻合 ≤0.0022 mm）。
