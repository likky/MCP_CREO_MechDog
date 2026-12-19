"""Live Creo 10 verification for H-845 v0.91.0 feedback fixes (BUG-315, BUG-316, FEAT-189).

Verifies on real Creo 10.0.0.0 using the freshly compiled native worker:

1. BUG-315 concave chamfer dry_run precheck: Ø58 on Ø95 stepped shaft (18.5 mm radial step)
   with chamfer(equal_distance, size=21, dry_run=true) reports positive material delta
   (> 0 mm³) and emits severity='warning', advisory=false for
   kind='concave_chamfer_exceeds_step_width' / 'concave_chamfer_exceeds_adjacent_edge'.
2. FEAT-189 multi-face distance_angle chamfer: hexagonal prism with ONE
   chamfer(chamfer_type='distance_angle', size=2.0, angle_deg=25.0,
   angle_reference='auto_planar_neighbor', reference_mode='sequential') across all 6
   differently-oriented vertical edges succeeds and reloads verified with reduced volume.
3. BUG-315 skip_failed zero-match edge_filter: multi-op plan containing a round with an
   out-of-bounds edge_filter and on_reference_failure='skip_failed' succeeds without rolling
   back the plan and records degradation_reason='edge_filter_matched_zero_edges_skipped'.
4. FEAT-187 + FEAT-189 unified edges summary: creo_inspect_model(detail='full',
   section='edges', fields=['id', 'type_name', 'length_mm', 'midpoint_mm']) returns string
   type_name and 3-float midpoint_mm with only the 4 requested keys.
5. BUG-316 + FEAT-188 Y-up view_matrix export: exports JPEG using the fixed Y-up top-view
   matrix [[1,0,0],[0,0,1],[0,-1,0]], verifies preview_file is surfaced in summary_job,
   and records the output path for visual check.
"""

from __future__ import annotations

import json
import math
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from creo_mechdog import generic_bridge as gb  # noqa: E402
from creo_mechdog.bridge_parts.job_compact import summary_job  # noqa: E402
from creo_mechdog.schemas.export_import import JpegOptions  # noqa: E402
from tools.test_feedback0358_pattern_scope import wait_job  # noqa: E402


def read_manifest(job_id: str) -> dict:
    return json.loads((ROOT / "jobs" / job_id / "job.json").read_text(encoding="utf-8"))


