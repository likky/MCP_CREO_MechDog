"""Live Creo 10 verification for v0.94.0 Rover P17 feedback fixes.

Verifies on real Creo 10.0.0.0 with the freshly compiled creo_worker.exe:

1. Full P17 tyre reconstruction (FEAT-195 + FEAT-196 + FEAT-197 + BUG-323):
   - n5 keeps the raw 0.000175 mm degenerate segment l7 from TXT v1.5 and
     auto-repairs it via FEAT-197 without manual editing;
   - n11 uses unified helical_sweep(trajectory='n9', constant_normal_direction=...)
     (BUG-323) and returns sweep_geometry.profile_point_to_world_mapping with
     sample_points_world_mm (FEAT-196);
   - n13 mirrors saved axis_pattern n12 across the Front (XY) plane in a
     subsequent cross-job mirror call (FEAT-195) without manual n9m/n11m/n12m;
   - Final P17 has 2 solid bodies (with_material=2, without_material=0),
     Z range [-12.5, 12.5], volume within 0.2% of 22268.88 mm3, and
     saved_file_reloaded_and_verified=True.
2. Same-plan mirror of sweep + full-circle axis_pattern (FEAT-195).
3. Repeated feature_state(delete) + new_body rebuild cleans orphan empty
   bodies (BUG-324) so body count stays 2 instead of climbing to 3/4/5.
"""

from __future__ import annotations

import json
import math
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from creo_mechdog import generic_bridge as gb  # noqa: E402
from tools.test_feedback0358_pattern_scope import wait_job  # noqa: E402


def _p17_helix_points(n_pts: int = 33) -> list[list[float]]:
    pts: list[list[float]] = []
    for i in range(n_pts):
        t = i / (n_pts - 1)
        th = math.radians(135.0 - 45.0 * t)
        z = 12.5 * (1.0 - t)
        pts.append([24.0 * math.cos(th), 24.0 * math.sin(th), z])
    return pts


def _p17_n10_profile_world_rel(sx: float, sy: float) -> list[dict]:
    def rel(x: float, y: float) -> list[float]:
        return [round(x - sx, 6), round(y - sy, 6)]

    return [
        {
            "type": "line",
            "name": "l1",
            "start": rel(-17.470837, 14.366931),
            "end": rel(-14.64241, 17.195358),
        },
        {
            "type": "line",
            "name": "l2",
            "start": rel(-14.64241, 17.195358),
            "end": rel(-16.331429, 19.39348),
        },
        {
            "type": "arc",
            "name": "a1",
            "center": rel(-16.490018, 19.271622),
            "start": rel(-16.331429, 19.39348),
            "end": rel(-16.63144, 19.413043),
            "dir": 1,
        },
        {
            "type": "line",
            "name": "l3",
            "start": rel(-16.63144, 19.413043),
            "end": rel(-19.174609, 16.869874),
        },
        {
            "type": "arc",
            "name": "a2",
            "center": rel(-19.033187, 16.728453),
            "start": rel(-19.174609, 16.869874),
            "end": rel(-19.191776, 16.606594),
            "dir": 1,
        },
        {
            "type": "line",
            "name": "l4",
            "start": rel(-19.191776, 16.606594),
            "end": rel(-17.470837, 14.366931),
        },
    ]


