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

## Constant-Normal Helical Tread / Custom 3D Curve Sweep (0.92.0+)

When a specification defines a section in a plane **perpendicular** to the helix axis (for example a wheel tread sketched on a FRONT/XY offset plane and swept along a Z-axis helix), do **not** use `pivot_direction` (which keeps the section parallel to Z). Instead use either:

1. `helical_sweep` with `frame_mode="constant_normal"` (binds native `PRO_FRAME_CONST_Z_DIR` + `profile_frame={"u_axis":[1,0,0], "v_axis":[0,1,0]}`), optionally passing an existing 3D curve via `trajectory="<curve_label>"`; or
2. Explicit `curve_from_points` + `sweep` with `constant_normal_direction={"kind":"datum_plane","axis":"z"}` and `profile_frame={"u_axis":[1,0,0],"v_axis":[0,1,0]}`:

```json
{
  "operations": [
    {
      "op": "helical_sweep",
      "label": "tread_seg",
      "origin": [0.0, 0.0, 0.0],
      "axis": [0.0, 0.0, 1.0],
      "radius": 24.0,
      "pitch": 100.0,
      "turns": 0.125,
      "start_angle_deg": 135.0,
      "handedness": "right",
      "frame_mode": "constant_normal",
      "profile": [
        {"type": "line", "name": "l1", "start": [-1.0, -1.0], "end": [1.0, -1.0]},
        {"type": "arc", "name": "a1", "center": [1.0, 0.0], "start": [1.0, -1.0], "end": [1.0, 1.0], "dir": 1},
        {"type": "line", "name": "l2", "start": [1.0, 1.0], "end": [-1.0, 1.0]},
        {"type": "arc", "name": "a2", "three_points": [[-1.0, 1.0], [-2.0, 0.0], [-1.0, -1.0]]}
      ]
    }
  ]
}
```

## Front-Plane (XY/XZ) Section to Helical Sweep Coordinate Mapping (v0.94.0+)

When transferring a 2D section drawn on a world datum plane (such as Front / XY or XZ) into `helical_sweep(constant_normal_direction=[0, 0, 1])`:

1. Set `profile_frame` explicitly to avoid frame guesswork:
   - `u_axis`: desired world unit vector for profile `+u` (e.g., radial outward `[cos(theta0), sin(theta0), 0]` or world `+X` `[1, 0, 0]`).
   - `v_axis`: desired world unit vector for profile `+v` (orthogonal to `u_axis` and the constant normal, e.g., tangential `[-sin(theta0), cos(theta0), 0]` or world `+Y` `[0, 1, 0]`).
2. Inspect `sweep_geometry.profile_point_to_world_mapping` directly in the compact job receipt:
   - `origin_mm`: 3D world start point of the trajectory (where profile `(0, 0)` sits).
   - `effective_u_world` / `effective_v_world`: exact world axes used for profile `(u, v)`.
   - `formula`: `P_world = origin_mm + u * effective_u_world + v * effective_v_world`.
   - `frame_rotation_along_path`: for `constant_normal_direction`, Creo keeps the section parallel (translation only, no twist around the normal).
   - `sample_points_world_mm`: first 3 profile vertices (lines, arcs, circles, splines) already transformed to 3D world coordinates so you can verify orientation in one shot without trial-and-error.

```json
{
  "operations": [
    {
      "op": "helical_sweep",
      "label": "front_plane_tread",
      "origin": [0.0, 0.0, 0.0],
      "axis": [0.0, 0.0, 1.0],
      "radius": 24.0,
      "pitch": 100.0,
      "turns": 0.125,
      "start_angle_deg": 0.0,
      "handedness": "right",
      "constant_normal_direction": {"kind": "datum_plane", "axis": "z", "offset": 0.0},
      "profile_frame": {
        "u_axis": [1.0, 0.0, 0.0],
        "v_axis": [0.0, 1.0, 0.0]
      },
      "profile": [
        {"type": "line", "name": "l1", "start": [-1.5, -2.0], "end": [1.5, -2.0]},
        {"type": "line", "name": "l2", "start": [1.5, -2.0], "end": [1.5, 2.0]},
        {"type": "line", "name": "l3", "start": [1.5, 2.0], "end": [-1.5, 2.0]},
        {"type": "line", "name": "l4", "start": [-1.5, 2.0], "end": [-1.5, -2.0]}
      ]
    }
  ]
}
```

## Verification Checklist

- Confirm `saved_file_reloaded_and_verified=true`.
- Inspect `sweep_geometry.section_frame` (verify `normal` matches the constant-normal axis when using `constant_normal`) and `sweep_geometry.profile_point_to_world_mapping.sample_points_world_mm`.
- Inspect `helical_sweep.estimated_max_chord_error_mm` (should be much smaller than thread depth).
- Check `surface_type_summary` and `cross_cad_surface_summary` from `creo_inspect_model` to verify cylinder/plane/bspline counts and areas match expectations.
- For compression springs, pass `mode="add"` with a `circle` profile and verify `native_outline_mm` matches outer coil diameter `2*(R + r_wire)`.
