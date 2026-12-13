"""Live Creo 10 verification for BUG-280 (P1-4, P1-5, P2-5, P3-9).

Run:
    python tools/live_tests/test_bug280_live.py
"""

from __future__ import annotations

import json
import math
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from creo_mechdog import bridge  # noqa: E402
from creo_mechdog import generic_bridge as general  # noqa: E402

RUN_TAG = uuid.uuid4().hex[:6]


def run_job(
    ops: list[dict],
    *,
    model_id: str | None = None,
    name: str | None = None,
    model_type: str = "part",
) -> dict:
    model_name = f"{name}_{RUN_TAG}" if name else None
    exp_rev = None
    if model_id is not None:
        exp_rev = general.inspect_model(model_id, detail="compact")["revision"]
    kwargs: dict = {"model_id": model_id, "expected_revision": exp_rev, "model_name": model_name}
    if model_id is None:
        kwargs["model_type"] = model_type
    sub = general.submit(ops, **kwargs)
    job_id = sub["job_id"]
    deadline = time.time() + 180.0
    while time.time() < deadline:
        job = bridge.get_job(job_id, detail="compact")
        if job.get("status") in ("succeeded", "failed", "cancelled"):
            if job.get("status") == "succeeded":
                ops_res = bridge.get_job(job_id, detail="full", section="operations_result")
                job["_ops_result"] = ops_res.get("data", {}).get("operations_result", [])
            return job
        time.sleep(0.5)
    raise TimeoutError(f"Job {job_id} timed out")


