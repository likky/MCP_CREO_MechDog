"""Live Creo 10 regression for v0.99.0 rover feedback fixes (BUG-332, FEAT-212, FEAT-213)."""

from __future__ import annotations

import asyncio
import json
import math
import time

from creo_mechdog import schema
from creo_mechdog import server as mcp_server


def _ensure_ready() -> None:
    asyncio.run(mcp_server.creo_startup_status(retry=True))
    for _ in range(120):
        st = asyncio.run(mcp_server.creo_startup_status())
        state = st.get("state")
        if state == "ready":
            return
        if state in ("failed", "error"):
            raise RuntimeError(f"Creo startup failed: {st}")
        time.sleep(1.0)
    raise RuntimeError("Timed out waiting for Creo ready state")


def _wait_terminal(res: dict, detail: str = "compact") -> dict:
    if res.get("status") in ("succeeded", "failed"):
        return res
    return asyncio.run(
        mcp_server.creo_get_job(job_id=res["job_id"], detail=detail, wait_seconds=60)
    )


def _rev(model_id: str) -> int:
    return asyncio.run(mcp_server.creo_inspect_model(model_id=model_id, detail="compact"))[
        "revision"
    ]


def _run_plan(ops: list[dict], *, model_name: str | None = None, model_id: str | None = None):
    validated = schema.OPERATIONS.validate_python(ops)
    kwargs = {"operations": validated, "response_detail": "summary", "wait_seconds": 40}
    if model_id is not None:
        kwargs["model_id"] = model_id
        kwargs["expected_revision"] = _rev(model_id)
    else:
        kwargs["model_name"] = model_name
        kwargs["replace_if_exists"] = True
    return _wait_terminal(asyncio.run(mcp_server.creo_execute_plan(**kwargs)))


def _vol(res: dict) -> float:
    r = res.get("result") or res
    v = r.get("volume_mm3")
    if v is None:
        v = (r.get("inspection") or {}).get("volume_mm3")
    assert v is not None, f"Missing volume_mm3 in {res}"
    return float(v)


def test_bug332_tpipe_round_live() -> dict:
    """BUG-332: T PIPE R3 intersection round succeeds via edge_filter multiset + spline near_point + tangent chain."""
    base_ops = [
        {
            "op": "sketch",
            "label": "sk_main",
            "plane": "XY",
            "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "diameter": 19.7}],
        },
        {
            "op": "extrude",
            "label": "ext_main",
            "sketch": "sk_main",
            "mode": "add",
            "direction": "symmetric",
            "depth": 20.0,
        },
        {
            "op": "sketch",
            "label": "sk_branch",
            "plane": "XZ",
            "entities": [{"type": "circle", "name": "c2", "center": [0, 0], "diameter": 19.7}],
        },
        {
            "op": "extrude",
            "label": "ext_branch",
            "sketch": "sk_branch",
            "mode": "add",
            "direction": "positive",
            "depth": 20.0,
        },
        {
            "op": "sketch",
            "label": "sk_bore",
            "plane": "XY",
            "entities": [{"type": "circle", "name": "cb", "center": [0, 0], "diameter": 16.5}],
        },
        {
            "op": "extrude",
            "label": "cut_bore",
            "sketch": "sk_bore",
            "mode": "cut",
            "direction": "symmetric",
            "depth": 20.0,
        },
    ]
    res_base = _run_plan(base_ops, model_name="v099_tpipe_bug332")
    assert res_base["status"] == "succeeded", res_base
    mid = res_base["model_id"]
    vol_before = _vol(res_base)

    # 1. Negative check: half-chain (no propagate_tangent_chain) fails and reports open_tangent_chain_detected
    res_half = _run_plan(
        [
            {
                "op": "round",
                "label": "rnd_half_fail",
                "size": 3.0,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "adjacent_surface_types": ["cylinder", "cylinder"],
                            "exclude_tangent_edges": True,
                            "near_point_mm": [0, -9.85, 9.85],
                            "expected_count": 1,
                            "expected_count_mode": "closest",
                        }
                    },
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "adjacent_surface_types": ["cylinder", "cylinder"],
                            "exclude_tangent_edges": True,
                            "near_point_mm": [0, -9.85, -9.85],
                            "expected_count": 1,
                            "expected_count_mode": "closest",
                        }
                    },
                ],
            }
        ],
        model_id=mid,
    )
    assert res_half["status"] == "failed", f"Expected half-chain failure, got {res_half}"
    half_job = asyncio.run(mcp_server.creo_get_job(job_id=res_half["job_id"], detail="compact"))
    rfs = half_job.get("round_failure_summary") or {}
    assert rfs.get("open_tangent_chain_detected") is True, rfs
    assert rfs.get("missing_tangent_neighbor_ids"), rfs

    # 2. Positive check: propagate_tangent_chain=True with closest near_point_mm selects all 4 splines & succeeds!
    res_ok = _run_plan(
        [
            {
                "op": "round",
                "label": "rnd_tpipe_r3",
                "size": 3.0,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "adjacent_surface_types": ["cylinder", "cylinder"],
                            "exclude_tangent_edges": True,
                            "near_point_mm": [0, -9.85, 9.85],
                            "expected_count": 1,
                            "expected_count_mode": "closest",
                            "propagate_tangent_chain": True,
                        }
                    },
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "adjacent_surface_types": ["cylinder", "cylinder"],
                            "exclude_tangent_edges": True,
                            "near_point_mm": [0, -9.85, -9.85],
                            "expected_count": 1,
                            "expected_count_mode": "closest",
                            "propagate_tangent_chain": True,
                        }
                    },
                ],
            }
        ],
        model_id=mid,
    )
    assert res_ok["status"] == "succeeded", res_ok
    result_ok = res_ok["result"]
    assert result_ok["saved_file_reloaded_and_verified"] is True
    vol_after = _vol(res_ok)
    delta = vol_after - vol_before
    assert delta > 20.0, f"Expected concave R3 fillet addition > 20 mm^3, got {delta}"

    return {
        "model_id": mid,
        "job_id": res_ok["job_id"],
        "volume_before_mm3": vol_before,
        "volume_after_mm3": vol_after,
        "fillet_delta_mm3": delta,
        "half_chain_open_tangent_detected": rfs.get("open_tangent_chain_detected"),
        "half_chain_missing_ids": rfs.get("missing_tangent_neighbor_ids"),
    }


