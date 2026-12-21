# Surface Trim, Quilt Merge & Solidify Repair

## 1. Surface Trim (`creo_surface_trim`)
- `target`: one quilt (`{kind: "quilt", id: N}` or `{kind: "quilt_feature", label: "..."}`).
- `tool`: one quilt, one datum plane, or one curve (`{kind: "curve", id: N}`, e.g. a projected curve on the target quilt).
- Specify **exactly one** of `keep_near_point` or `keep_side`:
  - `keep_near_point=[x, y, z]` (mm, preferred for plane/quilt tools): projected onto the target quilt; signed distance to the tool chooses the kept side. Points within `0.001 mm` of the cut line are refused before feature creation. Not supported for curve tools.
  - `keep_side="one" | "two"`: required for curve tools (`kept_side_basis.side_reference="curve_direction"`).

## 2. Quilt Merge (`creo_quilt_merge`) & Solidify (`creo_solidify`)
- Merge intersecting or boundary-touching quilts into one closed quilt before `creo_solidify(mode="add")`.
- Use `creo_solidify(mode="cut")` with a datum plane or quilt to trim a solid body.
- Use `creo_thicken` when a single open quilt should become a constant-thickness wall (`side="positive" | "negative" | "symmetric"`).

## 3. Stale Solidify Body Repair (`creo_redefine_solidify_body`)
- Use when an existing solidify/patch feature self-locks with stale `PRO_E_BODY_SELECT` (`PRO_REF_INVALID`) and fails regeneration.
- Pass `feature` (id or name from `creo_inspect_model`) and `body_strategy`:
  - `"existing"` (default): rebind to the active solid body.
  - `"body_id"`: rebind to explicit `body_id`.
  - `"new"`: switch `PRO_E_BODY_USE` to `NEW` to materialize a fresh body.
- Any failure rolls back to the saved checkpoint without leaving the model dirty.

## Extended IR & Semantic Ref Example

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
