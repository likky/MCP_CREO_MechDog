"""Live Creo 10 verification for the 2026-12-16 feedback fixes.

Verifies on real Creo 10.0.0.0 (all models created fresh by this script):
1. BUG-303: a 3-decimal TXT-style arc seam (0.000234894 mm) builds by default —
   both endpoint-form and angle-form arcs — via the report-mode auto-weld, with
   the weld receipt reported and `saved_file_reloaded_and_verified=True`.
2. FEAT-177: one chamfer op with `reference_mode="sequential"` and per-set
   `reference_surface` chamfers both ends of a through hole (two features), and
   V/A match the legacy two-op build.
3. FEAT-178: `near_point_mm` without `expected_count_mode` resolves to
   'closest' (derived) and a real round feature is created and verified.
4. BUG-304: `creo_inspect_model` on a cylinder publishes `recommended_envelope_key`
   when `native_outline_mm` under-reports the envelope.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from creo_mechdog import generic_bridge as gb  # noqa: E402
from tools.test_feedback0358_pattern_scope import wait_job  # noqa: E402


def metric(job, *keys):
    """Find a numeric metric anywhere in a job result (shape-tolerant)."""

    def find(obj):
        if isinstance(obj, dict):
            for key in keys:
                if key in obj and isinstance(obj[key], (int, float)):
                    return obj[key]
            for value in obj.values():
                found = find(value)
                if found is not None:
                    return found
        elif isinstance(obj, list):
            for value in obj:
                found = find(value)
                if found is not None:
                    return found
        return None

    result = job.get("result") or {}
    found = None
    for preferred in ("inspection", "inspection_summary"):
        block = result.get(preferred)
        if isinstance(block, dict):
            for key in keys:
                if key in block and isinstance(block[key], (int, float)):
                    found = block[key]
                    break
        if found is not None:
            break
    if found is None:
        found = find(result)
    assert found is not None, (keys, job)
    return found


def seam_entities(arc_name="a4", arc_form="endpoint"):
    """A large closed profile whose only defect is the P07 seam.

    The seam is the join between ``l3``'s end (5.050, 10) and arc ``a4``, whose
    declared circle (c=(10, 9.293) R5) misses that point by 0.000234894 mm —
    exactly the 2026-12-16 feedback case. The surrounding profile is large so
    the extrude is a robust geometry assertion; a sliver-only contour is a
    different (unrelated) extrude rejection on Creo 10.
    """
    import math

    center = [10.0, 9.293]
    p_start = [5.05, 10.0]
    p_end = [5.0, 9.293]
    if arc_form == "endpoint":
        arc = {
            "type": "arc",
            "name": arc_name,
            "center": center,
            "radius": 5.0,
            "start": p_start,
            "end": p_end,
            "dir": 1,
        }
    else:
        arc = {
            "type": "arc",
            "name": arc_name,
            "center": center,
            "radius": 5.0,
            "start_angle": math.degrees(math.atan2(p_start[1] - center[1], p_start[0] - center[0])),
            "end_angle": math.degrees(math.atan2(p_end[1] - center[1], p_end[0] - center[0])),
            "dir": 1,
        }
    return [
        {"type": "line", "name": "l3", "start": [5.05, 50.0], "end": p_start},
        arc,
        {"type": "line", "name": "l5", "start": p_end, "end": [5.0, 0.0]},
        {"type": "line", "name": "l6", "start": [5.0, 0.0], "end": [60.0, 0.0]},
        {"type": "line", "name": "l7", "start": [60.0, 0.0], "end": [60.0, 50.0]},
        {"type": "line", "name": "l8", "start": [60.0, 50.0], "end": [5.05, 50.0]},
    ]


def case_1_bug303(suffix: str) -> None:
    plan = []
    for index, arc_form in enumerate(("endpoint", "angle")):
        plan.append(
            {
                "op": "sketch",
                "label": f"sk_seam_{index}",
                "plane": "XY",
                "offset": float(index * 6),
                "entities": seam_entities(f"a4_{index}", arc_form),
            }
        )
        plan.append(
            {
                "op": "extrude",
                "label": f"seam_ext_{index}",
                "sketch": f"sk_seam_{index}",
                "depth": 5.0,
                "mode": "add",
                "direction": "positive",
            }
        )
    submitted = gb.submit(plan, model_name=f"live_b303_{suffix}", model_type="part")
    job = wait_job(submitted["job_id"])
    assert job["status"] == "succeeded", job
    assert job["result"].get("saved_file_reloaded_and_verified") is True, job
    inspection = job["result"].get("inspection") or job["result"].get("inspection_summary") or {}
    volume = inspection["volume_mm3"]
    outline = inspection.get("native_outline_mm") or {}
    bbox = inspection.get("bounding_box_mm") or {}
    # The profile spans x in [5, 60], y in [0, 50]; both extrusions (5 mm each,
    # 6 mm apart) must be built and the seam welded closed by the default path.
    assert volume > 25_000.0, volume
    size = bbox.get("size") or outline.get("size") or [None, None, None]
    assert size[0] is not None and 54.0 < size[0] < 55.5, size
    assert 49.0 < size[1] < 50.5, size
    print(
        f"1. BUG-303 DEFAULT SEAM: job_id={submitted['job_id']} vol={volume:.6f} "
        f"bbox_size={json.dumps(size, ensure_ascii=False)} "
        f"outline={json.dumps(outline.get('size') or outline, ensure_ascii=False)} "
        f"reloaded=True",
        flush=True,
    )


def case_2_feat177(suffix: str) -> None:
    # Base: 40x40x10 plate with a Ø8 through hole at (20, 20).
    base = gb.submit(
        [
            {
                "op": "sketch",
                "label": "sk_plate",
                "plane": "XY",
                "entities": [{"type": "rectangle", "name": "r", "min": [0, 0], "max": [40, 40]}],
            },
            {
                "op": "extrude",
                "label": "plate",
                "sketch": "sk_plate",
                "depth": 10.0,
                "mode": "add",
                "direction": "positive",
            },
            {
                "op": "sketch",
                "label": "sk_hole",
                "plane": "XY",
                "offset": 10.0,
                "entities": [{"type": "circle", "name": "hc", "center": [20, 20], "radius": 4.0}],
            },
            {
                "op": "extrude",
                "label": "hole",
                "sketch": "sk_hole",
                "depth": 10.0,
                "mode": "cut",
                "direction": "negative",
            },
        ],
        model_name=f"live_f177_one_{suffix}",
        model_type="part",
    )
    job = wait_job(base["job_id"])
    assert job["status"] == "succeeded", job
    revision = job["revision"]

    def end_set(z: float, offset: float, per_set_surface: bool = True):
        entry = {
            "edge": {
                "kind": "edge_filter",
                "near_point_mm": [24.0, 20.0, z],
                "curve_type": "arc",
                "merge_same_circle": True,
                "expected_count": 1,
                "expected_count_mode": "closest",
            },
        }
        if per_set_surface:
            entry["reference_surface"] = {"kind": "plane", "normal": [0, 0, 1], "offset": offset}
        return entry

    one_op = gb.submit(
        [
            {
                "op": "chamfer",
                "label": "hole_break",
                "references": [end_set(10.0, 10.0), end_set(0.0, 0.0)],
                "chamfer_type": "d1_d2",
                "distance_1": 1.0,
                "distance_2": 1.0,
                "reference_mode": "sequential",
            }
        ],
        model_id=base["model_id"],
        expected_revision=revision,
    )
    job_one = wait_job(one_op["job_id"])
    assert job_one["status"] == "succeeded", job_one
    assert job_one["result"].get("saved_file_reloaded_and_verified") is True, job_one
    v_one = metric(job_one, "volume_mm3")
    a_one = metric(job_one, "total_surface_area_mm2", "surface_area_mm2")

    # Legacy shape: the same two chamfers as two ops with operation-level surfaces.
    legacy = gb.submit(
        [
            {
                "op": "sketch",
                "label": "sk_plate",
                "plane": "XY",
                "entities": [{"type": "rectangle", "name": "r", "min": [0, 0], "max": [40, 40]}],
            },
            {
                "op": "extrude",
                "label": "plate",
                "sketch": "sk_plate",
                "depth": 10.0,
                "mode": "add",
                "direction": "positive",
            },
            {
                "op": "sketch",
                "label": "sk_hole",
                "plane": "XY",
                "offset": 10.0,
                "entities": [{"type": "circle", "name": "hc", "center": [20, 20], "radius": 4.0}],
            },
            {
                "op": "extrude",
                "label": "hole",
                "sketch": "sk_hole",
                "depth": 10.0,
                "mode": "cut",
                "direction": "negative",
            },
            {
                "op": "chamfer",
                "label": "break_top",
                "references": [end_set(10.0, 10.0, per_set_surface=False)],
                "chamfer_type": "d1_d2",
                "distance_1": 1.0,
                "distance_2": 1.0,
                "reference_surface": {"kind": "plane", "normal": [0, 0, 1], "offset": 10.0},
            },
            {
                "op": "chamfer",
                "label": "break_bottom",
                "references": [end_set(0.0, 0.0, per_set_surface=False)],
                "chamfer_type": "d1_d2",
                "distance_1": 1.0,
                "distance_2": 1.0,
                "reference_surface": {"kind": "plane", "normal": [0, 0, 1], "offset": 0.0},
            },
        ],
        model_name=f"live_f177_legacy_{suffix}",
        model_type="part",
    )
    job_legacy = wait_job(legacy["job_id"])
    assert job_legacy["status"] == "succeeded", job_legacy
    assert job_legacy["result"].get("saved_file_reloaded_and_verified") is True, job_legacy
    v_legacy = metric(job_legacy, "volume_mm3")
    a_legacy = metric(job_legacy, "total_surface_area_mm2", "surface_area_mm2")
    assert abs(v_one - v_legacy) < 1e-3, (v_one, v_legacy)
    assert abs(a_one - a_legacy) < 1e-3, (a_one, a_legacy)
    # 40x40x10 plate minus the Ø8 hole (~15497 mm3) minus two 1x45 chamfers.
    assert 15_400.0 < v_one < 15_495.0, v_one
    print(
        f"2. FEAT-177 PER-SET CHAMFER: one-op V={v_one:.6f} A={a_one:.6f} vs legacy "
        f"V={v_legacy:.6f} A={a_legacy:.6f} (dV={v_one - v_legacy:.2e} dA={a_one - a_legacy:.2e}) "
        f"reloaded=True",
        flush=True,
    )


def case_3_feat178(suffix: str) -> None:
    tube = gb.submit(
        [
            {
                "op": "sketch",
                "label": "sk_tube",
                "plane": "XY",
                "entities": [{"type": "circle", "name": "tc", "center": [0, 0], "radius": 3.5}],
            },
            {
                "op": "extrude",
                "label": "tube",
                "sketch": "sk_tube",
                "depth": 20.0,
                "mode": "add",
                "direction": "positive",
            },
        ],
        model_name=f"live_f178_{suffix}",
        model_type="part",
    )
    job = wait_job(tube["job_id"])
    assert job["status"] == "succeeded", job
    revision = job["revision"]
    # BUG-304: cylinder envelope check on this model (P13-like Ø7 tube).
    inspected = gb.inspect_model(tube["model_id"])
    summary = inspected.get("summary") or inspected.get("inspection") or inspected
    envelope = summary.get("envelope") or summary
    outline = envelope.get("native_outline_mm") or {}
    recomputed = envelope.get("recommended_envelope_key")
    note = json.dumps(envelope.get("envelope_basis_note") or envelope, ensure_ascii=False)
    x_size = (outline.get("size") or [None, None, None])[0]
    state = (envelope.get("outline_vs_tessellation") or {}).get("state")
    print(
        f"4. BUG-304 ENVELOPE: native_outline X={x_size} state={state} "
        f"recommended={recomputed} note={note[:160]}",
        flush=True,
    )
    if state == "mismatch":
        # Documented cylinder under-report (P13/P15): the mismatch branch must
        # publish the downgrade guidance and a usable recommended key.
        assert x_size is not None and x_size < 7.0, x_size
        assert recomputed in {"bounding_box_extremes", "bounding_box_mm"}, recomputed
    else:
        assert not recomputed, recomputed

    # FEAT-178: near_point_mm without expected_count_mode must derive 'closest'.
    rounded = gb.submit(
        [
            {
                "op": "round",
                "label": "rim_round",
                "references": [
                    {
                        "edge": {
                            "kind": "edge_filter",
                            "near_point_mm": [3.5, 0.0, 20.0],
                            "curve_type": "arc",
                            "merge_same_circle": True,
                            "expected_count": 1,
                        }
                    }
                ],
                "radius": 0.5,
            }
        ],
        model_id=tube["model_id"],
        expected_revision=revision,
    )
    job_round = wait_job(rounded["job_id"])
    assert job_round["status"] == "succeeded", job_round
    assert job_round["result"].get("saved_file_reloaded_and_verified") is True, job_round
    op_result = json.dumps(job_round["result"], ensure_ascii=False)
    assert "closest" in op_result, op_result
    print(
        f"3. FEAT-178 DERIVED closest: job_id={rounded['job_id']} "
        f"vol={metric(job_round, 'volume_mm3')} reloaded=True",
        flush=True,
    )


def main() -> int:
    suffix = uuid.uuid4().hex[:6]
    case_1_bug303(suffix)
    case_2_feat177(suffix)
    case_3_feat178(suffix)
    print("CASE_PASS 4/4", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
