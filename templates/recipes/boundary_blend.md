# Boundary Blend Surface Recipe (`surface_loft` / `creo_execute_ir`)

> Lazy-loaded recipe for complex freeform boundary-blend surfaces.
> Query live capability limits via `creo_capabilities(category='surface')`.

## 1. Key Modeling Rules
- **Sections (1st direction)**: 2–32 ordered sketches, spatial curves (`{kind: "curve", id: N}`), or quilt boundary edges (`{kind: "edge", id: N}`).
  - 2 sections: `interpolation="straight"` (ruled) or `"smooth"`.
  - 3+ sections: `interpolation="smooth"` required.
- **Guides (2nd direction)**: optional 2–8 distinct sketches/curves/edges (every guide must intersect every section once within 0.5 mm).
- **Boundary Conditions (`element_tree` route)**: `'free'` or `'tangent'` (on `first_section` / `last_section` quilt boundary edges).
- **Creo 10 note**: For `element_tree` limitations on release 42, use `creation_route="resident_panel"` or `creo_surface_fill` / `creo_new_loft_part` depending on geometry topology.

## 2. Standard `creo_execute_ir` JSON Example
```json
{
  "schema_version": "creo-ir/1.0",
  "units": "mm",
  "model_name": "freeform_patch_demo",
  "nodes": [
    {
      "id": "sec_1",
      "type": "sketch",
      "plane": "XY",
      "offset": 0.0,
      "dimensioning": "autodim",
      "geometry_tolerance_mm": 0.001,
      "entities": [
        {"type": "spline", "name": "s1", "points": [[-30, 0], [0, 8], [30, 0]]}
      ]
    },
    {
      "id": "sec_2",
      "type": "sketch",
      "plane": "XY",
      "offset": 40.0,
      "dimensioning": "autodim",
      "geometry_tolerance_mm": 0.001,
      "entities": [
        {"type": "spline", "name": "s2", "points": [[-30, 0], [0, 16], [30, 0]]}
      ]
    },
    {
      "id": "patch",
      "type": "surface_loft",
      "sections": ["sec_1", "sec_2"],
      "interpolation": "straight"
    }
  ]
}
```

## 3. Topological Selector (`semantic_ref`) Pattern
When referencing generated quilt edges or faces in downstream rounds, trims, or tangency constraints, prefer `semantic_ref` over brittle raw IDs:
```json
{
  "edge": {
    "kind": "semantic_ref",
    "target": "edge",
    "length_mm": 60.0,
    "bbox_mm": {"min": [-31.0, -1.0, -1.0], "max": [31.0, 10.0, 1.0]}
  }
}
```
