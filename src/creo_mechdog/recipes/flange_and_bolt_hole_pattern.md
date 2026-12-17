# 法兰盘与螺栓孔阵列零件族配方（`creo_execute_plan` / `creo_execute_ir`）

适用：圆盘法兰、带中心通孔/凸台的法兰、PCD 螺栓孔圆周阵列、矩形螺栓孔网格、孔口倒角/圆角。
所有特征可直接放进**同一个 `creo_execute_plan`**，一次保存并重载校验。

## 1. 建模顺序

1. **盘体**：`sketch(plane="XY")` 画外圆 `circle` → `extrude(mode="add", depth=板厚)`。
2. **中心孔**：优先用 `sketch` 圆 + `extrude(mode="cut", direction="negative", depth=板厚)`（草图放在顶面 `offset=板厚`，从顶面切到底面）。也可用 `hole` op：
   - `placement={"kind":"point_on_face","point_mm":[0,0,板厚],"normal":[0,0,1]}`，或
   - `placement={"kind":"feature_face","feature":"盘体label","face":"top"}` + `reference1/reference2` + `offset1/offset2`。
3. **螺栓孔 leader**：只画**一个**孔并切成实体特征（`extrude(mode="cut")`），供 `axis_pattern` 作 leader。
4. **基准轴**：轴线沿 Z 时 `datum_axis(references=[{"kind":"datum_plane","axis":"x"},{"kind":"datum_plane","axis":"y"}])`。
5. **圆周阵列**：`axis_pattern(leader="bolt_leader", axis={"kind":"datum_axis_feature","label":"z_axis"}, count=n, increment_deg=360/n, regen_method="general")`。
   - `count` **包含 leader 本身**（示例 count=6、increment=60 共 6 个孔）。
   - leader 必须是实体特征：**不能**用 `sketch`、`datum_*` 或独立 `round`/`chamfer` 作 leader（圆角/倒角 leader 会返回 `AXIS_PATTERN_UNSUPPORTED_LEADER`）。对称的孔口倒角请直接用 `edge_filter` 一次选中全部圆边。
   - 同一 plan 中 `datum_axis` 即使写在 leader 之后，只要不依赖 leader，FEAT-173 起 `axis_pattern` 会自动把它重排到 leader 之前（回执 `axis_auto_reordered=true`）。
   - 孔实例相互重叠或与凸台相交时保持 `regen_method="general"`（默认）；`"identical"` 在重叠时会产生非流形壳并虚增体积。
6. **矩形网格**：2D `linear_pattern` 用 `direction=[1,0,0] + spacing + count` 与 `direction2=[0,1,0] + spacing2 + count2` 一起给出；缺任意一个第二方向字段都会被拒。`skip_instances` 可跳过不需要的 1-based 实例序号（>=2）。

## 2. 标准 `creo_execute_plan` 示例

外径 Ø120（R60）、厚 12；中心通孔 Ø50（R25）；6×Ø8 螺栓孔均布于 PCD Ø90（R45）：

```json
{
  "model_name": "flange_pcd6",
  "replace_if_exists": true,
  "response_detail": "summary",
  "wait_seconds": 25,
  "operations": [
    {
      "op": "sketch",
      "label": "sk_disc",
      "plane": "XY",
      "entities": [
        {"type": "circle", "name": "outer", "center": [0, 0], "radius": 60}
      ]
    },
    {"op": "extrude", "label": "disc", "sketch": "sk_disc", "depth": 12, "mode": "add"},
    {
      "op": "sketch",
      "label": "sk_bore",
      "plane": "XY",
      "offset": 12,
      "entities": [
        {"type": "circle", "name": "bore", "center": [0, 0], "radius": 25}
      ]
    },
    {
      "op": "extrude",
      "label": "center_bore",
      "sketch": "sk_bore",
      "depth": 12,
      "mode": "cut",
      "direction": "negative"
    },
    {
      "op": "sketch",
      "label": "sk_bolt",
      "plane": "XY",
      "offset": 12,
      "entities": [
        {"type": "circle", "name": "bolt", "center": [45, 0], "radius": 4}
      ]
    },
    {
      "op": "extrude",
      "label": "bolt_leader",
      "sketch": "sk_bolt",
      "depth": 12,
      "mode": "cut",
      "direction": "negative"
    },
    {
      "op": "datum_axis",
      "label": "z_axis",
      "references": [
        {"kind": "datum_plane", "axis": "x"},
        {"kind": "datum_plane", "axis": "y"}
      ]
    },
    {
      "op": "axis_pattern",
      "label": "bolt_holes",
      "leader": "bolt_leader",
      "axis": {"kind": "datum_axis_feature", "label": "z_axis"},
      "count": 6,
      "increment_deg": 60,
      "regen_method": "general"
    }
  ]
}
```

## 3. 孔口倒角 / 圆角与验收

- 孔口（或外圆棱）倒角用 `edge_filter` 的 `near_point_mm` + `curve_type="arc"` + `merge_same_circle=true` 锁定单个圆边；先 `dry_run=true` 检查 `edge_filter_matches[].matched_count`，再正式提交。`expected_count_mode="closest"` 时必须同时给 `expected_count`。
- 整圆在 Creo 中常被拆成两段半圆弧：`merge_same_circle=true` 或 `geometry_selector` + `full_circle=true` 处理；不要裸传两段弧 id 当两条边。
- **体积锚点**：示例 `V = π·(60² − 25²)·12 − 6·π·4²·12 = 34548π ≈ 108536 mm³`。对账 `result.volume_mm3` 与 `material_removed_mm3`；若阵列后体积只减了 1 个孔，说明 leader 选错或阵列失败。
- **孔位核对**：`creo_inspect_model(model_id, detail="full", section="surfaces", surface_filter={"type":"cylinder","radius_mm":4.0,"axis":[0,0,1],"axis_tolerance_deg":0.5})` 可筛出全部螺栓孔圆柱面；圆柱面 `axis_start_mm` / `axis_end_mm` / `axis_span_mm` 可用于确认孔位与贯穿方向。孔心不要读面参考系 `origin`（它是 surface_frame，可能偏离孔位）。
- **常见失败自愈**：
  - 阵列方向反了/漏孔：检查 `datum_axis` 是否确实过圆心（两基准面方向是否正确），以及 `increment_deg` 正负；
  - `AXIS_PATTERN_UNSUPPORTED_LEADER`：leader 改回实体切除 `extrude` 或 `hole`，不要用 `round`/`chamfer`；
  - 孔切在空区：确认草图 `offset` 是全局坐标（XY 的 `offset` 即 Z 高度）。
