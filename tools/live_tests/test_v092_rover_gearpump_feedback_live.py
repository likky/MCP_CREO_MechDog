"""Live Creo 10 verification for v0.92.0 Rover & Gear-Pump feedback fixes.

Verifies on real Creo 10.0.0.0 using the freshly compiled native worker:

1. FEAT-190 + BUG-317: helical_sweep(frame_mode='constant_normal') with
   Arc(center+start+end+dir) and Arc(three_points) produces exact XY-parallel
   section_frame (|nz| > 0.999), profile_frame_alignment.applied=True, and
   Z-extent matching [0, 12.5] without Z overshoot.
2. BUG-318: hole point_on_face with reversed normal returns OPPOSITE outward
   normal diagnostic + Nearest planar candidates; flipping normal succeeds.
3. FEAT-192: cross-job mirror of a saved revolve feature replays revolve_spec
   and doubles solid volume.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from creo_mechdog import generic_bridge as gb  # noqa: E402
from tools.test_feedback0358_pattern_scope import wait_job  # noqa: E402


def main() -> int:
    suffix = uuid.uuid4().hex[:6]
    results = []

    # 1. FEAT-190 + BUG-317: constant_normal helical_sweep with Arc forms
    profile = [
        {"type": "line", "name": "l1", "start": [-1.0, -1.0], "end": [1.0, -1.0]},
        {
            "type": "arc",
            "name": "a1",
            "center": [1.0, 0.0],
            "start": [1.0, -1.0],
            "end": [1.0, 1.0],
            "dir": 1,
        },
        {"type": "line", "name": "l2", "start": [1.0, 1.0], "end": [-1.0, 1.0]},
        {
            "type": "arc",
            "name": "a2",
            "three_points": [[-1.0, 1.0], [-2.0, 0.0], [-1.0, -1.0]],
        },
    ]
    j1 = wait_job(
        gb.submit(
            [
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
                    "profile": profile,
                }
            ],
            model_name=f"v092_cn_helix_{suffix}",
            replace_if_exists=True,
        )["job_id"],
        timeout=300,
    )
    assert j1["status"] == "succeeded", j1
    op_res = next(o for o in j1["result"]["operations"] if o.get("op") == "sweep")
    sg = op_res["sweep_geometry"]
    assert sg["frame_mode"] == "constant_normal_dir", sg
    assert sg["profile_frame_alignment"]["applied"] is True, sg
    nz = abs(sg["section_frame"]["normal"][2])
    assert nz > 0.999, f"Expected section normal parallel to Z, got {sg['section_frame']['normal']}"
    insp1 = gb.inspect_model(j1["model_id"])["inspection"]
    bbox = insp1["native_outline_mm"]
    z_min, z_max = bbox["min"][2], bbox["max"][2]
    assert abs(z_min - 0.0) < 0.05 and abs(z_max - 12.5) < 0.05, (
        f"Expected Z in [0, 12.5], got [{z_min}, {z_max}]"
    )
    assert j1["result"]["saved_file_reloaded_and_verified"] is True
    results.append(
        {
            "case": "constant_normal_helical_sweep",
            "frame_mode": sg["frame_mode"],
            "profile_frame_applied": sg["profile_frame_alignment"]["applied"],
            "section_normal": sg["section_frame"]["normal"],
            "z_range_mm": [round(z_min, 4), round(z_max, 4)],
            "volume_mm3": round(float(j1["result"]["inspection_summary"]["volume_mm3"]), 4),
            "reloaded": True,
        }
    )

    # 2. BUG-318 + FEAT-191: Rectangle center/width/height + hole point_on_face diagnostics
    j2 = wait_job(
        gb.submit(
            [
                {
                    "op": "sketch",
                    "label": "sk_box",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "r1",
                            "center": [0.0, 0.0],
                            "width": 66.0,
                            "height": 40.0,
                        }
                    ],
                },
                {"op": "extrude", "label": "box", "sketch": "sk_box", "depth": 30.0},
            ],
            model_name=f"v092_pof_diag_{suffix}",
            replace_if_exists=True,
        )["job_id"],
        timeout=300,
    )
    assert j2["status"] == "succeeded", j2
    m2_id, m2_rev = j2["model_id"], j2["revision"]

    j2_bad = wait_job(
        gb.submit(
            [
                {
                    "op": "hole",
                    "label": "h_bad",
                    "placement": {
                        "kind": "point_on_face",
                        "point_mm": [33.0, 0.0, 15.0],
                        "normal": [-1.0, 0.0, 0.0],
                    },
                    "diameter": 8.5,
                    "depth": 12.0,
                }
            ],
            model_id=m2_id,
            expected_revision=m2_rev,
        )["job_id"],
        timeout=300,
    )
    assert j2_bad["status"] == "failed", j2_bad
    err_msg = str(j2_bad.get("message") or j2_bad.get("result", {}).get("message") or "")
    assert "OPPOSITE outward normal" in err_msg, err_msg
    assert "Nearest planar candidates" in err_msg, err_msg

    j2_ok = wait_job(
        gb.submit(
            [
                {
                    "op": "hole",
                    "label": "h_ok",
                    "placement": {
                        "kind": "point_on_face",
                        "point_mm": [33.0, 0.0, 15.0],
                        "normal": [1.0, 0.0, 0.0],
                    },
                    "diameter": 8.5,
                    "depth": 12.0,
                }
            ],
            model_id=m2_id,
            expected_revision=m2_rev,
        )["job_id"],
        timeout=300,
    )
    assert j2_ok["status"] == "succeeded", j2_ok
    assert j2_ok["result"]["saved_file_reloaded_and_verified"] is True
    results.append(
        {
            "case": "hole_point_on_face_diagnostics",
            "opposite_normal_diagnosed": True,
            "hole_succeeded": True,
            "reloaded": True,
        }
    )

    # 3. FEAT-192: Cross-job mirror of a saved revolve feature
    j3 = wait_job(
        gb.submit(
            [
                {
                    "op": "sketch",
                    "label": "sk_rev",
                    "plane": "XZ",
                    "entities": [
                        {
                            "type": "centerline",
                            "name": "cl",
                            "start": [0.0, 0.0],
                            "end": [0.0, 20.0],
                        },
                        {
                            "type": "rectangle",
                            "name": "prof",
                            "min": [5.0, 10.0],
                            "max": [10.0, 20.0],
                        },
                    ],
                },
                {"op": "revolve", "label": "rev1", "sketch": "sk_rev", "angle": 360.0},
            ],
            model_name=f"v092_rev_mir_{suffix}",
            replace_if_exists=True,
        )["job_id"],
        timeout=300,
    )
    assert j3["status"] == "succeeded", j3
    m3_id, m3_rev = j3["model_id"], j3["revision"]
    vol1 = float(j3["result"]["inspection_summary"]["volume_mm3"])

    j3_mir = wait_job(
        gb.submit(
            [
                {
                    "op": "mirror",
                    "label": "mir_rev1",
                    "plane": {"kind": "datum_plane", "axis": "z"},
                    "references": [{"kind": "feature", "label": "rev1"}],
                }
            ],
            model_id=m3_id,
            expected_revision=m3_rev,
        )["job_id"],
        timeout=300,
    )
    assert j3_mir["status"] == "succeeded", j3_mir
    vol2 = float(j3_mir["result"]["inspection_summary"]["volume_mm3"])
    assert abs(vol2 - 2.0 * vol1) < 1.0, f"Expected volume {2 * vol1:.3f}, got {vol2:.3f}"
    assert j3_mir["result"]["saved_file_reloaded_and_verified"] is True
    results.append(
        {
            "case": "cross_job_revolve_mirror",
            "vol1_mm3": round(vol1, 4),
            "vol2_mm3": round(vol2, 4),
            "reloaded": True,
        }
    )

    print(json.dumps({"status": "passed", "cases": results}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
