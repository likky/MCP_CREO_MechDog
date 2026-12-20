"""Live Creo 10 acceptance test for v0.96.0 (BUG-328..329, FEAT-205..206)."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from creo_mechdog import bridge, generic_bridge  # noqa: E402


def _submit_and_wait(
    operations: list[dict],
    model_name: str,
    timeout_s: int = 300,
) -> dict:
    sub = generic_bridge.submit(
        operations=operations,
        model_name=model_name,
        model_type="part",
        replace_if_exists=True,
        skip_preview=True,
        response_detail="compact",
    )
    job_id = sub["job_id"]
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        rec = bridge.read_json(bridge.job_path(job_id) / "job.json")
        st = rec.get("status")
        if st in ("succeeded", "failed", "unknown"):
            return rec
        time.sleep(0.5)
    raise TimeoutError(f"Job {job_id} timed out")


def test_bug329_sweep_first_feature_no_orphan_body() -> dict:
    ops = [
        {
            "op": "sketch",
            "label": "n1_path",
            "plane": "XY",
            "entities": [
                {"type": "line", "name": "l1", "start": [0, 0], "end": [0, 15]},
                {
                    "type": "arc",
                    "name": "a1",
                    "three_points": [
                        [0, 15],
                        [4.39339828220179, 25.6066017177982],
                        [15, 30],
                    ],
                },
                {"type": "line", "name": "l2", "start": [15, 30], "end": [30, 30]},
            ],
        },
        {
            "op": "sweep",
            "label": "n3_swp",
            "trajectory": "n1_path",
            "mode": "add",
            "profile": [
                {"type": "circle", "name": "od", "center": [0, 0], "diameter": 23.7},
                {"type": "circle", "name": "id", "center": [0, 0], "diameter": 15.7},
            ],
        },
    ]
    rec = _submit_and_wait(ops, "live_v096_bug329_elbow")
    assert rec["status"] == "succeeded", rec.get("message")
    res = rec["result"]
    assert res["saved_file_reloaded_and_verified"] is True
    insp = res["inspection_summary"]
    assert insp["counts"]["bodies"] == 1, f"Expected 1 body, got {insp['body_counts']}"
    assert insp["body_counts"]["without_material"] == 0, insp["body_counts"]
    assert abs(insp["volume_mm3"] - 13259.6612) < 0.05, insp["volume_mm3"]
    return {
        "job_id": rec["job_id"],
        "bodies": insp["counts"]["bodies"],
        "without_material": insp["body_counts"]["without_material"],
        "volume_mm3": insp["volume_mm3"],
    }


def test_feat205_feat206_bug328_follow_axis_pattern_mirror() -> dict:
    lug_profile = [
        {
            "type": "line",
            "name": "l1",
            "start": [-0.500274, -2.603632],
            "end": [2.328153, 0.224795],
        },
        {"type": "line", "name": "l2", "start": [2.328153, 0.224795], "end": [0.639134, 2.422917]},
        {
            "type": "arc",
            "name": "a1",
            "three_points": [
                [0.639134, 2.422917],
                [0.493557, 2.500635],
                [0.339123, 2.442480],
            ],
        },
        {
            "type": "line",
            "name": "l3",
            "start": [0.339123, 2.442480],
            "end": [-2.204046, -0.100689],
        },
        {
            "type": "arc",
            "name": "a2",
            "three_points": [
                [-2.204046, -0.100689],
                [-2.262200, -0.229098],
                [-2.221213, -0.363969],
            ],
        },
        {
            "type": "line",
            "name": "l4",
            "start": [-2.221213, -0.363969],
            "end": [-0.500274, -2.603632],
        },
    ]
    ops = [
        {
            "op": "datum_axis",
            "label": "z_axis",
            "references": [
                {"kind": "datum_plane", "axis": "x"},
                {"kind": "datum_plane", "axis": "y"},
            ],
        },
        {
            "op": "sketch",
            "label": "rim_sk",
            "plane": "XY",
            "entities": [
                {"type": "circle", "name": "od", "center": [0, 0], "diameter": 48.0},
                {"type": "circle", "name": "id", "center": [0, 0], "diameter": 42.0},
            ],
        },
        {
            "op": "extrude",
            "label": "rim_ext",
            "sketch": "rim_sk",
            "mode": "add",
            "direction": "symmetric",
            "depth": 25.0,
        },
        {
            "op": "helical_sweep",
            "label": "n11_lug",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "start_direction": [-1.0, 1.0, 0.0],
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "start_angle_deg": 0.0,
            "handedness": "right",
            "points_per_turn": 48,
            "frame_mode": "constant_normal_follow_axis",
            "twist_segments": 4,
            "profile": lug_profile,
            "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
            "mode": "add",
        },
        {
            "op": "axis_pattern",
            "label": "n12_pat",
            "leader": "n11_lug",
            "axis": {"kind": "datum_feature", "label": "z_axis"},
            "count": 10,
            "full_circle": True,
        },
        {
            "op": "mirror",
            "label": "n13_mir",
            "plane": {"kind": "datum_plane", "axis": "z"},
            "references": [{"kind": "feature", "label": "n12_pat"}],
        },
    ]
    rec = _submit_and_wait(ops, "live_v096_follow_axis_mirror")
    assert rec["status"] == "succeeded", rec.get("message")
    res = rec["result"]
    assert res["saved_file_reloaded_and_verified"] is True
    insp = res["inspection_summary"]
    bbox = insp["bounding_box_mm"]
    max_xy = max(abs(bbox["max"][0]), abs(bbox["min"][0]), abs(bbox["max"][1]), abs(bbox["min"][1]))
    assert abs(bbox["max"][2] - 12.5) < 0.01 and abs(bbox["min"][2] + 12.5) < 0.01, bbox
    # With follow_axis (4 twist segments), radial drift drops sharply from ~26.50 mm to <=25.80 mm
    assert max_xy <= 25.85, f"Expected max_xy <= 25.85 mm, got {max_xy}"
    return {
        "job_id": rec["job_id"],
        "volume_mm3": insp["volume_mm3"],
        "total_surface_area_mm2": insp["total_surface_area_mm2"],
        "max_xy_mm": max_xy,
        "z_range_mm": [bbox["min"][2], bbox["max"][2]],
    }


def main() -> int:
    results = {
        "bug329_sweep_orphan_body": test_bug329_sweep_first_feature_no_orphan_body(),
        "feat205_206_bug328_follow_axis_mirror": test_feat205_feat206_bug328_follow_axis_pattern_mirror(),
    }
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
