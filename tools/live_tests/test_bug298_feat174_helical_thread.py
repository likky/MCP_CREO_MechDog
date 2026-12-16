"""Live Creo 10 acceptance for BUG-298 & FEAT-174:
1. 60-turn M6x0.25 external thread along +Y on a D6x20 shaft using default
   frame_mode='constant_axis' (PRO_FRAME_PIVOT_DIR + PRO_FRAME_CONSTANT +
   profile_frame u=+radial_outward, v=+Y). Verifies:
   - zero cumulative twist (radial outline == +/-3.000 mm, not +/-3.0558)
   - outer cylinder surface area genuinely cut (not internal hollow tunnel)
   - compact receipt preserves sweep_geometry.section_frame & helical_sweep
   - summary receipt exposes top-level result.center_of_gravity_mm
2. 150-turn M6x0.25 external thread (2400 segments > 2047) verifying
   auto_chunk=True phase-continuous 2-chunk expansion and reload.
"""

from __future__ import annotations

import json
import math
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from creo_mechdog import bridge  # noqa: E402
from creo_mechdog import generic_bridge as gb  # noqa: E402

TERMINAL = {"succeeded", "failed", "cancelled", "unknown_outcome", "aborted"}


def _wait_job(job_id: str, timeout: float = 240.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            job = bridge.get_job(job_id, detail="full")
        except (PermissionError, json.JSONDecodeError):
            time.sleep(0.2)
            continue
        if job.get("status") in TERMINAL:
            return job
        time.sleep(0.5)
    raise TimeoutError(f"Job {job_id} timed out after {timeout}s")


def _m6_profile_radial_outward() -> list[dict]:
    # Helix trajectory radius R_helix = 2.91981 mm (pitch diameter region).
    # Axial tooth profile directly in (u = +radial_outward, v = +Y axis):
    # - root at r = 2.86470 => u = -0.05511, v = +/-0.03125
    # - outer extended along 30 deg flank slope to r = 3.05 => u = +0.13019, v = +/-0.13825
    return [
        {
            "type": "polyline",
            "name": "m6_tooth",
            "points": [
                [-0.05511, -0.03125],
                [0.13019, -0.13825],
                [0.13019, 0.13825],
                [-0.05511, 0.03125],
            ],
            "closed": True,
        }
    ]


def _run_m6_case(tag: str, turns: int, shaft_len: float, pts_per_turn: int = 16) -> dict:
    part_name = f"{tag}_{uuid.uuid4().hex[:6]}"
    ops = [
        {
            "op": "sketch",
            "label": "sk_rod",
            "plane": "XZ",
            "entities": [{"type": "circle", "name": "c", "center": [0.0, 0.0], "radius": 3.0}],
        },
        {
            "op": "extrude",
            "label": "rod",
            "sketch": "sk_rod",
            "depth": shaft_len,
            "direction": "negative",
        },
        {
            "op": "helical_sweep",
            "label": "m6_thr",
            "origin": [0.0, 2.0, 0.0],
            "axis": [0.0, 1.0, 0.0],
            "radius": 2.91981,
            "pitch": 0.25,
            "turns": float(turns),
            "points_per_turn": pts_per_turn,
            "mode": "cut",
            "profile": _m6_profile_radial_outward(),
        },
        {"op": "save"},
    ]
    submitted = gb.submit(ops, model_name=part_name)
    job = _wait_job(submitted["job_id"])
    if job.get("status") != "succeeded":
        raise AssertionError(f"{tag} failed: {json.dumps(job, ensure_ascii=False)[:1800]}")

    summary = bridge.get_job(job["job_id"], detail="summary")
    compact = bridge.get_job(job["job_id"], detail="compact")
    model_id = submitted.get("model_id") or job.get("model_id")
    insp_full = gb.inspect_model(model_id, detail="full", section="surfaces")
    insp_compact = gb.inspect_model(model_id, detail="compact").get("inspection") or {}

    res_summary = summary.get("result") or {}
    if not res_summary.get("saved_file_reloaded_and_verified"):
        raise AssertionError(f"{tag}: saved_file_reloaded_and_verified is not True")
    cg = res_summary.get("center_of_gravity_mm")
    if not (isinstance(cg, list) and len(cg) == 3):
        raise AssertionError(
            f"{tag}: summary missing top-level center_of_gravity_mm: {res_summary}"
        )

    # Verify compact preserves sweep_geometry & helical_sweep
    compact_ops = (compact.get("result") or {}).get("operations") or []
    sweep_ops = [o for o in compact_ops if o.get("op") == "sweep"]
    if not sweep_ops:
        raise AssertionError(f"{tag}: no sweep op in compact result")
    for s_op in sweep_ops:
        sg = s_op.get("sweep_geometry") or {}
        if sg.get("frame_mode") != "pivot_dir":
            raise AssertionError(f"{tag}: expected frame_mode=pivot_dir, got {sg}")
        if not (sg.get("profile_frame_alignment") or {}).get("applied"):
            raise AssertionError(f"{tag}: profile_frame_alignment not applied: {sg}")
        if not sg.get("section_frame"):
            raise AssertionError(f"{tag}: section_frame missing in compact sweep_geometry")
        if not s_op.get("helical_sweep"):
            raise AssertionError(f"{tag}: helical_sweep metadata missing in compact")

    # Verify outer cylinder surface area was genuinely cut (NOT intact 2*pi*R*L)
    raw_data = insp_full.get("data")
    if isinstance(raw_data, dict):
        surfaces = raw_data.get("surfaces") or raw_data.get("items") or []
    elif isinstance(raw_data, list):
        surfaces = raw_data
    else:
        surfaces = (insp_full.get("inspection") or {}).get("surfaces") or []
    outer_cyl_area = sum(
        float(s.get("area_mm2") or 0.0)
        for s in surfaces
        if isinstance(s, dict)
        and s.get("type") == 36
        and abs(float(s.get("radius") or 0.0) - 3.0) < 0.02
    )
    intact_cyl_area = 2.0 * math.pi * 3.0 * shaft_len
    expected_cut_skin = 2.0 * math.pi * 3.0 * turns * 0.21875
    if outer_cyl_area <= 1.0 or outer_cyl_area > intact_cyl_area - 0.7 * expected_cut_skin:
        raise AssertionError(
            f"{tag}: outer cylinder skin was NOT cut! outer_cyl_area={outer_cyl_area:.2f} "
            f"vs intact={intact_cyl_area:.2f} (expected cut ~{expected_cut_skin:.2f})"
        )

    # Verify radial envelope stays strictly at +/-3.000 (zero twist overshoot!)
    bbox = insp_compact.get("native_outline_mm") or insp_compact.get("bounding_box_mm") or {}
    bmin = bbox.get("min") or [0, 0, 0]
    bmax = bbox.get("max") or [0, 0, 0]
    max_radial = max(abs(bmin[0]), abs(bmax[0]), abs(bmin[2]), abs(bmax[2]))
    if abs(max_radial - 3.0) > 0.005:
        raise AssertionError(
            f"{tag}: radial envelope drifted from 3.000 mm: max_radial={max_radial:.6f}, bbox={bbox}"
        )

    vol = float(insp_compact.get("volume_mm3") or 0.0)
    rod_vol = math.pi * 9.0 * shaft_len
    removed_vol = rod_vol - vol
    # Expected groove volume per turn: trapezoidal area * mean circumference
    # r_root=2.86470 (w=0.0625), r_outer=3.0 (w=0.21875), depth=0.1353
    # area = 0.5*(0.0625+0.21875)*0.1353 = 0.0190266 mm^2, circ ~ 2*pi*2.948 ~ 18.52 mm => 0.352 mm^3/turn
    expected_removed = 0.352 * turns
    rel_vol_err = abs(removed_vol - expected_removed) / expected_removed
    if rel_vol_err > 0.05:
        raise AssertionError(
            f"{tag}: removed volume {removed_vol:.3f} deviates from expected {expected_removed:.3f} ({rel_vol_err:.2%})"
        )

    return {
        "job_id": job["job_id"],
        "model_id": model_id,
        "turns": turns,
        "chunk_count": len(sweep_ops),
        "helical_sweep_meta": sweep_ops[0].get("helical_sweep"),
        "volume_mm3": vol,
        "removed_volume_mm3": removed_vol,
        "expected_removed_mm3": expected_removed,
        "rel_removed_err": rel_vol_err,
        "outer_cyl_area_mm2": outer_cyl_area,
        "intact_cyl_area_mm2": intact_cyl_area,
        "max_radial_mm": max_radial,
        "center_of_gravity_mm": cg,
        "saved_file_reloaded_and_verified": True,
    }


def main() -> int:
    report = {"cases": {}}
    report["cases"]["m6_60_turns_single_chunk"] = _run_m6_case(
        "b298_m6_60t", turns=60, shaft_len=20.0
    )
    report["cases"]["m6_150_turns_auto_chunk"] = _run_m6_case(
        "b298_m6_150t", turns=150, shaft_len=42.0
    )
    if report["cases"]["m6_150_turns_auto_chunk"]["chunk_count"] != 2:
        raise AssertionError(
            f"Expected 2 chunks for 150 turns, got {report['cases']['m6_150_turns_auto_chunk']}"
        )
    report["passed"] = True
    out_dir = ROOT / "build" / "bug298_live"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"report_{time.strftime('%Y%m%dT%H%M%S')}.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Report written to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
