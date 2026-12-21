"""Live Creo 10 regression for v0.98.0 gear-pump feedback fixes (BUG-331 & FEAT-210)."""

from __future__ import annotations

import asyncio
import json

from creo_mechdog import schema
from creo_mechdog import server as mcp_server


def _wait_terminal(res: dict) -> dict:
    if res.get("status") in ("succeeded", "failed"):
        return res
    return asyncio.run(
        mcp_server.creo_get_job(job_id=res["job_id"], detail="compact", wait_seconds=60)
    )


def test_bug331_live() -> dict:
    raw_ops = [
        {
            "op": "sketch",
            "label": "sk_head",
            "plane": "YZ",
            "entities": [
                {
                    "type": "polygon",
                    "name": "hex",
                    "center": [0, 0],
                    "radius": 5.6465,
                    "sides": 6,
                    "inscribed": True,
                    "rotation_deg": 30,
                }
            ],
        },
        {
            "op": "extrude",
            "label": "ext_head",
            "sketch": "sk_head",
            "mode": "add",
            "direction": "positive",
            "depth": 4.15,
        },
        {
            "op": "sketch",
            "label": "sk_shank",
            "plane": "YZ",
            "entities": [{"type": "circle", "name": "c_shank", "center": [0, 0], "diameter": 6.0}],
        },
        {
            "op": "extrude",
            "label": "ext_shank",
            "sketch": "sk_shank",
            "mode": "add",
            "direction": "positive",
            "start_offset": 4.15,
            "depth": 20.0,
        },
        {
            "op": "chamfer",
            "label": "chm_tip",
            "size": 0.3,
            "references": [
                {
                    "edge": {
                        "kind": "geometry_selector",
                        "target": "edge",
                        "center_mm": [24.15, 0, 0],
                        "radius_mm": 3.0,
                        "tolerance_mm": 0.05,
                        "full_circle": True,
                    }
                }
            ],
        },
    ]
    ops = schema.OPERATIONS.validate_python(raw_ops)
    res = _wait_terminal(
        asyncio.run(
            mcp_server.creo_execute_plan(
                operations=ops,
                model_name="v098_bug331_live",
                replace_if_exists=True,
                response_detail="summary",
                wait_seconds=25,
            )
        )
    )
    assert res["status"] == "succeeded", res
    result = res["result"]
    assert result["saved_file_reloaded_and_verified"] is True
    bbox = result["bounding_box_mm"]
    assert abs(bbox["min"][0] - 0.0) < 1e-4, bbox
    assert abs(bbox["max"][0] - 24.15) < 1e-4, bbox
    return {
        "job_id": res["job_id"],
        "model_id": res["model_id"],
        "bbox_x_mm": [bbox["min"][0], bbox["max"][0]],
        "volume_mm3": result["volume_mm3"],
    }


def test_feat210_live() -> dict:
    s2 = 3.0 * (2.0**-0.5)
    base_ops = schema.OPERATIONS.validate_python(
        [
            {
                "op": "sketch",
                "label": "sk_pad",
                "plane": "XY",
                "entities": [
                    {
                        "type": "arc",
                        "name": "a_l",
                        "three_points": [
                            [-48.0, -35.5],
                            [-48.0 - s2, -38.5 + s2],
                            [-51.0, -38.5],
                        ],
                    },
                    {"type": "line", "name": "l_l", "start": [-51.0, -38.5], "end": [-51.0, -43.5]},
                    {"type": "line", "name": "l_b", "start": [-51.0, -43.5], "end": [51.0, -43.5]},
                    {"type": "line", "name": "l_r", "start": [51.0, -43.5], "end": [51.0, -38.5]},
                    {
                        "type": "arc",
                        "name": "a_r",
                        "three_points": [
                            [51.0, -38.5],
                            [48.0 + s2, -38.5 + s2],
                            [48.0, -35.5],
                        ],
                    },
                    {"type": "line", "name": "l_t", "start": [48.0, -35.5], "end": [-48.0, -35.5]},
                ],
            },
            {
                "op": "extrude",
                "label": "ext_pad",
                "sketch": "sk_pad",
                "mode": "add",
                "direction": "positive",
                "depth": 5.0,
            },
        ]
    )
    base_res = _wait_terminal(
        asyncio.run(
            mcp_server.creo_execute_plan(
                operations=base_ops,
                model_name="v098_feat210_live",
                replace_if_exists=True,
                response_detail="summary",
                wait_seconds=25,
            )
        )
    )
    assert base_res["status"] == "succeeded", base_res
    mid = base_res["model_id"]
    rev = base_res["revision"]

    dry_ops = schema.OPERATIONS.validate_python(
        [
            {
                "op": "round",
                "label": "rnd_dry",
                "size": 2.84,
                "dry_run": True,
                "reference_mode": "single_feature",
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [0, 0, 1], "offset": 5.0},
                            "convexity": "convex",
                            "exclude_tangent_edges": True,
                            "y_range_mm": [-39.0, -35.0],
                        }
                    }
                ],
            }
        ]
    )
    dry_res = _wait_terminal(
        asyncio.run(
            mcp_server.creo_execute_plan(
                operations=dry_ops,
                model_id=mid,
                expected_revision=rev,
                response_detail="compact",
                wait_seconds=25,
            )
        )
    )
    assert dry_res["status"] == "succeeded", dry_res
    warns = dry_res["result"]["operations"][0].get("radius_feasibility_warnings", [])
    open_warns = [w for w in warns if w.get("kind") == "open_tangent_chain"]
    assert len(open_warns) == 2, warns

    apply_ops = schema.OPERATIONS.validate_python(
        [
            {
                "op": "round",
                "label": "rnd_prop",
                "size": 2.84,
                "reference_mode": "single_feature",
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "on_face": {"kind": "plane", "normal": [0, 0, 1], "offset": 5.0},
                            "convexity": "convex",
                            "exclude_tangent_edges": True,
                            "y_range_mm": [-39.0, -35.0],
                            "propagate_tangent_chain": True,
                            "expected_count": 5,
                            "expected_count_mode": "exact",
                        }
                    }
                ],
            }
        ]
    )
    apply_res = _wait_terminal(
        asyncio.run(
            mcp_server.creo_execute_plan(
                operations=apply_ops,
                model_id=mid,
                expected_revision=rev,
                response_detail="compact",
                wait_seconds=25,
            )
        )
    )
    assert apply_res["status"] == "succeeded", apply_res
    result = apply_res["result"]
    assert result["saved_file_reloaded_and_verified"] is True
    efm = result["operations"][0]["edge_filter_matches"][0]
    assert efm["seed_matched_count"] == 3, efm
    assert efm["propagated_edge_count"] == 2, efm
    assert efm["matched_count"] == 5, efm
    vol = result.get("volume_mm3") or result.get("inspection_summary", {}).get("volume_mm3")
    return {
        "dry_job_id": dry_res["job_id"],
        "apply_job_id": apply_res["job_id"],
        "model_id": mid,
        "seed_matched_count": efm["seed_matched_count"],
        "propagated_edge_count": efm["propagated_edge_count"],
        "matched_count": efm["matched_count"],
        "volume_mm3": vol,
    }


def main() -> None:
    st = asyncio.run(mcp_server.creo_session_status())
    assert st.get("connected"), st
    summary = {"bug331": test_bug331_live(), "feat210": test_feat210_live()}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