def test_feat212_assembly_obb_bbox_live() -> dict:
    """FEAT-212: assembly inspection reports both exact tight bounding_box_mm and SolidWorks-compatible obb_corners_bounding_box_mm."""
    cyl_res = _run_plan(
        [
            {
                "op": "sketch",
                "label": "sk_cyl",
                "plane": "XY",
                "entities": [{"type": "circle", "name": "c", "center": [0, 0], "diameter": 51.3}],
            },
            {
                "op": "extrude",
                "label": "ext_cyl",
                "sketch": "sk_cyl",
                "mode": "add",
                "direction": "symmetric",
                "depth": 10.0,
            },
        ],
        model_name="v099_feat212_cyl",
    )
    assert cyl_res["status"] == "succeeded", cyl_res
    cyl_id = cyl_res["model_id"]

    ts = int(time.time()) % 100000
    asm = asyncio.run(mcp_server.creo_new_assembly(model_name=f"v099_feat212_asm_{ts}"))
    asm_id = asm["model_id"]
    res_asm = _run_plan(
        [
            {
                "op": "assemble_component",
                "label": "cyl_rot",
                "source_model_id": cyl_id,
                "placement": "fixed",
                "rotation": [0, 0, 5.11],
                "translation": [-5.30, 0, 0],
            }
        ],
        model_id=asm_id,
    )
    assert res_asm["status"] == "succeeded", res_asm
    assert res_asm["result"]["saved_file_reloaded_and_verified"] is True

    insp = asyncio.run(mcp_server.creo_inspect_model(model_id=asm_id, detail="compact"))
    summary = insp["inspection"]
    tight = summary["bounding_box_mm"]
    obb = summary["obb_corners_bounding_box_mm"]
    assert abs(tight["min"][0] - (-30.95)) < 0.02, tight
    assert abs(tight["max"][0] - 20.35) < 0.02, tight
    exp_half = 25.65 * (math.cos(math.radians(5.11)) + math.sin(math.radians(5.11)))
    assert abs(obb["min"][0] - (-5.30 - exp_half)) < 0.05, obb
    assert abs(obb["max"][0] - (-5.30 + exp_half)) < 0.05, obb
    assert obb["basis"] == "transformed_component_local_aabb_corners"
    return {
        "assembly_id": asm_id,
        "tight_bbox_x": [tight["min"][0], tight["max"][0]],
        "obb_corners_bbox_x": [obb["min"][0], obb["max"][0]],
    }


