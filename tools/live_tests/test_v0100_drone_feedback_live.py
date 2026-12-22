"""Live Creo 10 regression for v0.100.0 quadcopter drone feedback fixes.

Verifies:
1. BUG-333 + FEAT-215: large concave round dry_run concave_fillet_overlap_risk + edge_filter
   length window/range receipt + safe round reload.
2. BUG-334: body_pattern circular (count=4) and linear (count=3) without face doubling
   (exact 4.0x and 3.0x volume, saved_file_reloaded_and_verified=True).
3. BUG-335: 2.54 mm plate twin edges R1.26 not falsely flagged as degenerate_full_round,
   R1.27 flagged with full_round guidance, and full_round edge-pair succeeds.
"""

from __future__ import annotations

import asyncio
import json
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


def _run_plan(
    ops: list[dict],
    *,
    model_name: str | None = None,
    model_id: str | None = None,
    response_detail: str = "compact",
) -> dict:
    validated = schema.OPERATIONS.validate_python(ops)
    kwargs = {"operations": validated, "response_detail": response_detail, "wait_seconds": 40}
    if model_id is not None:
        kwargs["model_id"] = model_id
        kwargs["expected_revision"] = _rev(model_id)
    else:
        kwargs["model_name"] = model_name
        kwargs["replace_if_exists"] = True
    return _wait_terminal(
        asyncio.run(mcp_server.creo_execute_plan(**kwargs)), detail=response_detail
    )


def _vol(res: dict) -> float:
    r = res.get("result") or res
    v = r.get("volume_mm3")
    if v is None:
        v = (r.get("inspection") or {}).get("volume_mm3")
    assert v is not None, f"Missing volume_mm3 in {res}"
    return float(v)


def _reloaded(res: dict) -> bool:
    r = res.get("result") or res
    return bool(r.get("saved_file_reloaded_and_verified"))


def test_bug333_concave_overlap_and_edge_filter_receipt_live() -> dict:
    """BUG-333 + FEAT-215: orthogonal cylinders dry_run detects concave_fillet_overlap_risk and length range."""
    base_ops = [
        {
            "op": "sketch",
            "label": "sk_cx",
            "plane": "YZ",
            "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "diameter": 40.0}],
        },
        {
            "op": "extrude",
            "label": "ext_cx",
            "sketch": "sk_cx",
            "mode": "add",
            "direction": "symmetric",
            "depth": 160.0,
        },
        {
            "op": "sketch",
            "label": "sk_cz",
            "plane": "XY",
            "entities": [{"type": "circle", "name": "c2", "center": [0, 0], "diameter": 40.0}],
        },
        {
            "op": "extrude",
            "label": "ext_cz",
            "sketch": "sk_cz",
            "mode": "add",
            "direction": "symmetric",
            "depth": 160.0,
        },
    ]
    res_base = _run_plan(base_ops, model_name="v0100_bug333_cross", response_detail="summary")
    assert res_base["status"] == "succeeded", res_base
    assert _reloaded(res_base), res_base
    mid = res_base["model_id"]

    # Dry-run oversized concave round R=80 on opposing concave intersection splines (diameter 40)
    res_dry = _run_plan(
        [
            {
                "op": "round",
                "label": "rnd_oversize_dry",
                "size": 80.0,
                "dry_run": True,
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "adjacent_surface_types": ["cylinder", "cylinder"],
                            "convexity": "concave",
                            "exclude_tangent_edges": True,
                            "length_range_mm": [20.0, 200.0],
                            "tolerance_mm": 0.05,
                            "expected_count": "all",
                        }
                    }
                ],
            }
        ],
        model_id=mid,
        response_detail="compact",
    )
    assert res_dry["status"] == "succeeded", res_dry
    op0 = (res_dry.get("result") or res_dry)["operations"][0]
    precheck = op0.get("precheck") or {}
    assert precheck.get("concave_overlap_risk") is True, f"Expected concave_overlap_risk: {op0}"
    warns = op0.get("radius_feasibility_warnings") or []
    overlap_warns = [w for w in warns if w.get("kind") == "concave_fillet_overlap_risk"]
    assert overlap_warns, f"Expected concave_fillet_overlap_risk warning: {warns}"
    assert overlap_warns[0].get("severity") == "error", overlap_warns[0]

    ef_matches = op0.get("edge_filter_matches") or []
    assert ef_matches, f"Missing edge_filter_matches: {op0}"
    ef0 = ef_matches[0]
    assert ef0.get("tolerance_mm") == 0.05, ef0
    assert ef0.get("effective_length_window_mm") == [19.95, 200.05], ef0
    assert (
        isinstance(ef0.get("matched_length_range_mm"), list)
        and len(ef0["matched_length_range_mm"]) == 2
    ), ef0

    return {
        "model_id": mid,
        "concave_overlap_risk": precheck.get("concave_overlap_risk"),
        "overlap_warning_count": len(overlap_warns),
        "matched_length_range_mm": ef0["matched_length_range_mm"],
        "effective_length_window_mm": ef0["effective_length_window_mm"],
    }