def main() -> int:
    evidence: dict = {}

    # --- Scenario 1 (P1-4): Disjoint tangent arc pair snapped & extruded in Creo 10 ---
    print("=== Scenario 1: P1-4 disjoint tangent arc pair snap + extrude ===")
    c1, r1 = (5.0118, 42.4167), 1.126
    c2, r2 = (2.5490, 44.2580), 1.949
    a12 = math.degrees(math.atan2(c2[1] - c1[1], c2[0] - c1[0])) % 360.0
    a21 = (a12 + 180.0) % 360.0
    a1_start = (a12 - 40.0) % 360.0
    a2_end = (a21 + 40.0) % 360.0
    p1_start = [
        c1[0] + r1 * math.cos(math.radians(a1_start)),
        c1[1] + r1 * math.sin(math.radians(a1_start)),
    ]
    p2_end = [
        c2[0] + r2 * math.cos(math.radians(a2_end)),
        c2[1] + r2 * math.sin(math.radians(a2_end)),
    ]
    corner = [c2[0] - 2.0, c1[1] - 2.0]
    job1 = run_job(
        [
            {
                "op": "sketch",
                "label": "sk_tan",
                "plane": "XY",
                "snap_endpoints": True,
                "max_endpoint_move_mm": 0.001,
                "closure_tolerance_mm": 0.001,
                "entities": [
                    {
                        "type": "arc",
                        "name": "seg4",
                        "center": list(c1),
                        "radius": r1,
                        "start_angle": a1_start,
                        "end_angle": a12,
                        "dir": 1,
                    },
                    {
                        "type": "arc",
                        "name": "seg5",
                        "center": list(c2),
                        "radius": r2,
                        "start_angle": a21,
                        "end_angle": a2_end,
                        "dir": 1,
                    },
                    {"type": "line", "name": "l1", "start": p2_end, "end": corner},
                    {"type": "line", "name": "l2", "start": corner, "end": p1_start},
                ],
            },
            {
                "op": "extrude",
                "label": "ext_tan",
                "sketch": "sk_tan",
                "depth": 2.0,
                "mode": "add",
            },
        ],
        name="t_b280_tan",
    )
    assert job1["status"] == "succeeded", f"Scenario 1 failed: {job1.get('message')}"
    res1 = job1["result"]
    assert res1["saved_file_reloaded_and_verified"] is True
    vol1 = res1["inspection_summary"]["volume_mm3"]
    assert 1.0 < vol1 < 20.0, f"Unexpected volume: {vol1}"
    evidence["scenario_1_p1_4_tangent_arc_snap"] = {
        "job_id": job1["job_id"],
        "model_id": job1["model_id"],
        "volume_mm3": vol1,
        "saved_file_reloaded_and_verified": True,
    }
    print(f"Scenario 1 PASSED: vol={vol1:.4f} mm3")

    # --- Scenario 2 (P1-5): Thin plate R=0.5 (2*R = thickness 1.0) twin-edge diagnostics ---
    print("=== Scenario 2: P1-5 thin-plate twin-edge round diagnostics ===")
    job2_base = run_job(
        [
            {
                "op": "sketch",
                "label": "sk_plate",
                "plane": "XY",
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [-10.0, -5.0], "max": [10.0, 5.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "plate",
                "sketch": "sk_plate",
                "depth": 1.0,
                "mode": "add",
            },
        ],
        name="t_b280_rnd",
    )
    assert job2_base["status"] == "succeeded", f"Scenario 2 base failed: {job2_base.get('message')}"
    mid2 = job2_base["model_id"]
    plate_edges = general.inspect_model(mid2, detail="full", section="edges")["data"]["edges"]
    long_edges = []
    for e in plate_edges:
        s, t = e.get("start"), e.get("end")
        if isinstance(s, list) and isinstance(t, list) and abs(s[0] - t[0]) > 15.0:
            long_edges.append(e["id"])
    assert len(long_edges) == 4, f"Expected 4 length-20 edges, got {long_edges}"
    job2_dry = run_job(
        [
            {
                "op": "round",
                "label": "r_dry",
                "size": 0.5,
                "dry_run": True,
                "references": [{"edge": {"kind": "edge", "id": eid}} for eid in long_edges],
            }
        ],
        model_id=mid2,
    )
    assert job2_dry["status"] == "succeeded", (
        f"Scenario 2 dry_run failed: {job2_dry.get('message')}"
    )
    dry_op = job2_dry["_ops_result"][0]
    deg = dry_op["degenerate_full_round"]
    assert deg["mutually_exclusive"] is True
    assert deg["twin_pair_count"] >= 2
    assert "split opposing edges by adjacent face" in deg["guidance"]
    evidence["scenario_2_p1_5_twin_edge_dry_run"] = {
        "job_id": job2_dry["job_id"],
        "model_id": mid2,
        "twin_pair_count": deg["twin_pair_count"],
        "mutually_exclusive": deg["mutually_exclusive"],
    }
    print(f"Scenario 2 PASSED: twin_pair_count={deg['twin_pair_count']}")

    # --- Scenario 3 (P2-5): Non-principal face-frame sketch + mirror_plane="XZ" ---
    print("=== Scenario 3: P2-5 non-principal face-frame mirror_plane ===")
    job3 = run_job(
        [
            {
                "op": "sketch",
                "label": "sk_blk",
                "plane": "XZ",
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [-10.0, -5.0], "max": [10.0, 5.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "blk",
                "sketch": "sk_blk",
                "depth": 2.0,
                "direction": "symmetric",
                "mode": "add",
            },
            {
                "op": "sketch",
                "label": "sk_pit",
                "plane": {
                    "reference": {"kind": "plane", "normal": [0.0, 1.0, 0.0], "offset": 1.0},
                    "origin": [0.0, 1.0, 0.0],
                    "u_axis": [1.0, 0.0, 0.0],
                    "v_axis": [0.0, 0.0, -1.0],
                },
                "entities": [
                    {"type": "rectangle", "name": "pit", "min": [-2.0, -2.0], "max": [2.0, 2.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "cut_pit",
                "sketch": "sk_pit",
                "mode": "cut",
                "direction": "negative",
                "depth": 0.2,
                "mirror_plane": "XZ",
            },
        ],
        name="t_b280_mir",
    )
    assert job3["status"] == "succeeded", f"Scenario 3 failed: {job3.get('message')}"
    res3 = job3["result"]
    assert res3["saved_file_reloaded_and_verified"] is True
    vol3 = res3["inspection_summary"]["volume_mm3"]
    # 20*10*2 = 400.0; two 4*4*0.2 = 3.2 pits -> 393.6 mm3
    assert abs(vol3 - 393.6) < 0.05, f"Expected 393.6 mm3, got {vol3}"
    evidence["scenario_3_p2_5_face_frame_mirror_plane"] = {
        "job_id": job3["job_id"],
        "model_id": job3["model_id"],
        "volume_mm3": vol3,
        "expected_volume_mm3": 393.6,
        "saved_file_reloaded_and_verified": True,
    }
    print(f"Scenario 3 PASSED: vol={vol3:.4f} mm3 (expected 393.6)")

    # --- Scenario 4 (P3-9): creo_regenerate(reload_components=True) reloads updated part ---
    print("=== Scenario 4: P3-9 assembly regenerate reload_components ===")
    job4_part = run_job(
        [
            {
                "op": "sketch",
                "label": "sk_cube",
                "plane": "XY",
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [0.0, 0.0], "max": [10.0, 10.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "cube",
                "sketch": "sk_cube",
                "depth": 10.0,
                "mode": "add",
            },
        ],
        name="t_b280_p",
    )
    assert job4_part["status"] == "succeeded"
    part_id = job4_part["model_id"]

    job4_asm = run_job(
        [
            {
                "op": "assemble_component",
                "label": "c_cube",
                "source_model_id": part_id,
                "placement": "fixed",
            }
        ],
        name="t_b280_a",
        model_type="assembly",
    )
    assert job4_asm["status"] == "succeeded", f"Scenario 4 asm failed: {job4_asm.get('message')}"
    asm_id = job4_asm["model_id"]
    vol_asm_before = job4_asm["result"]["inspection_summary"]["volume_mm3"]
    assert abs(vol_asm_before - 1000.0) < 0.1

    # Edit source part: add 10x10x5 boss on top -> V = 1500 mm3
    job4_part_edit = run_job(
        [
            {
                "op": "sketch",
                "label": "sk_boss",
                "plane": "XY",
                "offset": 10.0,
                "entities": [
                    {"type": "rectangle", "name": "r2", "min": [0.0, 0.0], "max": [10.0, 10.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "boss",
                "sketch": "sk_boss",
                "depth": 5.0,
                "mode": "add",
            },
        ],
        model_id=part_id,
    )
    assert job4_part_edit["status"] == "succeeded"
    assert abs(job4_part_edit["result"]["inspection_summary"]["volume_mm3"] - 1500.0) < 0.1

    # Default regenerate (reload_components=False): keeps 1000 mm3 and reports stale_component_sources
    job4_reg_no = run_job([{"op": "regenerate"}], model_id=asm_id)
    assert job4_reg_no["status"] == "succeeded"
    op_no = job4_reg_no["_ops_result"][0]
    assert op_no["components_reloaded"] is False
    assert len(op_no["stale_component_sources"]) == 1
    assert abs(job4_reg_no["result"]["inspection_summary"]["volume_mm3"] - 1000.0) < 0.1

    # Regenerate with reload_components=True: refreshes snapshot to 1500 mm3
    job4_reg_yes = run_job([{"op": "regenerate", "reload_components": True}], model_id=asm_id)
    assert job4_reg_yes["status"] == "succeeded", f"Reload failed: {job4_reg_yes.get('message')}"
    res4_yes = job4_reg_yes["result"]
    assert res4_yes["saved_file_reloaded_and_verified"] is True
    op_yes = job4_reg_yes["_ops_result"][0]
    assert op_yes["components_reloaded"] is True
    assert op_yes["reloaded_component_count"] == 1
    vol_asm_after = res4_yes["inspection_summary"]["volume_mm3"]
    assert abs(vol_asm_after - 1500.0) < 0.1, (
        f"Expected 1500.0 mm3 after reload, got {vol_asm_after}"
    )
    evidence["scenario_4_p3_9_reload_components"] = {
        "part_model_id": part_id,
        "assembly_model_id": asm_id,
        "regen_default_job_id": job4_reg_no["job_id"],
        "regen_reload_job_id": job4_reg_yes["job_id"],
        "volume_before_mm3": vol_asm_before,
        "volume_after_mm3": vol_asm_after,
        "reloaded_component_count": op_yes["reloaded_component_count"],
        "saved_file_reloaded_and_verified": True,
    }
    print(f"Scenario 4 PASSED: asm vol {vol_asm_before:.1f} -> {vol_asm_after:.1f} mm3")

    out_path = ROOT / "build" / "bug280_live_evidence.json"
    out_path.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print(f"\nALL 4 LIVE SCENARIOS PASSED! Evidence saved to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
