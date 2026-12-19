# Cross-Software Assembly Poses & Patterning (`transform_13` / `assembly_pattern`)

Use this recipe when rebuilding multi-part assemblies from cross-software CAD specs (e.g. SolidWorks `MathTransform.ArrayData` 13-tuples, 46-instance bracket stands, spider robots, grippers, or circular bolt/gear rings).

## Key Rules (v0.90.0+)

1. **`transform_13` direct ingestion (FEAT-183)**: Pass `[r00,r01,r02, r10,r11,r12, r20,r21,r22, tx,ty,tz, scale]` directly. Default `transform_13_length_unit="m"` multiplies `tx,ty,tz` by `1000` into mm; pass `"mm"` if already in mm. Scale (index 12) must be `1.0`.
2. **Rounded 6-decimal pose tables**: Add `rotation_input="orthonormalize"` so Gram-Schmidt cleans residuals `<= 1e-3` before Creo 10's `1e-7` kernel gate. If the source matrix is column-vector (`p_parent = R * p_local + T`), add `rotation_convention="column"`.
3. **Chiral mirrored components (`det = -1`)**: Creo forbids improper rotations (`CHIRAL_MIRROR_TRANSFORM`). Never flip rows or ignore the sign error — create a separate mirrored `.prt` (via `mirror(references=[{"kind":"part"}], keep_original=false)` or mirrored sketch) and assemble that part with a proper `det = +1` matrix.
4. **`assembly_pattern` SO(3) rotation composition (BUG-312)**: Circular patterns preserve `rotation_matrix` and compose rotations in SO(3) (never linearly adding Euler angles). Use `full_circle=true` or `total_angle_deg`, plus optional 1-based `skip_instances`.
5. **Batching & self-check**: Place `fixed` components in batches of 5–8 (oblique angled components isolated in their own check). Verify with `creo_check_interference` (returns business labels) and compare `component_bounds` + two-stage CG audit (`sum(m_i * R_i * cg_i + t_i) / M`).

## Example Plan

```json
{
  "operations": [
    {
      "op": "assemble_component",
      "label": "base_mount",
      "source_model_id": "0123456789abcdef0123456789abcdef",
      "placement": "fixed",
      "transform_13": [
        1.0, 0.0, 0.0,
        0.0, 0.0, -1.0,
        0.0, 1.0, 0.0,
        0.05, 0.0, 0.12,
        1.0
      ],
      "transform_13_length_unit": "m",
      "rotation_input": "orthonormalize"
    },
    {
      "op": "assembly_pattern",
      "label": "leg_ring",
      "source_model_id": "fedcba9876543210fedcba9876543210",
      "mode": "circular",
      "count": 6,
      "full_circle": true,
      "skip_instances": [3],
      "axis_origin": [0.0, 0.0, 0.0],
      "axis": [0.0, 0.0, 1.0],
      "translation": [80.0, 0.0, 15.0],
      "rotation_matrix": [
        [0.0, 1.0, 0.0],
        [-1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0]
      ]
    }
  ]
}
```

## Verification Checklist

- Confirm `saved_file_reloaded_and_verified=true`.
- Call `creo_list_components` or `creo_inspect_model(detail="full", section="component_bounds")` to verify instance count matches `expected - len(skip_instances)`.
- Run `creo_check_interference` to detect unintended overlaps using returned component business labels.
- Verify total assembly volume equals the exact sum of constituent part volumes.
