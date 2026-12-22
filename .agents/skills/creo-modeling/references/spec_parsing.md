# 跨软件规格书解析与踩坑清单（spec_parsing）

基线 0.90.0。汇总自 23 份跨软件建模说明书（含 `REBUILD-DATA v1`、`[B-*]` 参数行、监视器支架附录 G.1–G.12、护卫舰、机械爪、蜘蛛机器人、四旋翼、万向节、指甲刀等）。

## 常见机器可读格式速查

| 格式 | 出现示例 | 关键约定与换算 |
| --- | --- | --- |
| `# ==== REBUILD-DATA v1 ====` | 六足蜘蛛机器人 | 单位 **m**、角度 **rad**！`[PART]`/`[SK] origin xd yd`/`[L]`/`[A] cx,cy,x1,y1,x2,y2,dir`/`[C] cx,cy,d`/`[X]`/`[V]`/`[MI]`/`[FI]`/`[CH]`/`[PT]`/`[END]`；落盘前一律 `×1000` 转 mm、`degrees()` 转度 |
| `[B-*]` 参数行 / 附录 I | 二爪机械臂、gripper | 单位通常为 mm；注意核对 `frame(origin, xdir, ydir)` 的法线 `n = xdir × ydir` 与 `reversed` 标志 |
| 13 元组位姿表（`MathTransform`） | 18/23 份说明书 | 单位多为 **m**，直接交给 `transform_13`（默认 `"m"`）+ `rotation_input="orthonormalize"`（见 [assembly.md](assembly.md)） |

## 基准面映射（SolidWorks / 常见规格书 vs MCP Creo）

| 规格书视角 | 常见源法向 | MCP 平面 | MCP `(u, v, normal)` | 转换规则 |
| --- | --- | --- | --- | --- |
| Front（前视） | `+Z` | `"XY"` | `(+X, +Y, +Z)` | 恒等 `(u, v)`，正拉伸 `direction="positive"` |
| Top（上视） | `+Y` | `"XZ"` | `(+X, +Z, -Y)` | **`v_mcp = -v_txt`**，正拉伸 `direction="negative"`；或直接用解析平面 `{origin, normal:[0,1,0], u_axis:[1,0,0]}` 恒等落笔 |
| Right（右视） | `+X` | `"YZ"` | `(+Y, +Z, +X)` | 核对已知点：`u_mcp` 可能为 `-u_txt`（以源件 `xdir/ydir` 为准） |

> **铁律**：开工前取一个非对称特征点验证一次 `frame -> world` 映射，写进锚点表；镜像映射（`v'=-v`）会翻转圆弧手性，`180°` 半圆弧必须在**源坐标系**定中点后再随端点一起映射。

## 跨软件高频踩坑（监视器支架 G.1–G.12 等提炼）

1. **多闭合环切除语义**：同一草图多矩形切除要确认是“同时切掉多个孔”还是“外环-内环嵌套”；与实体边界相切/重边的多矩形会触发 `[tangent]` 拒绝，需先合并为单一外轮廓或分多个 cut 特征。
2. **切除草图构造线不要穿过轮廓内部**：构造线（中心线/参考线）放在轮廓外部，或用 `construction: true` 严格标记。
3. **大半径浅弧回转失败**：例如 R76 / 14° 浅球面弧直接回转易报空；改用 `b_spline.through_points` 或 6–12 段折线（弦高误差 `< 0.001 mm`）。
4. **只面接触的凸台（先精确试建，勿盲目微伸）**：零重叠贴面凸台在 Creo 中通常可直接 `mode="add"` 并合为单实体（如机械爪 P04 5 mm 厚耳板与扫掠臂在 Y=±4 贴面精确并合 `bodies=1`）。**先按精确尺寸试建并核对 `bodies=1`**；仅当确实出现独立 body 或再生失败时才向实体内微伸 `0.2–0.5 mm`，且**凡有微伸，装配后必须跑 `check_interference` 并核对相邻配合间隙**（避免微伸挤入装配空档造成实体干涉）。
5. **弧端点舍入微缝与 180° 弧方向**：一律优先 `three_points`；相邻两弧求精确交点；默认自动焊 `<= 1e-3 mm` 微缝；删特征可能触发后续父子依赖报错，用 `feature_state(include_dependencies=true)` 预检。
6. **三种镜像层级别混用**：
   - `MirrorSolid`（镜像实体）：体数 `1 → 2`（Creo 中用镜像草图/特征或独立 body）；
   - `MirrorPattern`（镜像特征）：保持 `1` 体（同计划 `extrude`/`revolve`/`round`/`chamfer` 可用 `mirror` op 或 `extrude.mirror_plane` 展开）；
   - `MirrorComponent`（镜像组件，`det = -1`）：装配层必须另建手性相反的 `.prt`（见 [assembly.md](assembly.md)）。
