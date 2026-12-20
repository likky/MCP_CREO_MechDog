"""Creo 10 live acceptance test for v0.95.0 (FEAT-199..204, BUG-326..327)."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from creo_mechdog import (  # noqa: E402
    bridge,
    creo_startup,
    generic_bridge,
    model_replay,
    session_candidates,
    session_choice,
)


def _vol(res: dict) -> float:
    if isinstance(res.get("volume_mm3"), (int, float)):
        return float(res["volume_mm3"])
    return float((res.get("inspection_summary") or res.get("inspection") or {})["volume_mm3"])


def _wait_job(job_id: str, timeout: float = 240.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        manifest = bridge.read_json(bridge.job_path(job_id) / "job.json")
        if manifest.get("status") in ("succeeded", "failed", "unknown"):
            return manifest
        time.sleep(1.0)
    raise TimeoutError(f"Job {job_id} timed out after {timeout}s")


def main() -> int:
    # 0. Verify session readiness and session_groups diagnostic (FEAT-199)
    status = bridge.session_status()
    if not status.get("connected"):
        raise RuntimeError(f"Creo session not connected: {status}")
    snap = creo_startup.process_snapshot(creo_startup.Settings.load())
    cand = session_candidates.build(snap, session_choice.describe(bridge.config()))
    assert cand.get("session_group_count", 0) >= 1, f"Expected >=1 session group: {cand}"
    print(
        f"[OK] FEAT-199 session_groups={cand['session_group_count']} "
        f"(responsive={cand['responsive_session_count']}, "
        f"unresponsive={cand['unresponsive_session_count']})"
    )

    # 1. Step 1: Build part with 3um degenerate sketch sliver (BUG-327) + arc-profile helical_sweep (BUG-326) + axis_pattern
    tag = str(int(time.time()))[-6:]
    model_name = f"v095_live_{tag}"
    ops_step1 = [
        {
            "op": "sketch",
            "label": "sk_hub",
            "plane": "XY",
            "entities": [
                {"type": "line", "name": "l1", "start": [-12.0, -12.0], "end": [12.0, -12.0]},
                {
                    "type": "line",
                    "name": "l_sliver",
                    "start": [12.0, -12.0],
                    "end": [12.003, -12.0],
                },
                {"type": "line", "name": "l2", "start": [12.003, -12.0], "end": [12.0, 12.0]},
                {"type": "line", "name": "l3", "start": [12.0, 12.0], "end": [-12.0, 12.0]},
                {"type": "line", "name": "l4", "start": [-12.0, 12.0], "end": [-12.0, -12.0]},
            ],
        },
        {
            "op": "extrude",
            "label": "hub",
            "sketch": "sk_hub",
            "depth": 10.0,
            "direction": "symmetric",
        },
        {
            "op": "helical_sweep",
            "label": "lug",
            "origin": [0.0, 0.0, 0.0],
            "axis": [0.0, 0.0, 1.0],
            "radius": 12.0,
            "pitch": 80.0,
            "turns": 0.1,
            "start_angle_deg": 0.0,
            "handedness": "right",
            "constant_normal_direction": {"kind": "datum_plane", "axis": "z", "offset": 0.0},
            "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
            "profile": [
                {"type": "line", "name": "p1", "start": [-1.5, -1.5], "end": [1.5, -1.5]},
                {
                    "type": "arc",
                    "name": "p2",
                    "center": [1.5, 0.0],
                    "start": [1.5, -1.5],
                    "end": [1.5, 1.5],
                    "dir": 1,
                },
                {"type": "line", "name": "p3", "start": [1.5, 1.5], "end": [-1.5, 1.5]},
                {"type": "line", "name": "p4", "start": [-1.5, 1.5], "end": [-1.5, -1.5]},
            ],
        },
        {
            "op": "datum_axis",
            "label": "ax_z",
            "references": [
                {"kind": "datum_plane", "axis": "x", "offset": 0.0},
                {"kind": "datum_plane", "axis": "y", "offset": 0.0},
            ],
        },
        {
            "op": "axis_pattern",
            "label": "lug_pat",
            "leader": "lug",
            "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
            "count": 4,
            "full_circle": True,
        },
    ]
    sub1 = generic_bridge.submit(ops_step1, None, model_name, None, None, replace_if_exists=True)
    j1 = _wait_job(sub1["job_id"])
    assert j1["status"] == "succeeded", f"Step 1 failed: {j1}"
    r1 = j1["result"]
    assert r1.get("saved_file_reloaded_and_verified") is True
    model_id = j1["model_id"]
    rev1 = j1["revision"]

    # Check BUG-326 sweep_geometry.profile_point_to_world_mapping
    swp_op = next(op for op in r1["operations"] if op.get("label") == "lug")
    swp_geo = swp_op.get("sweep_geometry") or {}
    mapping = swp_geo.get("profile_point_to_world_mapping") or {}
    samples = mapping.get("sample_points_world_mm") or []
    assert len(samples) >= 2, f"Expected sample_points_world_mm in sweep_geometry: {swp_geo}"
    print(f"[OK] BUG-326/BUG-327 step1 vol={_vol(r1):.4f} samples={len(samples)}")

    # 2. Step 2: Cross-plan mirror of lug_pat -> verify FEAT-200 expansion_map in compact view
    ops_step2 = [
        {
            "op": "mirror",
            "label": "lug_pat_mir",
            "plane": {"kind": "datum_plane", "axis": "z", "offset": 0.0},
            "references": [{"kind": "feature", "label": "lug_pat"}],
            "keep_original": True,
        }
    ]
    sub2 = generic_bridge.submit(ops_step2, model_id, None, rev1, None)
    j2 = _wait_job(sub2["job_id"])
    assert j2["status"] == "succeeded", f"Step 2 mirror failed: {j2}"
    r2 = j2["result"]
    assert r2.get("saved_file_reloaded_and_verified") is True
    compact_j2 = bridge.compact_job(j2)
    c_ops = compact_j2["result"]["operations"]
    mir_op = next(op for op in c_ops if op.get("label") == "lug_pat_mir")
    assert mir_op.get("mirror_expanded") is True
    assert mir_op.get("feature_level_mirror") is False
    assert isinstance(mir_op.get("expansion_map"), list) and len(mir_op["expansion_map"]) >= 1
    assert len(mir_op["expansion_map"][0].get("expanded_features", [])) >= 1
    print(f"[OK] FEAT-200 mirror expansion_map={mir_op['expansion_map']}")

    # 3. Inspect cross_cad_surface_summary (FEAT-204)
    insp = generic_bridge.inspect_model(model_id, detail="compact")
    assert isinstance(insp.get("surface_type_summary"), dict)
    assert isinstance(insp.get("cross_cad_surface_summary"), dict)
    print(
        f"[OK] FEAT-204 surface_type_summary={list(insp['surface_type_summary'].keys())} "
        f"cross_cad={list(insp['cross_cad_surface_summary'].keys())} "
        f"aliases={insp.get('surface_type_aliases')}"
    )

    # 4. Replay model from recorded plan (FEAT-203)
    extracted = model_replay.extract_model_replay_plan(model_id)
    assert extracted["replayable"] is True, f"Replay plan not replayable: {extracted}"
    assert extracted["operation_count"] >= 6, (
        f"Expected >=6 ops, got {extracted['operation_count']}"
    )
    sub3 = generic_bridge.submit(
        extracted["operations"],
        None,
        f"{model_name}_replayed",
        None,
        None,
        replace_if_exists=True,
    )
    j3 = _wait_job(sub3["job_id"])
    assert j3["status"] == "succeeded", f"Replay job failed: {j3}"
    r3 = j3["result"]
    assert r3.get("saved_file_reloaded_and_verified") is True
    vol_diff = abs(_vol(r3) - _vol(r2))
    assert vol_diff < 0.05, f"Replay volume mismatch: {_vol(r3)} vs {_vol(r2)}"
    print(
        f"[OK] FEAT-203 replay vol={_vol(r3):.4f} vs orig={_vol(r2):.4f} (diff={vol_diff:.6f} mm3)"
    )
    print("ALL 4/4 LIVE ACCEPTANCE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
