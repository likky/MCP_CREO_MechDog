# Helical Spring, Fastener & 3D Thread Workflow (`polygon` / `hole` / `helical_sweep`)

Use this recipe for bolts, hex nuts, stepped/counterbored/countersunk/tapped mounting holes, compression springs, and real 3D external threads.

## Key Rules (v0.90.0+)

1. **Hex heads and nuts**: Use `polygon` (`sides=6`, `inscribed=true` for circumscribed radius / vertex distance, or `inscribed=false` for across-flats `AF / 2`!).
2. **Stepped & threaded holes**: Use `hole` with `counterbore: {diameter, depth}`, `countersink: {diameter, angle}`, or `standard: {series, size, thread_depth, ...}` instead of stacking manual blind cuts when standard geometry fits.
3. **Real 3D threads (`helical_sweep`)**:
   - Keep default `frame_mode="constant_axis"` (twist-free `PRO_FRAME_PIVOT_DIR` + `PRO_FRAME_CONSTANT`, `u = +radial_outward`, `v = +axis`).
   - Keep default `auto_chunk=true` for long threads (`turns * points_per_turn > 2047`).
   - For `mode="cut"` external threads, extend the tooth profile tip radially **+0.02 to +0.05 mm** past the cylinder skin to avoid tangent regeneration failure (`unregenerated`).
   - Never validate threads by volume alone — verify outer cylinder residual area in `creo_inspect_model(section="surfaces")` and `surface_type_summary` is smaller than `2*pi*R*L`, confirming the groove cut through the skin.

## Example Plan

```json
{
  "operations": [
    {
      "op": "sketch",
      "label": "hex_head_sk",
      "plane": "XY",
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "polygon",
          "name": "hex_outer",
          "center": [0.0, 0.0],
          "radius": 5.0,
          "sides": 6,
          "inscribed": false,
          "rotation_deg": 0.0
        }
      ]
    },
    {
      "op": "extrude",
      "label": "hex_head",
      "sketch": "hex_head_sk",
      "mode": "add",
      "depth": 4.0,
      "direction": "positive"
    },
    {
      "op": "sketch",
      "label": "shank_sk",
      "plane": "XY",
      "offset": 4.0,
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "circle",
          "name": "shank_c",
          "center": [0.0, 0.0],
          "diameter": 6.0
        }
      ]
    },
    {
      "op": "extrude",
      "label": "shank",
      "sketch": "shank_sk",
      "mode": "add",
      "depth": 18.0,
      "direction": "positive"
    },
    {
      "op": "helical_sweep",
      "label": "m6_thread",
      "origin": [0.0, 0.0, 6.0],
      "axis": [0.0, 0.0, 1.0],
      "radius": 3.0,
      "pitch": 1.0,
      "turns": 12.0,
      "points_per_turn": 24,
      "frame_mode": "constant_axis",
      "auto_chunk": true,
      "mode": "cut",
      "profile": [
        {
          "type": "polyline",
          "name": "tooth",
          "closed": true,
          "points": [
            [0.05, -0.42],
            [-0.54, 0.0],
            [0.05, 0.42]
          ]
        }
      ]
    },
    {
      "op": "hole",
      "label": "cbore_top",
      "placement": {
        "kind": "plane",
        "normal": [0.0, 0.0, 1.0],
        "offset": 0.0
      },
      "reference1": {"kind": "datum_plane", "axis": "x"},
      "reference2": {"kind": "datum_plane", "axis": "y"},
      "offset1": 0.0,
      "offset2": 0.0,
      "diameter": 3.2,
      "depth": 10.0,
      "counterbore": {"diameter": 5.5, "depth": 2.0}
    }
  ]
}
```

## Verification Checklist

- Confirm `saved_file_reloaded_and_verified=true`.
- Inspect `sweep_geometry.section_frame` and `helical_sweep.estimated_max_chord_error_mm` (should be much smaller than thread depth).
- Check `surface_type_summary` from `creo_inspect_model` to verify cylinder/plane counts and areas match expectations.
- For compression springs, pass `mode="add"` with a `circle` profile and verify `native_outline_mm` matches outer coil diameter `2*(R + r_wire)`.