7. **钣金边线法兰选错附着边**：注意核对 `bend_outside`、内外圆柱半径差等于板厚以及外缘世界坐标，不要仅凭体积接近判断方向正确。
8. **闭环扫掠截面零点基准换算**：规格书常把扫掠截面 `v=0` 定义在世界基准面（如 `Y=0`）而非轨迹起点（如 `Y=-28.46`）；`sweep` 截面原点固定在轨迹起点，须先做 `v_local = v_txt - y_start` 换算、显式传 `profile_frame`（允许 `det=-1` 自动对齐），并用回执 `sample_points_world_mm` 首点与 `bounding_box_mm` 验算（详见 [sweep.md](sweep.md)）。
9. **面草图（face-anchored）外法向与 `frame.xdir × ydir` 手性核对（0.103.0）**：SolidWorks 面草图默认拉伸方向为**面外法向**，并不保证等于 IR 的 `xdir × ydir`。遇到面草图 + `reversed` 时，先用 `ref.face.near` 与既有实体侧/相切配合件判定外法向再定 `direction`；加料后必须核对 `body_counts.connected_lumps` / `DISCONNECTED_LUMP_DETECTED` 告警、`total_surface_area_mm2` 与 `counts.surfaces`（放反形成悬空独立块时体积差极小，只有连通块数与表面积/面数能立即暴露）。

## L1–L4 验收等级与 `surface_type_summary` 对账

- **L2（常规近似重建）**：`|ΔV|、|ΔA| ≤ 1%`，包围盒六边界检查，拓扑合理。
- **L3（几何一致重建 / 钣金 / 齿轮齿距）**：`|ΔV|、|ΔA| ≤ 0.01%`～`0.05%`，面数一致，关键孔槽/齿数精确存活。
- **按面型聚合核对（FEAT-185）**：调用 `creo_inspect_model` 直接读取 **`surface_type_summary`**（如 `plane`、`cylinder`、`cone`、`torus`、`spline` 的 `count` 与 `area_mm2` 求和），不必手写脚本翻页求和；核对 `sum(area_mm2)` 等于 `total_surface_area_mm2`。
- **SolidWorks `GetBox` 总装包络对账口径（FEAT-212）**：TXT 总装包络常采用 SolidWorks `IComponent2.GetBox` 口径（各组件局部 AABB 8 角点经旋转变换后的并集），会略大于 Creo 紧致 `bounding_box_mm`（例如机械爪总装 `bounding_box_mm` Xmax 199.836 vs TXT 206.415）；对账时直接核对 **`obb_corners_bounding_box_mm`**（机械爪实测 206.4162，六边界吻合 `≤0.0022 mm`），属口径差异而非位姿错误（详见 [assembly.md](assembly.md)）。
- **过程锚点分辨**：区分「实测值」与「规格书估算值」；当 Creo 内核结果与独立积分一致而规格书表格不闭合时，记录为文档差异。