def test_feat213_recorded_constraints_live() -> dict:
    """FEAT-213: placement='fixed_with_constraints' and preserve_fixed_pose=True preserve exact transform + record mates."""
    box_res = _run_plan(
        [
            {
                "op": "sketch",
                "label": "sk_blk",
                "plane": "XY",
                "entities": [
                    {
                        "type": "rectangle",
                        "name": "r",
                        "center": [0, 0],
                        "width": 20.0,
                        "height": 20.0,
                    }
                ],
            },
            {
                "op": "extrude",
                "label": "ext_blk",
                "sketch": "sk_blk",
                "mode": "add",
                "direction": "positive",
                "depth": 10.0,
            },
        ],
        model_name="v099_feat213_blk",
    )
    assert box_res["status"] == "succeeded", box_res
    box_id = box_res["model_id"]

    ts = int(time.time()) % 100000
    asm = asyncio.run(mcp_server.creo_new_assembly(model_name=f"v099_feat213_asm_{ts}"))
    asm_id = asm["model_id"]

    # Assemble base at origin, then second block at authoritative offset pose with fixed_with_constraints
    res_1 = _run_plan(
        [
            {
                "op": "assemble_component",
                "label": "base_blk",
                "source_model_id": box_id,
                "placement": "fixed",
                "translation": [0, 0, 0],
            },
            {
                "op": "assemble_component",
                "label": "top_blk",
                "source_model_id": box_id,
                "placement": "fixed_with_constraints",
                "translation": [35.0, 12.5, 4.0],
                "rotation": [0, 0, 15.0],
                "constraints": [
                    {
                        "type": "mate",
                        "assembly_component": "base_blk",
                        "assembly_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "tolerance_mm": 0.1,
                            "axis": [0, 0, 1],
                            "points_mm": [[0, 0, 10.0]],
                        },
                        "component_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "tolerance_mm": 0.1,
                            "axis": [0, 0, -1],
                            "points_mm": [[0, 0, 0.0]],
                        },
                    }
                ],
            },
        ],
        model_id=asm_id,
    )
    assert res_1["status"] == "succeeded", res_1
    assert res_1["result"]["saved_file_reloaded_and_verified"] is True

    insp = asyncio.run(
        mcp_server.creo_inspect_model(model_id=asm_id, detail="full", section="components")
    )
    comps = (insp.get("data") or {}).get("components") or []
    top_comp = next(
        c
        for c in comps
        if str(c.get("label") or c.get("feature_name") or c.get("name") or "").upper() == "TOP_BLK"
    )
    trf = top_comp["transform"]
    assert abs(trf[3][0] - 35.0) < 1e-4, trf
    assert abs(trf[3][1] - 12.5) < 1e-4, trf
    assert abs(trf[3][2] - 4.0) < 1e-4, trf
    cs = top_comp["constraints"]
    types = [c.get("type_name") for c in cs]
    assert "fix" in types, cs
    mate_cs = [c for c in cs if c.get("type_name") == "mate"]
    assert len(mate_cs) == 1, cs
    assert mate_cs[0].get("inactive") is True, mate_cs[0]

    # Also test component_constraints(preserve_fixed_pose=True) on top_blk with 2 constraints
    res_2 = _run_plan(
        [
            {
                "op": "component_constraints",
                "component": "top_blk",
                "preserve_fixed_pose": True,
                "constraints": [
                    {
                        "type": "mate",
                        "assembly_component": "base_blk",
                        "assembly_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "tolerance_mm": 0.1,
                            "axis": [0, 0, 1],
                            "points_mm": [[0, 0, 10.0]],
                        },
                        "component_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "tolerance_mm": 0.1,
                            "axis": [0, 0, -1],
                            "points_mm": [[0, 0, 0.0]],
                        },
                    },
                    {
                        "type": "align",
                        "assembly_component": "base_blk",
                        "assembly_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "tolerance_mm": 0.1,
                            "axis": [1, 0, 0],
                            "points_mm": [[10.0, 0, 5.0]],
                        },
                        "component_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "tolerance_mm": 0.1,
                            "axis": [1, 0, 0],
                            "points_mm": [[10.0, 0, 5.0]],
                        },
                    },
                ],
            }
        ],
        model_id=asm_id,
    )
    assert res_2["status"] == "succeeded", res_2
    assert res_2["result"]["saved_file_reloaded_and_verified"] is True

    insp2 = asyncio.run(
        mcp_server.creo_inspect_model(model_id=asm_id, detail="full", section="components")
    )
    comps2 = (insp2.get("data") or {}).get("components") or []
    top_comp2 = next(
        c
        for c in comps2
        if str(c.get("label") or c.get("feature_name") or c.get("name") or "").upper() == "TOP_BLK"
    )
    trf2 = top_comp2["transform"]
    assert abs(trf2[3][0] - 35.0) < 1e-4, trf2
    assert abs(trf2[3][1] - 12.5) < 1e-4, trf2
    assert abs(trf2[3][2] - 4.0) < 1e-4, trf2
    cs2 = top_comp2["constraints"]
    assert len(cs2) == 3, cs2  # 1 fixed + 2 inactive recorded constraints
    inactive_cs2 = [c for c in cs2 if c.get("inactive") is True]
    assert len(inactive_cs2) == 2, cs2

    return {
        "assembly_id": asm_id,
        "job_id_1": res_1["job_id"],
        "job_id_2": res_2["job_id"],
        "translation_preserved": trf2[3][:3],
        "constraint_types": [c.get("type_name") for c in cs2],
        "inactive_count": len(inactive_cs2),
    }


def main() -> None:
    _ensure_ready()
    summary = {
        "bug332_tpipe_round": test_bug332_tpipe_round_live(),
        "feat212_assembly_obb_bbox": test_feat212_assembly_obb_bbox_live(),
        "feat213_recorded_constraints": test_feat213_recorded_constraints_live(),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
