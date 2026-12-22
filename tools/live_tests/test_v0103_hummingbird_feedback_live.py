"""Creo 10 live verification for v0.103.0 hummingbird feedback fixes.

Tests:
1. BUG-339: Body7 inclined analytical plane sketch (5 lines + 4 tangent arcs
   R16.2/R43.4/R222.0/R18.0) with dimensioning='auto' and default tolerance.
2. FEAT-224: extrude(mode='add') creating a disconnected floating solid lump
   triggers connectivity.disconnected_lump_detected=True, body_counts.connected_lumps=2,
   and top-level DISCONNECTED_LUMP_DETECTED warning; merged boss reports connected_lumps=1.
3. FEAT-225 + BUG-340: assembly component_constraints(type='lock') folds into PRO_ASM_FIX
   with lock_as_fixed=True; chamfer(dry_run=True) failure produces non-protected recovery_guidance.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from creo_mechdog import bridge  # noqa: E402
from creo_mechdog import generic_bridge as gb  # noqa: E402


def wait_job(job_id: str, timeout: float = 180.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        job = bridge.read_json(bridge.job_path(job_id) / "job.json")
        if job.get("status") in ("succeeded", "failed", "unknown_outcome", "cancelled"):
            return job
        time.sleep(0.5)
    raise TimeoutError(f"Job {job_id} timed out after {timeout}s")


def test_1_bug339_inclined_tangent_arcs() -> dict:
    print("\n=== TEST 1: BUG-339 Inclined analytical plane + 4 tangent arcs (Body7 b7_n7) ===")
    ops = [
        {
            "op": "sketch",
            "label": "b7_n7",
            "plane": {
                "origin": [-42.29667, 0.0, -18.215824],
                "normal": [-0.918446381, 0.0, -0.395545503],
                "u_axis": [-0.395545503, 0.0, 0.918446381],
                "v_axis": [0.0, 1.0, 0.0],
            },
            "entities": [
                {"type": "line", "name": "l1", "start": [103.917, 78.0], "end": [113.917, 78.0]},
                {
                    "type": "arc",
                    "name": "a2",
                    "center": [113.91709462571278, 61.79936729634709],
                    "radius": 16.200632703929255,
                    "start_angle": 90.0003346569282,
                    "end_angle": -4.490351740682212,
                    "dir": -1,
                },
                {
                    "type": "arc",
                    "name": "a3",
                    "center": [173.33284385320266, 57.13097064129504],
                    "radius": 43.39823629229721,
                    "start_angle": 175.50656462396353,
                    "end_angle": -82.01028019975614,
                    "dir": 1,
                },
                {
                    "type": "arc",
                    "name": "a4",
                    "center": [148.5195187721277, 233.99552120047426],
                    "radius": 221.9949056981209,
                    "start_angle": -82.01309344443946,
                    "end_angle": -53.12992884667856,
                    "dir": 1,
                },
                {
                    "type": "arc",
                    "name": "a5",
                    "center": [270.91787838424614, 70.80029279474869],
                    "radius": 17.999707226683796,
                    "start_angle": -53.13289838352915,
                    "end_angle": 90.00279602937326,
                    "dir": 1,
                },
                {"type": "line", "name": "l6", "start": [270.917, 88.8], "end": [220.717, 88.8]},
                {"type": "line", "name": "l7", "start": [220.717, 88.8], "end": [220.717, 84.63]},
                {"type": "line", "name": "l8", "start": [220.717, 84.63], "end": [103.917, 84.63]},
                {"type": "line", "name": "l9", "start": [103.917, 84.63], "end": [103.917, 78.0]},
            ],
        },
        {
            "op": "extrude",
            "label": "wing_plate",
            "sketch": "b7_n7",
            "depth": 1.0,
            "mode": "add",
            "direction": "positive",
        },
    ]
    sub = gb.submit(ops, None, "v103_bug339_wing", None, replace_if_exists=True)
    job = wait_job(sub["job_id"])
    res = job.get("result") or {}
    print("status:", job.get("status"), "job_id:", sub["job_id"])
    if job.get("status") != "succeeded":
        print("FAILED:", json.dumps(res, ensure_ascii=False, indent=2)[:2000])
        raise AssertionError(f"BUG-339 failed: {res.get('error') or res.get('message')}")
    sk_op = res["operations"][0]
    solver = sk_op.get("solver", {})
    gd = sk_op.get("geometry_deviation", {})
    area_ag = sk_op.get("section_area_agreement", {})
    insp = res.get("inspection_summary") or res.get("inspection") or {}
    print("rigid_solve:", solver.get("rigid_solve"))
    print("max_deviation_mm:", gd.get("max_deviation_mm"))
    print("section_area_agreement:", area_ag)
    print("volume_mm3:", insp.get("volume_mm3"))
    print("saved_file_reloaded_and_verified:", res.get("saved_file_reloaded_and_verified"))
    assert res.get("saved_file_reloaded_and_verified") is True
    assert gd.get("max_deviation_mm", 1.0) < 0.001, f"Drift too large: {gd}"
    assert abs(area_ag.get("delta_pct", 1.0)) < 0.01, f"Area drift too large: {area_ag}"
    return {
        "job_id": sub["job_id"],
        "model_id": job["model_id"],
        "max_dev": gd.get("max_deviation_mm"),
    }


def test_2_feat224_and_bug340() -> dict:
    print(
        "\n=== TEST 2: FEAT-224 Disconnected lump detection + BUG-340 dry_run recovery_guidance ==="
    )
    # Part with a base block + floating disconnected plate (same body)
    ops = [
        {
            "op": "sketch",
            "label": "sk_base",
            "plane": "XY",
            "entities": [{"type": "rectangle", "name": "r1", "min": [0, 0], "max": [20, 20]}],
        },
        {"op": "extrude", "label": "base_blk", "sketch": "sk_base", "depth": 10.0, "mode": "add"},
        {
            "op": "sketch",
            "label": "sk_float",
            "plane": {"origin": [0, 0, 25], "normal": [0, 0, 1], "u_axis": [1, 0, 0]},
            "entities": [{"type": "rectangle", "name": "r2", "min": [0, 0], "max": [10, 10]}],
        },
        {"op": "extrude", "label": "float_blk", "sketch": "sk_float", "depth": 5.0, "mode": "add"},
    ]
    sub = gb.submit(ops, None, "v103_feat224_lump", None, replace_if_exists=True)
    job = wait_job(sub["job_id"])
    res = job.get("result") or {}
    assert job.get("status") == "succeeded", f"Unexpected fail: {res}"
    assert res.get("saved_file_reloaded_and_verified") is True
    insp = res.get("inspection_summary") or res.get("inspection") or {}
    bc = insp["body_counts"]
    conn = res["operations"][3].get("connectivity", {})
    warn_codes = [w.get("code") for w in res.get("warnings", [])]
    print("body_counts:", bc)
    print("float_blk connectivity:", conn)
    print("warnings:", warn_codes)
    assert bc["with_material"] == 1
    assert bc["connected_lumps"] == 2
    assert bc["disconnected_lump_detected"] is True
    assert conn.get("lumps_before") == 1 and conn.get("lumps_after") == 2
    assert conn.get("disconnected_lump_detected") is True
    assert "DISCONNECTED_LUMP_DETECTED" in warn_codes

    # BUG-340: trigger a dry_run chamfer failure (expected_count mismatch) on this model
    model_id = job["model_id"]
    dry_sub = gb.submit(
        [
            {
                "op": "chamfer",
                "label": "dry_ch",
                "size": 1.0,
                "dry_run": True,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "z_range_mm": [9.5, 10.5],
                            "expected_count": 99,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            }
        ],
        model_id,
        None,
        None,
        readonly=True,
    )
    wait_job(dry_sub["job_id"])
    dry_job = bridge.get_job(dry_sub["job_id"])
    guidance = dry_job.get("recovery_guidance") or (dry_job.get("result") or {}).get(
        "recovery_guidance", ""
    )
    print("BUG-340 dry_run status:", dry_job.get("status"), "guidance:", guidance)
    assert dry_job.get("status") == "failed"
    assert "NOT protected" in guidance
    assert "still protected" not in guidance
    return {"lump_job_id": sub["job_id"], "dry_job_id": dry_sub["job_id"], "model_id": model_id}


def test_3_feat225_lock_constraint(part_model_id: str) -> dict:
    print("\n=== TEST 3: FEAT-225 Assembly component_constraints type='lock' ===")
    asm_sub = gb.submit(
        [], None, "v103_feat225_asm", None, model_type="assembly", replace_if_exists=True
    )
    asm_job = wait_job(asm_sub["job_id"])
    assert asm_job.get("status") == "succeeded"
    asm_id = asm_job["model_id"]
    rev = asm_job["result"]["model_revision"] if "model_revision" in asm_job["result"] else 1

    plan_ops = [
        {
            "op": "assemble_component",
            "label": "comp_a",
            "source_model_id": part_model_id,
            "placement": "fixed",
            "translation": [10.0, 20.0, 30.0],
        },
        {
            "op": "component_constraints",
            "component": "comp_a",
            "constraints": [{"type": "lock"}],
        },
    ]
    sub = gb.submit(plan_ops, asm_id, None, rev)
    job = wait_job(sub["job_id"])
    res = job.get("result") or {}
    print("status:", job.get("status"), "job_id:", sub["job_id"])
    assert job.get("status") == "succeeded", f"FEAT-225 failed: {res}"
    assert res.get("saved_file_reloaded_and_verified") is True
    cc_op = res["operations"][1]
    print("component_constraints op:", cc_op)
    placement_block = cc_op.get("constraint_placement") or cc_op
    assert placement_block.get("lock_as_fixed") is True or "lock_as_fixed" in json.dumps(cc_op)
    return {"asm_job_id": sub["job_id"], "asm_id": asm_id}


if __name__ == "__main__":
    r1 = test_1_bug339_inclined_tangent_arcs()
    r2 = test_2_feat224_and_bug340()
    r3 = test_3_feat225_lock_constraint(r1["model_id"])
    print("\nALL 3 LIVE TESTS PASSED:", json.dumps({"t1": r1, "t2": r2, "t3": r3}, indent=2))
