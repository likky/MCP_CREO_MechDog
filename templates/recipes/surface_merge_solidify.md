# Surface Merge & Solidify Recipe (`surface_trim` / `quilt_merge` / `solidify`)

> Lazy-loaded recipe for trimming quilts, merging intersecting/touching quilts,
> and solidifying closed volumes or cutting existing solids.
> Query live capability limits via `creo_capabilities(category='surface')`.

## 1. Key Modeling Rules
- **Trim (`surface_trim`)**: specify `target` (`{kind: "quilt_feature", label: "..."}`), `tool` (quilt, datum plane, or curve), and **exactly one** of `keep_near_point=[x, y, z]` (preferred for plane/quilt tools) or `keep_side="one"|"two"` (required for curve tools).
- **Merge (`quilt_merge`)**: join intersecting or boundary-touching quilts sequentially into one closed quilt before `solidify(mode="add")`.
- **Solidify (`solidify`)**:
  - `mode="add"`: turns a closed quilt into solid volume.
  - `mode="cut"`: trims an existing solid body with an open quilt or datum plane.
- **Thicken (`thicken`)**: converts a single open quilt into a constant-thickness wall (`side="positive"|"negative"|"symmetric"`).

## 2. Standard `creo_execute_ir` JSON Example
```json
{
  "schema_version": "creo-ir/1.0",
  "units": "mm",
  "model_name": "quilt_solidify_demo",
  "nodes": [
    {
      "id": "base",
      "type": "box",
      "width": 60.0,
      "depth": 40.0,
      "height": 20.0
    },
    {
      "id": "cut_sk",
      "type": "sketch",
      "plane": "XZ",
      "offset": 0.0,
      "entities": [
        {"type": "arc", "name": "a0", "center": [0, 35], "radius": 25, "start_angle": 210, "end_angle": 330}
      ]
    },
    {
      "id": "cut_quilt",
      "type": "extrude",
      "sketch": "cut_sk",
      "mode": "surface",
      "direction": "symmetric",
      "depth": 50.0
    },
    {
      "id": "trim_top",
      "type": "solidify",
      "quilt": {"kind": "quilt_feature", "label": "cut_quilt"},
      "mode": "cut",
      "flip": false
    }
  ]
}
```

## 3. Topological Selector (`semantic_ref`) Pattern
Select the trimmed top face or boundary edges robustly after `solidify`:
```json
{
  "edge": {
    "kind": "semantic_ref",
    "target": "edge",
    "bbox_mm": {"min": [-31.0, 19.0, 9.0], "max": [31.0, 21.0, 21.0]}
  }
}
```
