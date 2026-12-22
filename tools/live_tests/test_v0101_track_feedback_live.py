"""Creo 10 live acceptance for v0.101.0 rubber-track feedback fixes (FEAT-217, BUG-336)."""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from creo_mechdog import bridge  # noqa: E402
from creo_mechdog import generic_bridge as general


def _wait_job(job_id: str, timeout: float = 300.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        rec = bridge.read_json(bridge.job_path(job_id) / "job.json")
        if rec.get("status") in ("succeeded", "failed", "unknown_outcome"):
            return rec
        time.sleep(0.5)
    raise TimeoutError(f"Job {job_id} did not finish within {timeout}s")


def _circle_path(n_pts: int, radius: float) -> list[list[float]]:
    return [
        [
            round(radius * math.cos(2.0 * math.pi * i / n_pts), 6),
            round(radius * math.sin(2.0 * math.pi * i / n_pts), 6),
        ]
        for i in range(n_pts)
    ]


def main() -> int:
    stamp = time.strftime("%H%M%S")
    model_name = f"v0101_track_{stamp}"

    # 1. Create a ring belt solid: outer R=120, inner R=100, symmetric Z=+-30 (depth=60).
    base_ops = [
        {
            "op": "sketch",
            "label": "belt_ring_k",
            "plane": "XY",
            "offset": 0.0,
            "entities": [
                {"type": "circle", "name": "outer_c", "center": [0.0, 0.0], "radius": 120.0},
                {"type": "circle", "name": "inner_c", "center": [0.0, 0.0], "radius": 100.0},
            ],
        },
        {
            "op": "extrude",
            "label": "belt_ring",
            "sketch": "belt_ring_k",
            "mode": "add",
            "direction": "symmetric",
            "depth": 60.0,
        },
    ]
    sub0 = general.submit(base_ops, model_name=model_name, replace_if_exists=True)
    rec0 = _wait_job(sub0["job_id"])
    assert rec0["status"] == "succeeded", f"Base ring failed: {rec0.get('message')}"
    assert rec0["result"]["saved_file_reloaded_and_verified"] is True
    model_id = rec0["model_id"]
    rev = rec0["revision"]
    v0 = float(rec0["result"]["inspection_summary"]["volume_mm3"])
    print(f"[1/3] Base ring succeeded: model_id={model_id}, rev={rev}, V0={v0:.2f} mm3")

    # 2. FEAT-217: 621-point closed path (>500), 24 window cuts with auto single-sketch batching (2 ops).
    path_621 = _circle_path(621, 110.0)
    cut_op = {
        "op": "curve_array_extrude",
        "label": "drive_win",
        "plane": "XY",
        "path_points": path_621,
        "closed": True,
        "count": 24,
        "align_tangent": True,
        "profile": [{"type": "rectangle", "name": "win", "min": [-4.0, -4.0], "max": [4.0, 4.0]}],
        "mode": "cut",
        "direction": "symmetric",
        "depth": 70.0,
    }
    sub1 = general.submit([cut_op], model_id=model_id, expected_revision=rev)
    assert sub1["operations_accepted"] == 2, (
        f"Expected single-sketch batching (2 ops), got {sub1['operations_accepted']}"
    )
    rec1 = _wait_job(sub1["job_id"])
    assert rec1["status"] == "succeeded", f"Batched curve_array cut failed: {rec1.get('message')}"
    assert rec1["result"]["saved_file_reloaded_and_verified"] is True
    rev = rec1["revision"]
    v1 = float(rec1["result"]["inspection_summary"]["volume_mm3"])
    dv_cut = v1 - v0
    expected_dv_cut = -24.0 * 8.0 * 8.0 * 60.0  # -92160 mm3
    assert abs(dv_cut - expected_dv_cut) < 50.0, (
        f"Cut delta mismatch: got {dv_cut:.2f}, expected {expected_dv_cut:.2f}"
    )
    print(
        f"[2/3] Batched 24-station cut (621 pts -> 2 ops) succeeded: "
        f"job={sub1['job_id']}, dV={dv_cut:.2f} mm3 (expected {expected_dv_cut:.2f})"
    )

    # 3. FEAT-217: plane_mode="radial" with alternating station_profiles + draft_angle=15 deg.
    path_120 = _circle_path(120, 110.0)
    lug_a = [{"type": "rectangle", "name": "lug_a", "min": [-6.0, 4.0], "max": [6.0, 22.0]}]
    lug_b = [{"type": "rectangle", "name": "lug_b", "min": [-6.0, -22.0], "max": [6.0, -4.0]}]
    radial_op = {
        "op": "curve_array_extrude",
        "label": "tread_lug",
        "plane": "XY",
        "plane_mode": "radial",
        "radial_side": "outer",
        "radial_offset": 16.0,
        "path_points": path_120,
        "closed": True,
        "count": 8,
        "station_profiles": [lug_a, lug_b],
        "mode": "add",
        "direction": "negative",
        "depth": 10.0,
        "draft_angle": 15.0,
    }
    sub2 = general.submit([radial_op], model_id=model_id, expected_revision=rev)
    assert sub2["operations_accepted"] == 16
    rec2 = _wait_job(sub2["job_id"])
    assert rec2["status"] == "succeeded", f"Radial drafted lugs failed: {rec2.get('message')}"
    assert rec2["result"]["saved_file_reloaded_and_verified"] is True
    rev = rec2["revision"]
    v2 = float(rec2["result"]["inspection_summary"]["volume_mm3"])
    dv_lug = v2 - v1
    assert dv_lug > 10000.0, f"Expected positive lug material gain, got {dv_lug:.2f}"
    bodies = rec2["result"]["inspection_summary"]["counts"]["bodies"]
    assert bodies == 1, f"Expected single merged solid body, got {bodies}"
    print(
        f"[3/3] Radial 8-station alternating drafted lugs succeeded: "
        f"job={sub2['job_id']}, dV=+{dv_lug:.2f} mm3, bodies={bodies}"
    )

    # 4. BUG-336: probe_points world-coordinate intervals and interval_basis.
    probe = general.probe_points(
        model_id=model_id,
        points=[
            [110.0, 0.0, 50.0],  # above window #1 (center at (110, 0)) -> should see empty Z
            [
                110.0 * math.cos(math.pi / 24.0),
                110.0 * math.sin(math.pi / 24.0),
                50.0,
            ],  # between windows -> solid Z=[-30, 30]
            [123.0, 0.0, 13.0],  # inside station 1 lug_a (Z in [4, 22], R in [120, 126])
        ],
        direction=[0.0, 0.0, 1.0],
    )
    assert probe["status"] == "measured"
    assert probe["interval_basis"] == "signed_offset_along_unit_direction_from_point_mm"
    assert probe["inside_solid_method"] == "three_non_axis_ray_majority_vote"
    r_win, r_wall, r_lug = probe["results"]
    assert r_win["inside_solid"] is False
    assert r_win["material_intervals_mm"] == []
    assert r_win["material_intervals_world_mm"] == []

    assert r_wall["interval_origin_mm"] == r_wall["point_mm"]
    assert len(r_wall["material_intervals_mm"]) == 1
    assert len(r_wall["material_intervals_world_mm"]) == 1
    t0, t1 = r_wall["material_intervals_mm"][0]
    w0 = r_wall["material_intervals_world_mm"][0]
    assert abs(t0 - (-80.0)) < 0.05 and abs(t1 - (-20.0)) < 0.05, f"Unexpected offset: {[t0, t1]}"
    assert abs(w0["start_mm"][2] - (-30.0)) < 0.05, f"Unexpected world start: {w0}"
    assert abs(w0["end_mm"][2] - 30.0) < 0.05, f"Unexpected world end: {w0}"
    assert abs(w0["length_mm"] - 60.0) < 0.05

    assert r_lug["inside_solid"] is True, f"Expected inside lug_a, got {r_lug}"

    summary = {
        "model_id": model_id,
        "revision": rev,
        "jobs": {
            "base_ring": sub0["job_id"],
            "batched_windows": sub1["job_id"],
            "radial_lugs": sub2["job_id"],
            "probe_points": probe["job_id"],
        },
        "volumes_mm3": {"base": v0, "after_cut": v1, "after_lugs": v2},
        "deltas_mm3": {"cut": dv_cut, "lugs": dv_lug},
        "probe_wall_offset_mm": [t0, t1],
        "probe_wall_world_mm": w0,
    }
    print("LIVE_ACCEPTANCE_SUMMARY:", json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
