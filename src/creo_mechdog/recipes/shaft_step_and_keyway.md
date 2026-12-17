# 台阶轴与键槽零件族配方（`creo_execute_plan` / `creo_execute_ir`）

适用：光轴、台阶轴、带平键槽（键 seat）的传动轴、轴端倒角/过渡圆角。
全部操作走 `creo_execute_plan(operations=[...])`，一次提交完成建模、切除与修饰；无需单独调用 `creo_round` / `creo_chamfer`。

## 1. 建模顺序

1. **定轴系**：轴线沿 **X** 时，用 `datum_axis` 取 Y、Z 两个基准面交线（`references=[{"kind":"datum_plane","axis":"y"},{"kind":"datum_plane","axis":"z"}]`）；轴线沿 **Z** 时取 X、Y 交线（见 `flange_and_bolt_hole_pattern`）。
2. **轴向剖面草图**：在 `"XZ"` 主平面画闭合 `polyline` 台阶轮廓；XZ 平面 `(u,v) = (X, Z)`，即 `u` 为轴向位置、`v` 为半径（必须 `v >= 0`）。`closed: true` 时**不要重复写首点**，系统自动沿 `v=0` 闭合出轴线边。
   - 关键约束：**沿回转轴的边必须是一条完整直线**（不要把轴线边拆成多段共线线段，否则 Creo 报 `unregenerated`；0.82.0+ 会以 `REVOLVE_AXIS_COLLINEAR_SPLIT` 预检拒绝）。
   - 台阶轴优先用**单个闭合轮廓 + 一次 `revolve`**，不要拆多个不同轴段的回转体再布尔合并。
3. **回转成体**：`revolve(angle=360, mode="add", axis={"kind":"datum_axis_feature","label":"shaft_axis"})`。
4. **键槽切除**：在键槽所在半径侧画矩形草图，沿径向切到轴面。台阶轴半径 `R`、键槽深度 `d` 时：
   - 键槽在 **+Z 侧**：草图 `plane="XY"`、`offset=R-d`（XY 平面的 `offset` 是全局 Z 坐标），矩形覆盖键槽轴向长度 `L` 与宽度 `W`；`extrude(mode="cut", direction="positive", depth=R+d+余量)`（从槽底 `Z=R-d` 向 +Z 切穿轴面）。
   - 键槽在 **-Z 侧**：`direction="negative"`，草图放在 `Z=R-d` 的负侧对应平面（或翻转法向的解析平面），并用 `dry_run`/首件体积核对切除量。
   - 键槽底为平面、两侧为竖直面；如需圆底键槽，把矩形换成 `slot` 或加圆弧闭合轮廓。
5. **轴端倒角 / 台阶圆角**：用 `edge_filter` 按几何位置选边，不要依赖会随重建重编号的裸边 id。
   - 端面外圆：`near_point_mm`（如 X=0 端面顶点 `[0,0,10]`）+ `curve_type="arc"` + `merge_same_circle=true` + `expected_count=1` + `expected_count_mode="closest"`。
   - 圆角先用 `round(dry_run=true, ...)` 看 `precheck` 与 `edge_filter_matches[].matched_count`，再正式提交。

## 2. 标准 `creo_execute_plan` 示例

轴总长 70：X∈[0,25] 半径 10，X∈[25,45] 半径 15，X∈[45,70] 半径 8；
键槽位于 +Z 侧 X∈[4,20]、宽 6、槽底 Z=7（深 3）：

```json
{
  "model_name": "step_shaft_keyway",
  "replace_if_exists": true,
  "response_detail": "summary",
  "wait_seconds": 25,
  "operations": [
    {
      "op": "datum_axis",
      "label": "shaft_axis",
      "references": [
        {"kind": "datum_plane", "axis": "y"},
        {"kind": "datum_plane", "axis": "z"}
      ]
    },
    {
      "op": "sketch",
      "label": "sk_shaft",
      "plane": "XZ",
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "polyline",
          "name": "profile",
          "closed": true,
          "points": [
            [0, 0], [0, 10], [25, 10], [25, 15],
            [45, 15], [45, 8], [70, 8], [70, 0]
          ]
        }
      ]
    },
    {
      "op": "revolve",
      "label": "shaft",
      "sketch": "sk_shaft",
      "axis": {"kind": "datum_axis_feature", "label": "shaft_axis"},
      "angle": 360,
      "mode": "add"
    },
    {
      "op": "sketch",
      "label": "sk_keyseat",
      "plane": "XY",
      "offset": 7,
      "entities": [
        {"type": "rectangle", "name": "key_rect", "min": [4, -3], "max": [20, 3]}
      ]
    },
    {
      "op": "extrude",
      "label": "keyseat",
      "sketch": "sk_keyseat",
      "depth": 5,
      "direction": "positive",
      "mode": "cut"
    },
    {
      "op": "chamfer",
      "label": "end_chamfer",
      "size": 1.0,
      "references": [
        {
          "edge": {
            "kind": "edge_filter",
            "near_point_mm": [0, 0, 10],
            "curve_type": "arc",
            "merge_same_circle": true,
            "expected_count": 1,
            "expected_count_mode": "closest"
          }
        }
      ]
    }
  ]
}
```

## 3. 验收与常见自愈

- **几何锚点**（先按解析式估算，再与回执对账）：
  - 轴本体体积 `π·(25·10² + 20·15² + 25·8²) = 11100π ≈ 34872 mm³`；
  - 键槽切除量约 `L·∫_{-W/2}^{W/2}(√(R²-y²) - (R-d))dy`（示例约 270 mm³，实测以 `material_removed_mm3` 为准）；
  - 包络应为 `X∈[0,70]`、`Y,Z∈[-15,15]`；核对 `creo_execute_plan(response_detail="summary")` 顶层的 `volume_mm3`、`bounding_box_mm`、`center_of_gravity_mm` 与 `saved_file_reloaded_and_verified=true`。
- **单件单实体**：优先单个 `revolve` 轮廓；若必须分段，后段用 `revolve(mode="add")` 同轴叠加，不要 `new_body=true` 留下多实体。
- **键槽切不到料**：检查 `offset` 是否为全局 Z 坐标（`XY -> Z`、`YZ -> X`、`XZ -> Y`）；`extrude` 的 `direction="positive"` 沿草图法向（XY 为 +Z）。
- **复杂倒角/圆角**：`chamfer(chamfer_type="d1_d2")` 必须同时给 `distance_1`、`distance_2` 与 `reference_surface`；`reference_mode="sequential"` 时才允许每组自带 `reference_surface`。
- **草图求解**：规则台阶轮廓直接写 JSON；含 `b_spline` 时保持 `dimensioning="auto"`，**不要**写 `"autodim"`。三点弧优先 `three_points`，避免 180° 半圆弧方向歧义。
