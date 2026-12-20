"""Live Creo 10 verification for v0.93.0 gear-pump feedback fixes.

Verifies on real Creo 10.0.0.0 using the freshly compiled native worker:

1. BUG-321: round(dry_run=true) on a face with two disconnected co-circular arcs
   (same center & radius, separated by a boss/notch) reports duplicate_circle_pairs == [].
2. BUG-322: round(size=3.0, dry_run=true) on a convex R3 corner arc emits
   radius_feasibility_warnings with kind='round_size_reaches_arc_radius',
   arc_radius_mm ~= 3.0, and max_feasible_size_mm < 3.0.
3. FEAT-193: edge_filter with convexity='convex' vs convexity='concave' cleanly
   separates outer perimeter edges from inner boss-root edges on the same planar face,
   and standalone exclude_tangent_edges=true works without spatial bounds.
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


def submit_wait(*args, **kwargs):
    resp = gb.submit(*args, **kwargs)
    return wait_job(resp["job_id"])


def main() -> int:
    suffix = uuid.uuid4().hex[:6]
    results = []

    # 1. BUG-321 + BUG-322 + FEAT-193: plate with R3 corner arcs, central R20 circle
    #    interrupted by a notch on +Y (yielding 2 disconnected R20 arcs) and a central boss.
    #    Start with a 40x40x10 rounded rectangle (R3 corners) + central Ø16 boss (Z=10..18).
    j_base = submit_wait(
        [
            {
                "op": "sketch",
                "label": "sk_plate",
                "plane": "XY",
                "entities": [
                    {
                        "type": "rounded_rectangle",
                        "name": "rr",
                        "min": [-20.0, -20.0],
                        "max": [20.0, 20.0],
                        "corner_radius": 3.0,
                    }
                ],
            },
            {
                "op": "extrude",
                "label": "ext_plate",
                "sketch": "sk_plate",
                "mode": "add",
                "depth": 10.0,
                "direction": "positive",
            },
            {
                "op": "sketch",
                "label": "sk_boss",
                "plane": {
                    "origin": [0.0, 0.0, 10.0],
                    "normal": [0.0, 0.0, 1.0],
                    "u_axis": [1.0, 0.0, 0.0],
                },
                "entities": [
                    {"type": "circle", "name": "c_boss", "center": [0.0, 0.0], "diameter": 16.0}
                ],
            },
            {
                "op": "extrude",
                "label": "ext_boss",
                "sketch": "sk_boss",
                "mode": "add",
                "depth": 8.0,
                "direction": "positive",
            },
        ],
        model_name=f"v093_cvx_{suffix}",
        replace_if_exists=True,
    )
    assert j_base["status"] == "succeeded", j_base
    mid1 = j_base["model_id"]
    rev1 = j_base["revision"]

    # BUG-322: dry_run R3 round on the convex outer edges of Z=10 (includes four R3 corner arcs)
    j_bug322 = submit_wait(
        [
            {
                "op": "round",
                "label": "dry_r3_pole",
                "size": 3.0,
                "dry_run": True,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [0.0, 0.0, 1.0], "offset": 10.0},
                            "convexity": "convex",
                            "expected_count": 8,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            }
        ],
        model_id=mid1,
        expected_revision=rev1,
        readonly=True,
    )
    assert j_bug322["status"] == "succeeded", j_bug322
    op_322 = j_bug322["result"]["operations"][0]
    pole_warns = [
        w
        for w in op_322.get("radius_feasibility_warnings", [])
        if w.get("kind") == "round_size_reaches_arc_radius"
    ]
    assert len(pole_warns) == 4, f"Expected 4 round_size_reaches_arc_radius warnings, got {op_322}"
    assert all(
        abs(w["arc_radius_mm"] - 3.0) < 1e-3 and w["max_feasible_size_mm"] < 3.0 for w in pole_warns
    )
    results.append(
        {
            "case": "BUG-322_arc_radius_pole_warning",
            "job_id": j_bug322["job_id"],
            "warnings": len(pole_warns),
        }
    )

    # FEAT-193: apply R1.5 convex outer edges (8) AND R1.5 concave boss root (2) on Z=10
    j_cvx = submit_wait(
        [
            {
                "op": "round",
                "label": "rnd_outer_cvx",
                "size": 1.5,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [0.0, 0.0, 1.0], "offset": 10.0},
                            "convexity": "convex",
                            "expected_count": 8,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            },
            {
                "op": "round",
                "label": "rnd_boss_ccv",
                "size": 1.5,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [0.0, 0.0, 1.0], "offset": 10.0},
                            "convexity": "concave",
                            "expected_count": 2,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            },
        ],
        model_id=mid1,
        expected_revision=rev1,
    )
    assert j_cvx["status"] == "succeeded", j_cvx
    assert j_cvx["result"]["saved_file_reloaded_and_verified"] is True
    results.append(
        {
            "case": "FEAT-193_convex_concave_filter",
            "job_id": j_cvx["job_id"],
            "volume_mm3": j_cvx["result"]["inspection_summary"]["volume_mm3"],
        }
    )

    # 2. BUG-321: disk Ø40 with a central slot notch across +Y and -Y, splitting the R20 circle
    #    into 2 disconnected R20 arcs on the same circle (left arc and right arc).
    r = 20.0
    x0 = 5.0
    y0 = math.sqrt(r * r - x0 * x0)
    j_disc = submit_wait(
        [
            {
                "op": "sketch",
                "label": "sk_split_arc",
                "plane": "XY",
                "entities": [
                    {
                        "type": "arc",
                        "name": "a_right",
                        "three_points": [[x0, -y0], [r, 0.0], [x0, y0]],
                    },
                    {"type": "line", "name": "l_top_r", "start": [x0, y0], "end": [x0, 12.0]},
                    {"type": "line", "name": "l_top_m", "start": [x0, 12.0], "end": [-x0, 12.0]},
                    {"type": "line", "name": "l_top_l", "start": [-x0, 12.0], "end": [-x0, y0]},
                    {
                        "type": "arc",
                        "name": "a_left",
                        "three_points": [[-x0, y0], [-r, 0.0], [-x0, -y0]],
                    },
                    {"type": "line", "name": "l_bot_l", "start": [-x0, -y0], "end": [-x0, -12.0]},
                    {"type": "line", "name": "l_bot_m", "start": [-x0, -12.0], "end": [x0, -12.0]},
                    {"type": "line", "name": "l_bot_r", "start": [x0, -12.0], "end": [x0, -y0]},
                ],
            },
            {
                "op": "extrude",
                "label": "ext_split",
                "sketch": "sk_split_arc",
                "mode": "add",
                "depth": 10.0,
                "direction": "positive",
            },
        ],
        model_name=f"v093_arc_{suffix}",
        replace_if_exists=True,
    )
    assert j_disc["status"] == "succeeded", j_disc
    mid2 = j_disc["model_id"]
    rev2 = j_disc["revision"]

    j_bug321 = submit_wait(
        [
            {
                "op": "round",
                "label": "dry_split_arcs",
                "size": 1.0,
                "dry_run": True,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [0.0, 0.0, 1.0], "offset": 10.0},
                            "exclude_tangent_edges": True,
                            "expected_count": 8,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            }
        ],
        model_id=mid2,
        expected_revision=rev2,
        readonly=True,
    )
    assert j_bug321["status"] == "succeeded", j_bug321
    op_321 = j_bug321["result"]["operations"][0]
    dups = op_321.get("duplicate_circle_pairs", [])
    assert dups == [], (
        f"Disconnected co-circular arcs should NOT be flagged as duplicate_circle_pairs: {dups}"
    )
    results.append(
        {
            "case": "BUG-321_disconnected_arcs_no_false_dup",
            "job_id": j_bug321["job_id"],
            "duplicate_circle_pairs": dups,
        }
    )

    # Also test standalone exclude_tangent_edges=true on a simple 20x10x5 slot block (8 sharp edges)
    j_slot = submit_wait(
        [
            {
                "op": "sketch",
                "label": "sk_s",
                "plane": "XY",
                "entities": [
                    {
                        "type": "slot",
                        "name": "sl",
                        "start": [-5.0, 0.0],
                        "end": [5.0, 0.0],
                        "radius": 3.0,
                    }
                ],
            },
            {
                "op": "extrude",
                "label": "ext_s",
                "sketch": "sk_s",
                "mode": "add",
                "depth": 5.0,
                "direction": "positive",
            },
            {
                "op": "chamfer",
                "label": "ch_all_sharp",
                "size": 0.25,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "exclude_tangent_edges": True,
                            "expected_count": 8,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            },
        ],
        model_name=f"v093_tan_{suffix}",
        replace_if_exists=True,
    )
    assert j_slot["status"] == "succeeded", j_slot
    assert j_slot["result"]["saved_file_reloaded_and_verified"] is True
    results.append(
        {
            "case": "FEAT-193_standalone_exclude_tangent",
            "job_id": j_slot["job_id"],
            "volume_mm3": j_slot["result"]["inspection_summary"]["volume_mm3"],
        }
    )

    print(json.dumps({"passed": len(results), "results": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
