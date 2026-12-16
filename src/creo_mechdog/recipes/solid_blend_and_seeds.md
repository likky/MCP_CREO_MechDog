# Solid Blend (`creo_loft`) & Seed Reuse (`creo_new_loft_part`)

## 1. Existing Part Solid Blend (`creo_loft`)
- Appends a native solid Blend using independent MCP-owned XY sketches ordered by increasing Z (`mode="add"`, default body only; `cut`/`surface`/`new_body` are rejected).
- Requires a verified resident callback: query `creo_callback_status` first. Missing/mismatched callbacks reject before mutation with `BLEND_CALLBACK_SETUP_REQUIRED` and point to `creo_new_loft_part`.

## 2. Callback-Free New Part Blend (`creo_new_loft_part`)
- Creates a **new** metric part by rebinding a hash-verified bundled Blend seed (2–20 parallel `XY` along Z, `YZ` along X, or `XZ` along Y sections with strictly increasing offsets).
- Omit `seed_file` and `seed_feature_id` to auto-select a bundled seed matching section count and `interpolation` (`"straight"` or `"smooth"`). Call `creo_list_seeds` for the verified matrix (12 bundled seeds: 2–6 straight, 2–8 smooth).
- **Cannot insert a Blend into an already-existing part**, **but** once the new part is created (`model_id`, `revision=1`), you **can** continue calling `creo_execute_plan(model_id=..., expected_revision=...)` on it to append non-loft features (`sketch`, `extrude`, `revolve`, `hole`, `datum_axis`, `axis_pattern`, `round`, `chamfer`) as a single part / single body. When an `axis_pattern` references a standalone `datum_axis` created after the Blend (and independent of it), `axis_pattern` automatically reorders that axis before the leader.
- Ordinary Solid Blend does not expose endpoint tangency or tangent-stretch factor controls (use `creo_surface_loft` when tangent quilt boundaries are required). Without end tangency, a 3-section `smooth` loft may bulge mid-span; mitigate by adding intermediate sections (`4`–`8` smooth), or for axisymmetric/orthogonal spindles and arm-end cones use three-point-arc `revolve(mode="add")` in `creo_execute_plan` instead.