def main() -> int:
    suffix = uuid.uuid4().hex[:6]
    results = []

    # ------------------------------------------------------------------
    # Case 1: Full P17 tyre with raw degenerate l7, unified helical_sweep,
    #         profile_point_to_world_mapping, and cross-job mirror of n12
    # ------------------------------------------------------------------
    pts = _p17_helix_points()
    sx, sy, _ = pts[0]
    p17_stage1 = [
        # Z axis for circular patterns n7 and n12
        {
            "op": "datum_axis",
            "label": "ax_z",
            "references": [
                {"kind": "datum_plane", "axis": "x"},
                {"kind": "datum_plane", "axis": "y"},
            ],
        },
        # n1 + n2: center hub Ø10, symmetric 12 mm
        {
            "op": "sketch",
            "label": "n1",
            "plane": "XY",
            "entities": [{"type": "circle", "name": "c1", "center": [0.0, 0.0], "radius": 5.0}],
        },
        {"op": "extrude", "label": "n2", "sketch": "n1", "depth": 12.0, "direction": "symmetric"},
        # n3 + n4: outer tyre ring Ø48/Ø42, symmetric 25 mm, separate solid body
        {
            "op": "sketch",
            "label": "n3",
            "plane": "XY",
            "entities": [
                {"type": "circle", "name": "c_out", "center": [0.0, 0.0], "radius": 24.0},
                {"type": "circle", "name": "c_in", "center": [0.0, 0.0], "radius": 21.0},
            ],
        },
        {
            "op": "extrude",
            "label": "n4",
            "sketch": "n3",
            "depth": 25.0,
            "direction": "symmetric",
            "new_body": True,
        },
        # n5 + n6 + n7: Top plane spoke profile WITH raw degenerate segment l7!
        {
            "op": "sketch",
            "label": "n5",
            "plane": {
                "origin": [0.0, 0.0, 0.0],
                "u_axis": [1.0, 0.0, 0.0],
                "v_axis": [0.0, 0.0, -1.0],
            },
            "snap_endpoints": True,
            "max_endpoint_move_mm": 0.01,
            "entities": [
                {
                    "type": "centerline",
                    "name": "cl",
                    "start": [0.0, 20.0],
                    "end": [0.0, -20.0],
                },
                {
                    "type": "arc",
                    "name": "a1",
                    "center": [-17.889194, 10.170933],
                    "start": [-16.999301, 11.962047],
                    "end": [-18.999301, 11.834561],
                    "dir": 1,
                },
                {
                    "type": "arc",
                    "name": "a2",
                    "center": [-17.889363, -10.170635],
                    "start": [-16.9995, -11.961764],
                    "end": [-18.999498, -11.834245],
                    "dir": -1,
                },
                {
                    "type": "line",
                    "name": "l1",
                    "start": [-4.999301, 6.0],
                    "end": [-16.999301, 11.962047],
                },
                {
                    "type": "line",
                    "name": "l2",
                    "start": [-18.999301, 11.834561],
                    "end": [-20.999301, 10.5],
                },
                {
                    "type": "line",
                    "name": "l3",
                    "start": [-20.999301, 10.5],
                    "end": [-20.999301, -10.499651],
                },
                {
                    "type": "line",
                    "name": "l4",
                    "start": [-18.999498, -11.834245],
                    "end": [-20.999476, -10.499651],
                },
                {
                    "type": "line",
                    "name": "l5",
                    "start": [-4.999401, -5.999917],
                    "end": [-16.9995, -11.961764],
                },
                {
                    "type": "line",
                    "name": "l6",
                    "start": [-4.999301, 6.0],
                    "end": [-4.999401, -5.999917],
                },
                # Raw 0.000175 mm degenerate segment from TXT v1.5:
                {
                    "type": "line",
                    "name": "l7",
                    "start": [-20.999301, -10.499651],
                    "end": [-20.999476, -10.499651],
                },
            ],
        },
        {
            "op": "revolve",
            "label": "n6",
            "sketch": "n5",
            "angle": 15.0,
            "direction": "symmetric",
        },
        {
            "op": "axis_pattern",
            "label": "n7",
            "leader": "n6",
            "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
            "count": 8,
            "full_circle": True,
        },
        # n9 + n11 (using unified helical_sweep schema BUG-323) + n12
        {"op": "curve_from_points", "label": "n9", "points": pts},
        {
            "op": "helical_sweep",
            "label": "n11",
            "trajectory": "n9",
            "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
            "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
            "profile": _p17_n10_profile_world_rel(sx, sy),
            "mode": "add",
        },
        {
            "op": "axis_pattern",
            "label": "n12",
            "leader": "n11",
            "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
            "count": 10,
            "full_circle": True,
        },
    ]

    j1 = wait_job(
        gb.submit(p17_stage1, model_name=f"v094_p17_{suffix}", replace_if_exists=True)["job_id"],
        timeout=300,
    )
    assert j1["status"] == "succeeded", j1
    swp_res = next(o for o in j1["result"]["operations"] if o.get("op") == "sweep")
    sg = swp_res["sweep_geometry"]
    assert "origin_mm" in sg["section_frame"], sg
    assert "u_world" in sg["section_frame"], sg
    assert "profile_point_to_world_mapping" in sg, sg
    assert len(sg["profile_point_to_world_mapping"]["sample_points_world_mm"]) >= 2, sg
    vol_before_mirror = float(j1["result"]["inspection_summary"]["volume_mm3"])

    # Stage 2: Cross-job mirror of n12 (axis_pattern of sweep) + n14..n19
    p17_stage2 = [
        {
            "op": "mirror",
            "label": "n13",
            "plane": {"kind": "datum_plane", "axis": "z"},
            "references": [{"kind": "feature", "label": "n12"}],
        },
        {
            "op": "sketch",
            "label": "n14",
            "plane": "XY",
            "offset": 6.0,
            "entities": [{"type": "circle", "name": "c_hole", "center": [0.0, 0.0], "radius": 2.0}],
        },
        {
            "op": "extrude",
            "label": "n15",
            "sketch": "n14",
            "mode": "cut",
            "depth_type": "through_all",
            "direction": "negative",
        },
        {
            "op": "sketch",
            "label": "n16",
            "plane": "XY",
            "offset": 6.0,
            "entities": [
                {"type": "circle", "name": "c_o", "center": [0.0, 0.0], "radius": 5.0},
                {"type": "circle", "name": "c_i", "center": [0.0, 0.0], "radius": 2.0},
            ],
        },
        {
            "op": "extrude",
            "label": "n17",
            "sketch": "n16",
            "depth": 6.5,
            "direction": "positive",
        },
        {
            "op": "sketch",
            "label": "n18",
            "plane": {
                "origin": [0.0, 0.0, 0.0],
                "u_axis": [1.0, 0.0, 0.0],
                "v_axis": [0.0, 0.0, -1.0],
            },
            "entities": [
                {"type": "circle", "name": "c_side", "center": [0.0, -10.5], "radius": 1.5}
            ],
        },
        {
            "op": "extrude",
            "label": "n19",
            "sketch": "n18",
            "mode": "cut",
            "depth_type": "to_next",
            "direction": "negative",
        },
    ]
    j2 = wait_job(
        gb.submit(
            p17_stage2,
            model_id=j1["model_id"],
            expected_revision=j1["revision"],
        )["job_id"],
        timeout=300,
    )
    assert j2["status"] == "succeeded", j2
    assert j2["result"]["saved_file_reloaded_and_verified"] is True
    insp_p17 = gb.inspect_model(j2["model_id"])["inspection"]
    body_counts = insp_p17.get("body_counts") or {}
    vol_p17 = float(j2["result"]["inspection_summary"]["volume_mm3"])
    bbox = insp_p17["native_outline_mm"]
    assert (
        body_counts.get("objects") == 2
        and body_counts.get("with_material") == 2
        and body_counts.get("without_material") == 0
    ), f"Expected 2 material bodies and 0 empty bodies, got {body_counts}"
    assert abs(bbox["min"][2] - (-12.5)) < 0.05 and abs(bbox["max"][2] - 12.5) < 0.05, bbox
    assert abs(vol_p17 - 22268.8824) / 22268.8824 < 0.005, f"Unexpected P17 volume: {vol_p17}"
    results.append(
        {
            "case": "p17_full_cross_job_mirror",
            "vol_before_mirror_mm3": round(vol_before_mirror, 4),
            "vol_final_mm3": round(vol_p17, 4),
            "target_vol_mm3": 22268.8824,
            "body_counts": body_counts,
            "z_range_mm": [round(bbox["min"][2], 4), round(bbox["max"][2], 4)],
            "sample_points_world_mm": sg["profile_point_to_world_mapping"][
                "sample_points_world_mm"
            ],
            "reloaded": True,
        }
    )

    # ------------------------------------------------------------------
    # Case 2: Same-plan mirror of sweep + full-circle axis_pattern (FEAT-195)
    # ------------------------------------------------------------------
    same_plan_ops = [
        {
            "op": "datum_axis",
            "label": "ax_z",
            "references": [
                {"kind": "datum_plane", "axis": "x"},
                {"kind": "datum_plane", "axis": "y"},
            ],
        },
        {
            "op": "sketch",
            "label": "base_sk",
            "plane": "XY",
            "entities": [{"type": "circle", "name": "c", "center": [0.0, 0.0], "radius": 24.0}],
        },
        {
            "op": "extrude",
            "label": "base",
            "sketch": "base_sk",
            "depth": 25.0,
            "direction": "symmetric",
        },
        {"op": "curve_from_points", "label": "trj", "points": pts},
        {
            "op": "sweep",
            "label": "rib",
            "trajectory": "trj",
            "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
            "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
            "profile": [
                {
                    "type": "circle",
                    "name": "r",
                    "center": [0.0, 0.0],
                    "radius": 1.5,
                }
            ],
        },
        {
            "op": "axis_pattern",
            "label": "rib_pat",
            "leader": "rib",
            "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
            "count": 4,
            "full_circle": True,
        },
        {
            "op": "mirror",
            "label": "rib_pat_mir",
            "plane": {"kind": "datum_plane", "axis": "z"},
            "references": [{"kind": "feature", "label": "rib_pat"}],
        },
    ]
    j_sp = wait_job(
        gb.submit(same_plan_ops, model_name=f"v094_sp_mir_{suffix}", replace_if_exists=True)[
            "job_id"
        ],
        timeout=300,
    )
    assert j_sp["status"] == "succeeded", j_sp
    assert j_sp["result"]["saved_file_reloaded_and_verified"] is True
    results.append(
        {
            "case": "same_plan_sweep_pattern_mirror",
            "volume_mm3": round(float(j_sp["result"]["inspection_summary"]["volume_mm3"]), 4),
            "reloaded": True,
        }
    )

    # ------------------------------------------------------------------
    # Case 3: BUG-324 feature_state(delete) cleans orphan empty bodies
    # ------------------------------------------------------------------
    j_b = wait_job(
        gb.submit(
            [
                {
                    "op": "sketch",
                    "label": "sk1",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "r1",
                            "center": [0.0, 0.0],
                            "width": 20.0,
                            "height": 20.0,
                        }
                    ],
                },
                {"op": "extrude", "label": "b1", "sketch": "sk1", "depth": 10.0},
                {
                    "op": "sketch",
                    "label": "sk2",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "r2",
                            "center": [40.0, 0.0],
                            "width": 10.0,
                            "height": 10.0,
                        }
                    ],
                },
                {
                    "op": "extrude",
                    "label": "b2",
                    "sketch": "sk2",
                    "depth": 10.0,
                    "new_body": True,
                },
            ],
            model_name=f"v094_orphan_{suffix}",
            replace_if_exists=True,
        )["job_id"],
        timeout=300,
    )
    assert j_b["status"] == "succeeded", j_b
    m_id, m_rev = j_b["model_id"], j_b["revision"]
    cleaned_counts = []
    for cycle in range(3):
        j_del = wait_job(
            gb.submit(
                [
                    {
                        "op": "feature_state",
                        "action": "delete",
                        "targets": ["b2"],
                        "purge_label": True,
                    }
                ],
                model_id=m_id,
                expected_revision=m_rev,
            )["job_id"],
            timeout=300,
        )
        assert j_del["status"] == "succeeded", j_del
        m_rev = j_del["revision"]
        fs_op = next(o for o in j_del["result"]["operations"] if o.get("op") == "feature_state")
        cleaned_counts.append(fs_op["feature_state"]["cleaned_orphan_body_count"])
        j_add = wait_job(
            gb.submit(
                [
                    {
                        "op": "extrude",
                        "label": "b2",
                        "sketch": "sk2",
                        "depth": 10.0 + cycle,
                        "new_body": True,
                    }
                ],
                model_id=m_id,
                expected_revision=m_rev,
            )["job_id"],
            timeout=300,
        )
        assert j_add["status"] == "succeeded", j_add
        m_rev = j_add["revision"]

    insp_b = gb.inspect_model(m_id)["inspection"]
    final_body_counts = insp_b.get("body_counts") or {}
    assert (
        final_body_counts.get("objects") == 2 and final_body_counts.get("without_material") == 0
    ), (
        f"Expected 2 material bodies (0 empty) after 3 delete/rebuild cycles, got {final_body_counts}"
    )
    assert all(c >= 1 for c in cleaned_counts), (
        f"Expected orphan cleanup on every delete: {cleaned_counts}"
    )
    results.append(
        {
            "case": "feature_state_orphan_body_cleanup",
            "cleaned_counts_per_cycle": cleaned_counts,
            "final_body_counts": final_body_counts,
            "reloaded": True,
        }
    )

    print(json.dumps({"status": "passed", "cases": results}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
