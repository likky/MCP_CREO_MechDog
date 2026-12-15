# 扫掠与薄壁放样（sweep / seed loft）

基线 0.78.0（BUG-289 / FEAT-167）。参数以 `creo_sweep` / `creo_new_loft_part` schema 为准。

## `sweep` 截面坐标系（section frame）规则

`sweep` 在轨迹起点处自动构造正交局部截面系 `(origin, u, v, n)`：

- **`origin`**：轨迹草图第一条实体的起点（世界坐标）。
- **`n`（法向）**：轨迹在起点处的单位切向量。
- **`u_axis`**：全局 **`+X`** 投影到与 `n` 垂直的截面平面并单位化；当 `n` 与全局 `+X` 平行（`|n · X| > 0.999`）时，自动回退为全局 **`+Y`** 在截面平面上的投影。
- **`v_axis`**：右手法则 **`v = n × u`**。

### 常见典型方向速查

| 轨迹起点切向 `n` | `u_axis` | `v_axis = n × u` | 截面矩形举例 |
|---|---|---|---|
| `+X`（如沿船长方向的艏弧起点） | `+Y`（因 `+X ∥ n`，回退 `+Y`） | `+Z` | `min:[-20, 0], max:[0, 1800]` → 向 `-Y`（船内）厚 20 mm、竖直高 1800 mm |
| `+Y` | `+X` | `-Z` | 注意 `v` 朝 `-Z`，竖直向上为负 `v` |
| `+Z`（竖直向上） | `+X` | `+Y` | `u, v` 与水平 XY 平面一致 |

- **连续折线 / 弧线轨迹**：多段首尾相接的 `polyline` / `line` + `arc` 可作为单条轨迹一次扫出 U 形圆杆（如护板 Ø60 外框，实测 `afa5d2cc…`）或曲面薄墙（实测 `e6f104df…`）。
- **与 `extrude(thin=...)` 的选型**：等高竖直折线薄墙优先用 `extrude(thin=厚度)`（无需换算 section frame）；需要沿 3D/曲线扫出圆杆或非竖直截面时用 `sweep`。

## 薄壁放样（`creo_new_loft_part`）：U 形薄环带必须拆单舷

- **症状**：把双舷 + 艏尖绕成一个闭合 U 形薄带环（如 20 mm 厚、19 m 长、7 实体在艏尖处尖角掉头）交给 `creo_new_loft_part`，若内弧在艏尖处交叉自交，Creo 的 `ProFeatureReferenceEdit` + `ProSolidRegenerate` 可能静默不重建新截面，残留原始种子棱台几何（实测 Z=[0, 30] mm）。
  - **0.78.0（BUG-289）起**：失败回执会显式给出 `blend_rebuild_status="unregenerated"`、`seed_residual_geometry=true` 与 `suggested_fix` / `affected_alternatives`。
  - **BUG-291 起**：截面存在 `SKETCH_SELF_INTERSECTION` / `SKETCH_CONTOUR_INTERSECTION` 时，在提交到 Creo 前的准入阶段即直接拒绝并点名交叉实体与拆单舷 `suggested_fix`，不再空耗 60 s。
- **正确做法**：把双舷薄环带按对称面**拆成左右单舷两个独立的闭合薄带环零件**（每舷 4 实体：外弧、艏尖封口、内弧、艉端封口，不再绕尖点掉头），各自 `creo_new_loft_part(interpolation="straight", replace_if_exists=true)` 一次成型，再在总装里组装（实测 job `78143e31…`/`761b174c…` 双舷失败 → `03337a98…`/`1f537643…`/`5b1ef9ad…` 单舷一次通过）。
- **非 XY 截面放样（`YZ` / `XZ` 平行平面族）**：
  - **FEAT-168 起**：`creo_new_loft_part` 原生支持同族平行主平面 **`XY`（沿 Z 递增）、`YZ`（沿 X 递增）、`XZ`（沿 Y 递增）**。规格书给出的沿 X 分布的竖直截面（如球鼻艏 7 个 X 截面）可直接用 `plane:"YZ"` + 严格递增 `offset` 一次建成，无需改写成水平近似或在装配里绕道旋转。
  - **多截面光滑球鼻艏配方（无回调实测）**：采用 `creo_new_loft_part(interpolation="smooth")` + `YZ` 平行截面；每个对称截面由两条闭合 `b_spline` 组成（正半曲线控制点/节点原样，负半将控制点按 Y 镜像并反序、节点按 `1-k` 反序），起终点闭合于 `Y=0`；前端收敛尖点无点截面时，用末截面微缩（如缩放 0.045）近似收口（BUG-296 起米级大坐标 B 样条自动按比例放宽容差，无需手工反复加 `geometry_tolerance_mm`；实测 job `cfa16ce…`）。
  - **双弧曲面薄墙配方（无回调实测）**：上下两缘各做 20 mm 向内偏置的单舷闭合薄带环（4 实体：外弧+艏尖封口+内弧+艉端封口），用 `creo_new_loft_part(interpolation="straight")` 建成左右舷独立零件，再在零件上切长孔并总装（实测 jobs `3ca046c4…`/`9c529cc5…` + `d4471271…`/`a9ebe792…`）。
  - **旧版本（≤0.78.0）绕行**：仅接受 XY 水平截面时，在局部 XY 坐标系按 Z 递增建好独立零件，再在总装中用 `placement="fixed"` + `rotation_matrix` 旋转对齐。