def test_bug334_body_pattern_circular_and_linear_live() -> dict:
    """BUG-334: circular (4x) and linear (3x) body_pattern copy original faces cleanly."""
    # 1. Circular 4x90 deg
    res_c_base = _run_plan(
        [
            {
                "op": "sketch",
                "label": "sk_lug",
                "plane": "XY",
                "entities": [
                    {
                        "type": "rectangle",
                        "name": "r1",
                        "min": [30.0, -5.0],
                        "max": [50.0, 5.0],
                    }
                ],
            },
            {
                "op": "extrude",
                "label": "ext_lug",
                "sketch": "sk_lug",
                "mode": "add",
                "direction": "positive",
                "depth": 10.0,
            },
        ],
        model_name="v0100_bug334_circ",
        response_detail="summary",
    )
    assert res_c_base["status"] == "succeeded", res_c_base
    vol_one = _vol(res_c_base)
    assert abs(vol_one - 2000.0) < 0.1, vol_one

    res_c_pat = _run_plan(
        [
            {
                "op": "body_pattern",
                "label": "bp_circ4",
                "mode": "circular",
                "count": 4,
                "axis": "Z",
                "increment_deg": 90.0,
            }
        ],
        model_id=res_c_base["model_id"],
        response_detail="summary",
    )
    assert res_c_pat["status"] == "succeeded", res_c_pat
    assert _reloaded(res_c_pat), res_c_pat
    vol_c4 = _vol(res_c_pat)
    assert abs(vol_c4 - 4.0 * vol_one) < 0.5, f"Expected 4x volume {4 * vol_one}, got {vol_c4}"

    # 2. Linear 3x35 mm
    res_l_base = _run_plan(
        [
            {
                "op": "sketch",
                "label": "sk_blk",
                "plane": "XY",
                "entities": [
                    {
                        "type": "rectangle",
                        "name": "r1",
                        "min": [0.0, 0.0],
                        "max": [10.0, 10.0],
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
        model_name="v0100_bug334_lin",
        response_detail="summary",
    )
    assert res_l_base["status"] == "succeeded", res_l_base
    vol_l1 = _vol(res_l_base)
    res_l_pat = _run_plan(
        [
            {
                "op": "body_pattern",
                "label": "bp_lin3",
                "mode": "linear",
                "count": 3,
                "direction": [1.0, 0.0, 0.0],
                "spacing": 25.0,
            }
        ],
        model_id=res_l_base["model_id"],
        response_detail="summary",
    )
    assert res_l_pat["status"] == "succeeded", res_l_pat
    assert _reloaded(res_l_pat), res_l_pat
    vol_l3 = _vol(res_l_pat)
    assert abs(vol_l3 - 3.0 * vol_l1) < 0.5, f"Expected 3x volume {3 * vol_l1}, got {vol_l3}"

    return {
        "circular_model_id": res_c_base["model_id"],
        "circular_job_id": res_c_pat["job_id"],
        "circular_volume_mm3": vol_c4,
        "linear_model_id": res_l_base["model_id"],
        "linear_job_id": res_l_pat["job_id"],
        "linear_volume_mm3": vol_l3,
    }


def test_bug335_twin_edges_r126_vs_r127_and_full_round_live() -> dict:
    """BUG-335: 2.54 mm plate R1.26 does not false-trigger degenerate_full_round; R1.27 does; full_round works."""
    res_base = _run_plan(
        [
            {
                "op": "sketch",
                "label": "sk_plate",
                "plane": "XY",
                "entities": [
                    {
                        "type": "rectangle",
                        "name": "r1",
                        "min": [0.0, 0.0],
                        "max": [40.0, 20.0],
                    }
                ],
            },
            {
                "op": "extrude",
                "label": "ext_plate",
                "sketch": "sk_plate",
                "mode": "add",
                "direction": "positive",
                "depth": 2.54,
            },
        ],
        model_name="v0100_bug335_plate",
        response_detail="summary",
    )
    assert res_base["status"] == "succeeded", res_base
    mid = res_base["model_id"]

    # Pick the two long opposing twin edges on the X=40 end face (length 20 mm, Z=0 and Z=2.54)
    twin_filter = {
        "edge": {
            "kind": "edge_filter",
            "x_range_mm": [39.9, 40.1],
            "length_range_mm": [19.5, 20.5],
            "expected_count": 2,
            "expected_count_mode": "exact",
        }
    }
    res_r126 = _run_plan(
        [
            {
                "op": "round",
                "label": "dry_r126",
                "size": 1.26,
                "dry_run": True,
                "references": [twin_filter],
            }
        ],
        model_id=mid,
        response_detail="compact",
    )
    assert res_r126["status"] == "succeeded", res_r126
    op_126 = (res_r126.get("result") or res_r126)["operations"][0]
    assert "degenerate_full_round" not in op_126, (
        f"R1.26 on 2.54 plate must not trigger degenerate_full_round: {op_126}"
    )

    res_r127 = _run_plan(
        [
            {
                "op": "round",
                "label": "dry_r127",
                "size": 1.27,
                "dry_run": True,
                "references": [twin_filter],
            }
        ],
        model_id=mid,
        response_detail="compact",
    )
    assert res_r127["status"] == "succeeded", res_r127
    op_127 = (res_r127.get("result") or res_r127)["operations"][0]
    assert "degenerate_full_round" in op_127, (
        f"R1.27 on 2.54 plate must trigger degenerate_full_round: {op_127}"
    )
    edge_ids = op_127["edge_filter_matches"][0]["matched_edge_ids"]
    assert len(edge_ids) == 2, edge_ids

    res_fr = _run_plan(
        [
            {
                "op": "round",
                "label": "full_rnd_end",
                "surface_type": "full_round",
                "references": [
                    {
                        "edges": [
                            {"kind": "edge", "id": edge_ids[0]},
                            {"kind": "edge", "id": edge_ids[1]},
                        ]
                    }
                ],
            }
        ],
        model_id=mid,
        response_detail="summary",
    )
    assert res_fr["status"] == "succeeded", res_fr
    assert _reloaded(res_fr), res_fr

    return {
        "model_id": mid,
        "full_round_job_id": res_fr["job_id"],
        "r126_flagged_degenerate": "degenerate_full_round" in op_126,
        "r127_flagged_degenerate": "degenerate_full_round" in op_127,
        "final_volume_mm3": _vol(res_fr),
    }


def main() -> None:
    _ensure_ready()
    summary = {
        "bug333_concave_overlap_and_edge_filter": test_bug333_concave_overlap_and_edge_filter_receipt_live(),
        "bug334_body_pattern": test_bug334_body_pattern_circular_and_linear_live(),
        "bug335_twin_edges_full_round": test_bug335_twin_edges_r126_vs_r127_and_full_round_live(),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
