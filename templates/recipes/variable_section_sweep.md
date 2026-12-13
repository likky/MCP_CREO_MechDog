# Variable-Section Sweep Recipe (`sweep` / `creo_execute_ir`)

> Lazy-loaded recipe for open/closed surface sweeps and variable-section workflows.
> Query live capability limits via `creo_capabilities(category='surface')`.

## 1. Key Modeling Rules
- **Trajectory**: one open or closed sketch / spatial curve (`{kind: "curve", id: N}`).
- **Section frame**: local `(u, v)` coordinates lie perpendicular to the trajectory start tangent.
- **Surface vs Solid**: set `mode="surface"` for open profile walls, then cap with `surface_fill` + `quilt_merge` + `solidify`, or use `thicken` for constant-thickness shells.
- **Varying cross-sections**: when section profile changes along the spine, use multi-section `surface_loft` with 2–8 guide trajectories.

## 2. Standard `creo_execute_ir` JSON Example
```json
{
  "schema_version": "creo-ir/1.0",
  "units": "mm",
  "model_name": "sweep_duct_demo",
  "nodes": [
    {
      "id": "traj",
      "type": "sketch",
      "plane": "XZ",
      "offset": 0.0,
      "entities": [
        {"type": "line", "name": "t0", "start": [0, 0], "end": [40, 0]},
        {"type": "arc", "name": "t1", "center": [40, 20], "radius": 20, "start_angle": -90, "end_angle": 0}
      ]
    },
    {
      "id": "duct_wall",
      "type": "sweep",
      "trajectory": "traj",
      "mode": "surface",
      "section": {
        "entities": [
          {"type": "circle", "name": "c0", "center": [0, 0], "radius": 10.0}
        ]
      }
    },
    {
      "id": "duct_solid",
      "type": "thicken",
      "quilt": {"kind": "quilt_feature", "label": "duct_wall"},
      "thickness": 2.0,
      "side": "positive"
    }
  ]
}
```

## 3. Topological Selector (`semantic_ref`) Pattern
Target the swept end rim edge or outer cylindrical surface cleanly without guessing raw IDs:
```json
{
  "surface": {
    "kind": "semantic_ref",
    "target": "surface",
    "normal": [0.0, 0.0, 1.0],
    "bbox_mm": {"min": [-12.0, -12.0, 19.0], "max": [12.0, 12.0, 21.0]}
  }
}
```