def main() -> int:
    suffix = uuid.uuid4().hex[:6]
    report: dict = {}

    # 1. Stepped shaft (Ø95 base, Ø58 neck, 18.5 mm radial step) + concave chamfer dry_run(21).
    shaft_name = f"v091_shaft_{suffix}"
    shaft_plan = [
        {
            "op": "sketch",
            "label": "sk_flange",
            "plane": "XZ",
            "entities": [{"type": "circle", "name": "c1", "center": [0.0, 0.0], "radius": 47.5}],
        },
        {
            "op": "extrude",
            "label": "flange",
            "sketch": "sk_flange",
            "depth": 15.0,
            "mode": "add",
            "direction": "negative",
        },
        {
            "op": "sketch",
            "label": "sk_neck",
            "plane": {
                "origin": [0.0, 15.0, 0.0],
                "normal": [0.0, 1.0, 0.0],
                "u_axis": [1.0, 0.0, 0.0],
            },
            "entities": [{"type": "circle", "name": "c2", "center": [0.0, 0.0], "radius": 29.0}],
        },
        {
            "op": "extrude",
            "label": "neck",
            "sketch": "sk_neck",
            "depth": 40.0,
            "mode": "add",
            "direction": "positive",
        },
    ]
    j1 = wait_job(
        gb.submit(shaft_plan, model_name=shaft_name, replace_if_exists=True)["job_id"], timeout=300
    )
    assert j1["status"] == "succeeded", j1
    m1_id = j1["model_id"]
    m1_rev = j1["revision"]
    assert j1["result"]["saved_file_reloaded_and_verified"] is True

    dry_op = [
        {
            "op": "chamfer",
            "label": "concave_dry",
            "size": 21.0,
            "chamfer_type": "equal_distance",
            "dry_run": True,
            "references": [
                {
                    "edge": {
                        "kind": "edge_filter",
                        "curve_type": "circle",
                        "radius_mm": 29.0,
                        "y_range_mm": [14.5, 15.5],
                        "merge_same_circle": True,
                        "expected_count": 1,
                    }
                }
            ],
        }
    ]
    j1_dry = wait_job(
        gb.submit(dry_op, model_id=m1_id, expected_revision=m1_rev)["job_id"], timeout=180
    )
    assert j1_dry["status"] == "succeeded", j1_dry
    dry_res = read_manifest(j1_dry["job_id"])["result"]["operations"][0]
    precheck = dry_res.get("precheck") or {}
    warns = dry_res.get("radius_feasibility_warnings") or []
    assert precheck.get("concave_edge_count", 0) >= 1, precheck
    assert precheck.get("estimated_material_delta_mm3", -1.0) > 0, precheck
    concave_warns = [w for w in warns if str(w.get("kind", "")).startswith("concave_chamfer_")]
    assert concave_warns, warns
    assert all(
        w.get("severity") == "warning" and w.get("advisory") is False for w in concave_warns
    ), concave_warns
    report["test1_concave_chamfer_dry_run"] = {
        "job_id": j1_dry["job_id"],
        "model_id": m1_id,
        "estimated_material_delta_mm3": precheck["estimated_material_delta_mm3"],
        "concave_edge_count": precheck["concave_edge_count"],
        "warnings": concave_warns,
    }

    # 2. Hexagonal prism + ONE distance_angle chamfer with auto_planar_neighbor + sequential.
    hex_name = f"v091_hex_{suffix}"
    hex_plan = [
        {
            "op": "sketch",
            "label": "sk_hex",
            "plane": "XZ",
            "entities": [
                {
                    "type": "polygon",
                    "name": "hx",
                    "center": [0.0, 0.0],
                    "radius": 20.0,
                    "sides": 6,
                    "inscribed": True,
                }
            ],
        },
        {
            "op": "extrude",
            "label": "hex_body",
            "sketch": "sk_hex",
            "depth": 30.0,
            "mode": "add",
            "direction": "negative",
        },
        {
            "op": "round",
            "label": "skip_empty",
            "size": 1.0,
            "on_reference_failure": "skip_failed",
            "references": [
                {
                    "edge": {
                        "kind": "edge_filter",
                        "x_range_mm": [500.0, 510.0],
                        "expected_count": 1,
                    }
                }
            ],
        },
    ]
    j2_base = wait_job(
        gb.submit(hex_plan, model_name=hex_name, replace_if_exists=True)["job_id"], timeout=300
    )
    assert j2_base["status"] == "succeeded", j2_base
    assert j2_base["result"]["saved_file_reloaded_and_verified"] is True
    m2_id = j2_base["model_id"]
    m2_rev = j2_base["revision"]
    base_vol = float(j2_base["result"]["inspection_summary"]["volume_mm3"])
    skip_op = read_manifest(j2_base["job_id"])["result"]["operations"][2]
    assert skip_op.get("degraded") is True, skip_op
    assert skip_op.get("degradation_reason") == "edge_filter_matched_zero_edges_skipped", skip_op
    assert skip_op.get("skipped_reference_count") == 1, skip_op
    report["test3_skip_empty_edge_filter"] = {
        "job_id": j2_base["job_id"],
        "model_id": m2_id,
        "degradation_reason": skip_op["degradation_reason"],
        "skipped_reference_count": skip_op["skipped_reference_count"],
    }

    # Apply ONE distance_angle chamfer across all 6 vertical hex edges via auto_planar_neighbor!
    hex_chamf_op = [
        {
            "op": "chamfer",
            "label": "hex_ang_ch",
            "size": 2.0,
            "chamfer_type": "distance_angle",
            "angle_deg": 25.0,
            "angle_reference": "auto_planar_neighbor",
            "reference_mode": "sequential",
            "references": [
                {
                    "edge": {
                        "kind": "edge_filter",
                        "curve_type": "line",
                        "y_range_mm": [-0.5, 30.5],
                        "length_range_mm": [29.5, 30.5],
                        "expected_count": 6,
                    }
                }
            ],
        }
    ]
    j2_ch = wait_job(
        gb.submit(hex_chamf_op, model_id=m2_id, expected_revision=m2_rev)["job_id"], timeout=300
    )
    assert j2_ch["status"] == "succeeded", j2_ch
    assert j2_ch["result"]["saved_file_reloaded_and_verified"] is True
    after_vol = float(j2_ch["result"]["inspection_summary"]["volume_mm3"])
    delta_v = after_vol - base_vol
    assert delta_v < -50.0, (base_vol, after_vol, delta_v)
    report["test2_hex_auto_planar_chamfer"] = {
        "job_id": j2_ch["job_id"],
        "model_id": m2_id,
        "base_volume_mm3": base_vol,
        "after_volume_mm3": after_vol,
        "delta_volume_mm3": delta_v,
        "expected_rough_hex_area_note": (
            f"6*30*0.5*2^2*tan(25deg)={6 * 30 * 0.5 * 4 * math.tan(math.radians(25)):.2f} mm3 (lower bound)"
        ),
    }

    # 4. Inspect unified edges with fields projection.
    edge_page = gb.inspect_model(
        m2_id,
        detail="full",
        section="edges",
        limit=50,
        fields=["id", "type_name", "length_mm", "midpoint_mm"],
    )
    rows = edge_page["data"]["edges"]
    assert rows, edge_page
    for row in rows:
        assert sorted(row.keys()) == ["id", "length_mm", "midpoint_mm", "type_name"], row
        assert isinstance(row["type_name"], str) and row["type_name"] != "other", row
        assert isinstance(row["midpoint_mm"], list) and len(row["midpoint_mm"]) == 3, row
    report["test4_unified_edges_fields"] = {
        "model_id": m2_id,
        "edge_count": len(rows),
        "sample": rows[:3],
    }

    # 5. Export Y-up top view using fixed view_matrix and verify summary_job exposes preview_file.
    export_opts = JpegOptions(
        view_matrix=[[1, 0, 0], [0, 0, 1], [0, -1, 0]],
        width_px=1000,
        height_px=750,
        fit="tight",
    ).model_dump()
    assert "view" not in export_opts, export_opts
    j_exp = wait_job(
        gb.submit(
            [{"op": "export", "format": "jpeg", "jpeg_options": export_opts}],
            model_id="26fc19f4e55a4e50bb0bd649da110890",
            expected_revision=7,
            readonly=True,
        )["job_id"],
        timeout=180,
    )
    assert j_exp["status"] == "succeeded", j_exp
    exp_manifest = read_manifest(j_exp["job_id"])
    exp_summary = summary_job(exp_manifest)
    assert exp_summary["result"].get("preview_status") == "written", exp_summary
    assert exp_summary["result"].get("preview_file"), exp_summary
    prev_json = exp_manifest["result"]["operations"][0]["preview"]
    assert prev_json.get("requested_view") == "custom_matrix", prev_json
    assert prev_json.get("view_matrix_matches") is True, prev_json
    report["test5_yup_top_view_export"] = {
        "job_id": j_exp["job_id"],
        "preview_file": exp_summary["result"]["preview_file"],
        "preview_status": exp_summary["result"]["preview_status"],
        "requested_view": prev_json["requested_view"],
        "view_matrix_matches": prev_json["view_matrix_matches"],
    }

    out_path = ROOT / "build" / "v091_h845_live_report.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
