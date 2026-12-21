"""Live Creo 10 regression test for BUG-330 (constant_normal_follow_axis explicit profile_frame + internal seam overlap)."""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from creo_mechdog import bridge, generic_bridge  # noqa: E402


def _submit_and_wait(operations: list[dict], model_name: str, timeout_s: int = 360) -> dict:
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


def test_bug330_follow_axis_explicit_profile_frame_6seg_mirror() -> dict:
    u = [-math.sqrt(0.5), math.sqrt(0.5), 0.0]
    v = [math.sqrt(0.5), math.sqrt(0.5), 0.0]
    ops = [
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
            "label": "sk_rim",
            "plane": "XY",
            "entities": [
                {"type": "circle", "name": "c48", "center": [0, 0], "diameter": 48.0},
                {"type": "circle", "name": "c42", "center": [0, 0], "diameter": 42.0},
            ],
        },
        {
            "op": "extrude",
            "label": "ext_rim",
            "sketch": "sk_rim",
            "mode": "add",
            "direction": "symmetric",
            "depth": 25.0,
        },
        {
            "op": "helical_sweep",
            "label": "hs_tread",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "start_direction": u,
            "start_angle_deg": 0.0,
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "handedness": "right",
            "frame_mode": "constant_normal_follow_axis",
            "twist_segments": 6,
            "profile_frame": {"u_axis": u, "v_axis": v},
            "mode": "add",
            "profile": [
                {
                    "type": "line",
                    "name": "l1",
                    "start": [-1.487298, -2.194793],
                    "end": [-1.487298, 1.805207],
                },
                {
                    "type": "line",
                    "name": "l2",
                    "start": [-1.487298, 1.805207],
                    "end": [1.261325, 2.165197],
                },
                {
                    "type": "arc",
                    "name": "a1",
                    "three_points": [
                        [1.261325, 2.165197],
                        [1.419218, 2.117214],
                        [1.487298, 1.96689],
                    ],
                },
                {
                    "type": "line",
                    "name": "l3",
                    "start": [1.487298, 1.96689],
                    "end": [1.487298, -1.629694],
                },
                {
                    "type": "arc",
                    "name": "a2",
                    "three_points": [
                        [1.487298, -1.629694],
                        [1.437622, -1.761613],
                        [1.31327, -1.828],
                    ],
                },
                {
                    "type": "line",
                    "name": "l4",
                    "start": [1.31327, -1.828],
                    "end": [-1.487298, -2.194793],
                },
            ],
        },
        {
            "op": "axis_pattern",
            "label": "pat_tread",
            "leader": "hs_tread",
            "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
            "count": 10,
            "full_circle": True,
        },
        {
            "op": "mirror",
            "label": "mir_tread",
            "plane": {"kind": "datum_plane", "axis": "z"},
            "references": [{"kind": "feature", "label": "pat_tread"}],
        },
    ]
    rec = _submit_and_wait(ops, "live_bug330_tyre_6seg")
    assert rec["status"] == "succeeded", rec.get("message")
    res = rec["result"]
    assert res["saved_file_reloaded_and_verified"] is True
    insp = res["inspection_summary"]
    bbox = insp["bounding_box_mm"]
    # Z bounds must stay strictly within [-12.5, 12.5] despite internal seam overlap
    assert abs(bbox["min"][2] - (-12.5)) < 1e-3, bbox
    assert abs(bbox["max"][2] - 12.5) < 1e-3, bbox
    # Outer radial bound must stay tightly near 25.564 mm (not 26.33 mm!)
    max_xy = max(abs(bbox["min"][0]), abs(bbox["max"][0]), abs(bbox["min"][1]), abs(bbox["max"][1]))
    assert 25.45 <= max_xy <= 25.70, f"Unexpected radial envelope {max_xy}: {bbox}"
    return {
        "job_id": rec["job_id"],
        "model_id": rec["model_id"],
        "volume_mm3": insp["volume_mm3"],
        "max_xy_mm": round(max_xy, 4),
        "z_range_mm": [round(bbox["min"][2], 4), round(bbox["max"][2], 4)],
        "saved_file_reloaded_and_verified": res["saved_file_reloaded_and_verified"],
    }


def main() -> int:
    report = {
        "bug330_follow_axis_explicit_profile_frame_6seg_mirror": test_bug330_follow_axis_explicit_profile_frame_6seg_mirror()
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
