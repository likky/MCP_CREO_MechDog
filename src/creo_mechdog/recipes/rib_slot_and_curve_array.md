# Rib, Arc Slot, Offset Extrude & Curve Array Workflow

Use this recipe for stiffened housings, curved adjustment slots (`arc_slot`), bosses/cuts offset from a sketch plane (`start_offset`), tangent-aligned curve arrays (`curve_array_extrude`), symmetric revolved features (`revolve` + `mirror`), and `surface_type_summary` verification.

## Key Rules (v0.90.0+)

1. **`arc_slot` primitive (FEAT-184)**: Define curved slots by `center`, `arc_radius`, `start_angle`, `end_angle`, `dir` (`1` CCW / `-1` CW), and `slot_radius` (`< arc_radius`). Expands into 4 exact G1-tangent arcs with zero endpoint gap.
2. **`extrude.start_offset` (FEAT-184)**: Shifts the extrusion start plane along the sketch plane's positive normal (`XY`: `+Z`, `YZ`: `+X`, `XZ`: `-Y`) before extruding — matching SolidWorks "Offset from sketch plane". Works with `direction="symmetric"` as well.
3. **Same-plan `revolve` mirror (FEAT-184)**: `mirror` can expand a same-plan coordinate `revolve` (using sketch centerline or `sketch_points` axis) across a principal plane, automatically flipping `direction` for single-plane reflection (`det = -1`) and `thin_side` when needed.
4. **Curve arrays with skipped stations**: Use `curve_array_extrude` with `align_tangent=true` and 1-based `skip_instances` for conveyor cleats, track pads, or curved rib rows.
5. **Surface-type audit (FEAT-185)**: Call `creo_inspect_model` to read `surface_type_summary` (`plane`, `cylinder`, `cone`, `torus`, etc. with `count` and summed `area_mm2`) for cross-software parity checks.

## Example Plan

```json
{
  "operations": [
    {
      "op": "sketch",
      "label": "plate_sk",
      "plane": "XY",
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "rounded_rectangle",
          "name": "plate_rr",
          "min": [-60.0, -40.0],
          "max": [60.0, 40.0],
          "corner_radius": 8.0
        }
      ]
    },
    {
      "op": "extrude",
      "label": "base_plate",
      "sketch": "plate_sk",
      "mode": "add",
      "depth": 8.0,
      "direction": "positive"
    },
    {
      "op": "sketch",
      "label": "slot_sk",
      "plane": "XY",
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "arc_slot",
          "name": "adj_slot",
          "center": [0.0, 0.0],
          "arc_radius": 28.0,
          "start_angle": 20.0,
          "end_angle": 70.0,
          "dir": 1,
          "slot_radius": 3.5
        }
      ]
    },
    {
      "op": "extrude",
      "label": "adj_slot_cut",
      "sketch": "slot_sk",
      "mode": "cut",
      "depth_type": "through_all",
      "direction": "positive"
    },
    {
      "op": "sketch",
      "label": "boss_sk",
      "plane": "XY",
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "circle",
          "name": "boss_c",
          "center": [0.0, 0.0],
          "diameter": 24.0
        }
      ]
    },
    {
      "op": "extrude",
      "label": "offset_boss",
      "sketch": "boss_sk",
      "start_offset": 8.0,
      "mode": "add",
      "depth": 12.0,
      "direction": "positive"
    },
    {
      "op": "sketch",
      "label": "rib_sk",
      "plane": "XZ",
      "dimensioning": "coordinates",
      "entities": [
        {
          "type": "line",
          "name": "rib_l",
          "start": [12.0, 20.0],
          "end": [30.0, 8.0]
        }
      ]
    },
    {
      "op": "rib",
      "label": "stiff_rib",
      "sketch": "rib_sk",
      "thickness": 4.0,
      "side": "symmetric"
    },
    {
      "op": "curve_array_extrude",
      "label": "pad_row",
      "plane": "XY",
      "offset": 8.0,
      "path_points": [[-45.0, -25.0], [-15.0, -30.0], [15.0, -30.0], [45.0, -25.0]],
      "count": 5,
      "skip_instances": [3],
      "align_tangent": true,
      "profile": [
        {"type": "rectangle", "name": "pad", "min": [-2.0, -1.5], "max": [2.0, 1.5]}
      ],
      "depth": 3.0,
      "mode": "add",
      "direction": "positive"
    }
  ]
}
```

## Verification Checklist

- Confirm `saved_file_reloaded_and_verified=true`.
- Call `creo_inspect_model` and check `surface_type_summary` (`plane` + `cylinder` areas sum to `total_surface_area_mm2`).
- Check `offset_boss` extent starts at `Z=8.0` and ends at `Z=20.0`.
- Check `pad_row` skipped station 3 and aligned pads tangent to the path.
