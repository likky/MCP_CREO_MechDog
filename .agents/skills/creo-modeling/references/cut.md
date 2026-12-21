# 切除方向与镜像

基线 0.69.0。字段以 `creo_extrude` schema 和 `docs/REFERENCE_SYNTAX.md` 为准。

## 切除语义

| 参数 | 含义 |
|---|---|
| `mode="cut"` | 切除；切不到材料（草图不相交、方向反、区域已空）会失败并回滚 |
| `depth_type="through_all"` | **仅切除可用**，忽略 depth；两侧贯穿配 `direction="symmetric"` |
| `depth_type="to_next"` | 切除、长料都可用 |
| `into_material=true` | 仅切除：沿草图法向测量现有实体，自动把方向翻到有料一侧；回执 `cut_direction`。“在面上画草图往里切”就用它。与 `symmetric`、`both_sides` 互斥 |
| `both_sides=true` | 两侧对称切，等价 symmetric（depth 为总跨度），direction 保持默认 |
| `cut_side="inside"`（默认） | 去掉闭合轮廓**内部**的材料 |
| `cut_side="outside"` | 去掉轮廓**外部**、保留内部，用于裁外形 |
| `keep` | 语义别名，与 cut_side **相反**：`keep="inside"` 等于 `cut_side="outside"` |

- 成功的切除回执里有 `material_removed_mm3`，可直接对锚点表。
- 只切多实体中的一个：`scope={kind:"bodies", body_ids:[N]}`。
- **闭合 `b_spline` 切除**：Creo 10 对精确闭合 B 样条执行 `extrude(mode="cut")` 易报 `ProFeatStatus=6` 零去料；若允许折线近似，直接在 `b_spline` 上设 `approximation_segments`（如 `20`–`32`）或在 `extrude` 上设 `b_spline_cut_approximation_segments`。
- **零去料排查与 `start_offset` 优先（`FEAT-184` / `BUG-313`）**：若在远端偏置面（如 `YZ` `offset=-254`）执行深盲切遇到 `CUT_MATERIAL_REMOVED_MM3=0.0` 且 `ProFeatStatus=0`，先读失败回执 `cut_geometry_context` 里的 `feature_extent_mm` 与 `extrude_tree_readback`（`pro_e_std_direction`/`pro_e_std_matrlside`）；若重叠曲面/圆角区域发生盲切布尔漏切，优先改为从中心基准面（`offset=0`）配合 `start_offset` + 较短 `depth` 切除，既直观又稳定。

## 镜像

- **同一 plan 内**：`mirror` op 引用同 plan 的坐标拉伸（`references=[{"kind":"feature","label":"<extrude>"}]`），或在拉伸上写 `mirror_plane`，会自动展开成“镜像草图 + 拉伸”。**对称的坑/孔把原特征和镜像放在同一 plan 里**，省一次提交。注意：0.69.0–0.70.0 中 `mirror_plane` 仅支持主平面草图（XY/XZ/YZ），面坐标系/偏置平面草图在低版本直接两面各切一刀（BUG-280 起支持非主平面草图反射）。
- **跨任务已保存的拉伸特征**：**0.70.0 起**可直接用 `mirror` op（`references=[{"kind":"feature","label":"<extrude>"}]`）跨任意平面镜像面（主/偏置/斜/三点基准面或平面实体面）精确反射草图并重放拉伸（回执标注 `implementation="solid_extrude_mirror_replay"`、`feature_level_mirror=false`、`mirror_expanded=true`）。**0.69.0** 不支持跨任务镜像实体特征，须用整件镜像 `{kind:"part"}` 或手动重建对称草图。
- **同计划内 `revolve` 特征镜像（0.90.0 / FEAT-184）**：`mirror` op 现在可展开同计划无约束坐标草图且使用中心线或 `sketch_points` 轴的 `revolve` 特征（单平面反射 `det=-1` 时自动翻转 `positive↔negative` 旋转方向及单侧 `thin_side`）。
- 展开或重建得到的是几何等价，特征树里**没有镜像特征**；规格书要求树结构时须在交付中声明。
- **`extrude.mirror_plane` 首次实测（0.72.0，P02 双浅坑，job `031615b0…`）**：源草图用解析平面 `origin=[0,0.5,0] / normal=[0,1,0] / u_axis=[1,0,0] / v_axis=[0,0,-1]`，拉伸写 `mode="cut", direction="symmetric", depth=0.2, mirror_plane="XZ"`。执行器**在提交前就展开**成 4 个 op（`request.json` 里已看不到 `mirror_plane`）：
  - `p02_pit` + `p02_pit_cut`（原刀）
  - `p02_pit_mir` + `p02_pit_cut_mir`（镜像草图：`origin=[0,-0.5,0]`、`normal=[0,-1,0]`、`u_axis=[1,0,0]`、`v_axis=[0,0,1]`，即原点翻面 + **v 轴取反**）
  
  实测两刀各 −38.8515 mm³（合计 −77.7030），几何完全正确；代价是**特征树多一个切除特征、少一个镜向特征**（面数/特征数与"真镜向"不同），规格书点名字特征时会露馅。
- **对称浅坑/凸台的省事写法**：`depth` 用**总跨度**（本次 0.2 即每面 0.1），不必手算单侧深度；回读 `material_removed_mm3` 逐刀对账即可。若两刀体积差 > 1e-4 mm³，说明源草图法向没落在材料中面上。

## 切除量怎么估（哪套公式会失效）

- **有弯折的区间不能用「轮廓面积 × 平均料厚」**：P02 钩部通槽跨 z=−48.2…−58.9，−55 之后板已卷成 J 钩、料厚方向不再是 Y，规格书按平均料厚 1.52 估 76.3 mm³，Creo 按真实几何切出 **58.61**（−23%）。凡是切除轮廓跨过折弯/圆角/变厚区，一律以实测 `material_delta_mm3` 为准，估算法只用来判量级。
- **动作顺序会改变切除量，必须在报告里声明**：P02 的棱边斜口若排在 R0.5 圆角之后，只在**已圈圆的棱边**上削掉 **1.61 mm³**；若排在圆角之前（锐边上）能切到规格书写的 2.08，但切口边缘也会进入圆角候选。两种顺序都可行，差 0.47 mm³，交付时要写明选了哪种、与锚点差多少。
- 通用校验：`Σ material_delta_mm3`（按工序累加）应与 `creo_get_mass_properties` 的体积逐段闭合到 1e-3 mm³；对不上时先怀疑某刀切在空区或被前序特征吞掉，而不是先怀疑内核。
