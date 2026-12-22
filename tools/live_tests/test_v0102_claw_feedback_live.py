"""Creo 10 live acceptance for v0.102.0 mechanical-claw feedback fixes.

Verifies on live Creo 10:
1. BUG-337: sweep profile_frame mismatch fails fast with actual section_frame and
   trajectory_reversed; aligned profile_frame succeeds with applied=True.
2. FEAT-222: full_round with edge_filter auto-pairs 2 symmetric open-end arms
   (4 edges -> 2 full-round sets) in a single op.
3. FEAT-220 + FEAT-221 + BUG-338:
   - creo_new_assembly + assemble 2 instances of a part;
   - replace part via replace_if_exists=True (new model_id, double height);
   - regenerate(reload_components=True, rebind_by_name=True) refreshes both
     instances in place (assembly volume doubles);
   - probe_points on the assembly model in world coordinates returns accurate
     inside_solid, hit_components, and merged material_intervals_world_mm, and
     is preserved in compact bounded_summary;
   - creo_new_assembly(model_name=..., replace_if_exists=True) replaces the
     same-name session assembly cleanly.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from creo_mechdog import bridge  # noqa: E402
from creo_mechdog import generic_bridge as general  # noqa: E402
from creo_mechdog.results.limits import bounded_summary  # noqa: E402


def _wait_job(job_id: str, timeout: float = 300.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        rec = bridge.read_json(bridge.job_path(job_id) / "job.json")
        if rec.get("status") in ("succeeded", "failed", "unknown_outcome"):
            return rec
        time.sleep(0.5)
    raise TimeoutError(f"Job {job_id} did not finish within {timeout}s")


def _run_case_1_sweep_profile_frame(stamp: str) -> dict:
    print("[1/3] BUG-337: sweep profile_frame fail-fast + trajectory_reversed ...", flush=True)
    # Build a 2-segment angled trajectory on XZ: (0,0)->(-65,0)->(-85,-30).
    traj_ops = [
        {
            "op": "sketch",
            "label": "traj_sk",
            "plane": "XZ",
            "offset": 0.0,
            "entities": [
                {"type": "line", "name": "l1", "start": [0.0, 0.0], "end": [-65.0, 0.0]},
                {"type": "line", "name": "l2", "start": [-65.0, 0.0], "end": [-85.0, -30.0]},
            ],
        },
        {
            "op": "sweep",
            "label": "bad_swp",
            "mode": "add",
            "trajectory": "traj_sk",
            # Intentionally orthogonal to Y (cannot lie in a plane containing Y unless u/v spans it):
            # Requesting XY plane ([1,0,0],[0,1,0]) fails regardless of which end Creo starts from
            # because neither segment is parallel to Z!
            "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
            "profile": [
                {"type": "rectangle", "name": "r1", "min": [-4.0, -7.5], "max": [4.0, 7.5]}
            ],
        },
    ]
    sub = general.submit(traj_ops, model_name=f"v102_swp_bad_{stamp}", replace_if_exists=True)
    rec = _wait_job(sub["job_id"])
    assert rec["status"] == "failed", (
        f"Expected misaligned profile_frame to fail, got {rec['status']}"
    )
    msg = str(rec.get("message") or "")
    assert "requested_frame_not_in_section_plane" in msg, f"Missing reason in message: {msg}"

    # Extract actual section_frame from failed operation receipt!
    ops_res = (rec.get("result") or {}).get("operations") or []
    swp_res = next((o for o in ops_res if o.get("op") == "sweep"), {})
    sg = swp_res.get("sweep_geometry") or {}
    sf = sg.get("section_frame") or {}
    assert sf.get("u_axis") and sf.get("v_axis"), f"Missing section_frame in failed receipt: {sg}"
    pfa = sg.get("profile_frame_alignment") or {}
    assert pfa.get("applied") is False, f"Expected applied=False: {pfa}"
    assert sg.get("trajectory_reversed") in (True, False), f"Missing trajectory_reversed: {sg}"

    # Now re-submit using the exact reported u_axis/v_axis!
    good_ops = [
        traj_ops[0],
        {
            "op": "sweep",
            "label": "good_swp",
            "mode": "add",
            "trajectory": "traj_sk",
            "profile_frame": {"u_axis": sf["u_axis"], "v_axis": sf["v_axis"]},
            "profile": [
                {"type": "rectangle", "name": "r1", "min": [-7.5, -4.0], "max": [7.5, 4.0]}
            ],
        },
    ]
    sub2 = general.submit(good_ops, model_name=f"v102_swp_ok_{stamp}", replace_if_exists=True)
    rec2 = _wait_job(sub2["job_id"])
    assert rec2["status"] == "succeeded", f"Aligned sweep failed: {rec2.get('message')}"
    assert rec2["result"].get("saved_file_reloaded_and_verified") is True
    swp2 = next(o for o in rec2["result"]["operations"] if o.get("op") == "sweep")
    sg2 = swp2.get("sweep_geometry") or {}
    assert (sg2.get("profile_frame_alignment") or {}).get("applied") is True
    assert sg2.get("trajectory_reversed") in (True, False)
    print(
        f"  OK: misaligned job={rec['job_id']} failed fast; aligned job={rec2['job_id']} "
        f"succeeded (trajectory_reversed={sg2.get('trajectory_reversed')})",
        flush=True,
    )
    return {
        "failed_job_id": rec["job_id"],
        "aligned_job_id": rec2["job_id"],
        "trajectory_reversed": sg2.get("trajectory_reversed"),
        "saved_file_reloaded_and_verified": rec2["result"].get("saved_file_reloaded_and_verified"),
    }


def _run_case_2_full_round_edge_filter(stamp: str) -> dict:
    print("[2/3] FEAT-222: full_round edge_filter auto-pairing 2 arms in 1 op ...", flush=True)
    # U-fork: base X in [0,20] Y in [-37.5,37.5], two arms X in [20,60] Y in [30,37.5] & [-37.5,-30],
    # extruded symmetric Z in [-7.5, 7.5] (15 mm thick).
    # Each arm's X=60 open end face is 7.5 (Y) x 15 (Z) with two 7.5 mm long opposing edges at Z=+-7.5!
    ops = [
        {
            "op": "sketch",
            "label": "fork_sk",
            "plane": "XY",
            "offset": 0.0,
            "entities": [
                {
                    "type": "polyline",
                    "name": "u_prof",
                    "closed": True,
                    "points": [
                        [0.0, -37.5],
                        [60.0, -37.5],
                        [60.0, -30.0],
                        [20.0, -30.0],
                        [20.0, 30.0],
                        [60.0, 30.0],
                        [60.0, 37.5],
                        [0.0, 37.5],
                    ],
                }
            ],
        },
        {
            "op": "extrude",
            "label": "fork_body",
            "sketch": "fork_sk",
            "mode": "add",
            "depth": 15.0,
            "direction": "symmetric",
        },
        {
            "op": "round",
            "label": "arms_full_round",
            "surface_type": "full_round",
            "reference_mode": "sequential",
            "references": [
                {
                    "edges": [
                        {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [1.0, 0.0, 0.0], "offset": 60.0},
                            "length_range_mm": [7.4, 7.6],
                            "expected_count": 4,
                        }
                    ]
                }
            ],
        },
    ]
    sub = general.submit(ops, model_name=f"v102_fr_{stamp}", replace_if_exists=True)
    rec = _wait_job(sub["job_id"])
    assert rec["status"] == "succeeded", f"full_round edge_filter failed: {rec.get('message')}"
    assert rec["result"].get("saved_file_reloaded_and_verified") is True
    rnd = next(o for o in rec["result"]["operations"] if o.get("op") == "round")
    dv = float(rnd.get("material_delta_mm3") or 0.0)
    expected_dv = -2.0 * 7.5 * (7.5 * 15.0 - 0.5 * math.pi * 7.5 * 7.5)
    assert abs(dv - expected_dv) < 0.25, f"Expected dV={expected_dv:.3f}, got {dv:.3f}"
    print(
        f"  OK: job={rec['job_id']} 4 edges auto-paired -> 2 full rounds in 1 op, "
        f"dV={dv:.3f} mm3 (expected {expected_dv:.3f})",
        flush=True,
    )
    return {
        "job_id": rec["job_id"],
        "material_delta_mm3": dv,
        "expected_delta_mm3": expected_dv,
        "saved_file_reloaded_and_verified": rec["result"].get("saved_file_reloaded_and_verified"),
    }


def _run_case_3_assembly_rebind_and_probe(stamp: str) -> dict:
    print(
        "[3/3] FEAT-220/221 + BUG-338: assembly replace_if_exists, rebind_by_name, asm probe_points ...",
        flush=True,
    )
    part_name = f"v102_blk_{stamp}"
    asm_name = f"v102_asm_{stamp}"

    # 3a. Create initial 10x10x10 part (V=1000)
    def box_ops(height: float) -> list[dict]:
        return [
            {
                "op": "sketch",
                "label": "b_sk",
                "plane": "XY",
                "offset": 0.0,
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [0.0, 0.0], "max": [10.0, 10.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "b_ext",
                "sketch": "b_sk",
                "mode": "add",
                "depth": height,
                "direction": "positive",
            },
        ]

    p1_sub = general.submit(box_ops(10.0), model_name=part_name, replace_if_exists=True)
    p1 = _wait_job(p1_sub["job_id"])
    assert p1["status"] == "succeeded", p1.get("message")
    p1_id = p1["model_id"]

    # 3b. Create assembly and assemble 2 instances of p1 (at [0,0,0] and [30,0,0])
    a_sub = general.submit([], model_name=asm_name, model_type="assembly", replace_if_exists=True)
    a0 = _wait_job(a_sub["job_id"])
    assert a0["status"] == "succeeded", a0.get("message")
    asm_id = a0["model_id"]

    ins_sub = general.submit(
        [
            {
                "op": "assemble_component",
                "label": "blk_1",
                "source_model_id": p1_id,
                "placement": "fixed",
                "translation": [0.0, 0.0, 0.0],
            },
            {
                "op": "assemble_component",
                "label": "blk_2",
                "source_model_id": p1_id,
                "placement": "fixed",
                "translation": [30.0, 0.0, 0.0],
            },
        ],
        model_id=asm_id,
        expected_revision=a0["revision"],
    )
    a1 = _wait_job(ins_sub["job_id"])
    assert a1["status"] == "succeeded", a1.get("message")
    vol_before = float(
        (a1["result"].get("inspection") or a1["result"].get("inspection_summary") or a1["result"])[
            "volume_mm3"
        ]
    )
    assert abs(vol_before - 2000.0) < 0.5, f"Expected 2000 mm3, got {vol_before}"

    # 3c. Replace part with same name (10x10x20, V=2000, new model_id)
    p2_sub = general.submit(box_ops(20.0), model_name=part_name, replace_if_exists=True)
    p2 = _wait_job(p2_sub["job_id"])
    assert p2["status"] == "succeeded", p2.get("message")
    p2_id = p2["model_id"]
    assert p2_id != p1_id

    # 3d. Rebind & reload assembly in place via rebind_by_name=True
    reb_sub = general.submit(
        [{"op": "regenerate", "reload_components": True, "rebind_by_name": True}],
        model_id=asm_id,
        expected_revision=a1["revision"],
    )
    a2 = _wait_job(reb_sub["job_id"])
    assert a2["status"] == "succeeded", f"rebind_by_name failed: {a2.get('message')}"
    assert a2["result"].get("saved_file_reloaded_and_verified") is True
    vol_after = float(
        (a2["result"].get("inspection") or a2["result"].get("inspection_summary") or a2["result"])[
            "volume_mm3"
        ]
    )
    assert abs(vol_after - 4000.0) < 0.5, f"Expected 4000 mm3 after rebind, got {vol_after}"

    # 3e. Probe points on the ASSEMBLY model (FEAT-221) and check compact summary (BUG-338)
    pr_sub = general.submit(
        [
            {
                "op": "probe_points",
                "points": [[5.0, 5.0, 15.0], [35.0, 5.0, 15.0], [20.0, 5.0, 15.0]],
                "direction": [1.0, 0.0, 0.0],
            }
        ],
        model_id=asm_id,
        readonly=True,
    )
    pr = _wait_job(pr_sub["job_id"])
    assert pr["status"] == "succeeded", f"Assembly probe_points failed: {pr.get('message')}"
    compact = bounded_summary(pr)
    pp = compact["result"]["operations"][0].get("probe_points")
    assert pp and pp.get("status") == "measured", f"probe_points missing from compact: {compact}"
    res_list = pp["results"]
    assert [r["inside_solid"] for r in res_list] == [True, True, False], (
        f"Unexpected inside: {res_list}"
    )
    assert len(res_list[0].get("hit_components") or []) == 1
    assert len(res_list[1].get("hit_components") or []) == 1
    assert len(res_list[2].get("hit_components") or []) == 0
    # Along +X from (20,5,15), intervals should be [0,10] (t=[-20,-10]) and [30,40] (t=[10,20])!
    w_ivs = res_list[2].get("material_intervals_world_mm") or []
    assert len(w_ivs) == 2, f"Expected 2 merged world intervals, got {w_ivs}"
    assert abs(w_ivs[0]["start_mm"][0] - 0.0) < 0.05 and abs(w_ivs[0]["end_mm"][0] - 10.0) < 0.05
    assert abs(w_ivs[1]["start_mm"][0] - 30.0) < 0.05 and abs(w_ivs[1]["end_mm"][0] - 40.0) < 0.05

    # 3f. Overwrite same-name assembly via replace_if_exists=True
    a_rep_sub = general.submit(
        [], model_name=asm_name, model_type="assembly", replace_if_exists=True
    )
    a_rep = _wait_job(a_rep_sub["job_id"])
    assert a_rep["status"] == "succeeded", (
        f"replace_if_exists assembly failed: {a_rep.get('message')}"
    )
    assert a_rep["result"].get("saved_file_reloaded_and_verified") is True

    print(
        f"  OK: rebind_by_name V {vol_before:.1f}->{vol_after:.1f} mm3 (job={a2['job_id']}); "
        f"asm probe_points compact ok (job={pr['job_id']}); replace_if_exists asm ok (job={a_rep['job_id']})",
        flush=True,
    )
    return {
        "rebind_job_id": a2["job_id"],
        "volume_before_mm3": vol_before,
        "volume_after_mm3": vol_after,
        "probe_job_id": pr["job_id"],
        "replace_asm_job_id": a_rep["job_id"],
    }


def main() -> int:
    stamp = time.strftime("%H%M%S")
    report = {
        "case_1_sweep_profile_frame": _run_case_1_sweep_profile_frame(stamp),
        "case_2_full_round_edge_filter": _run_case_2_full_round_edge_filter(stamp),
        "case_3_assembly_rebind_and_probe": _run_case_3_assembly_rebind_and_probe(stamp),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
