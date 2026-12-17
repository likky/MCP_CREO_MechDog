"""Live Creo 10 verification for the 2026-12-17 gripper feedback fixes.

Verifies on real Creo 10.0.0.0 (all models created fresh by this script):

1. FEAT-180: ``chamfer(d1_d2)`` with a ``{kind:'plane'}`` reference_surface on a
   face split into two coplanar patches resolves per chamfered edge — one
   ``reference_mode="sequential"`` op builds both chamfers and V/A match the
   legacy two-op build bit-for-bit; ``single_feature`` is probed and its
   support boundary is reported; a plane matching zero adjacent faces is
   refused with the adjacent-face diagnostics.
2. BUG-306 + FEAT-179: a read-only ``check_interference`` between two
   ``creo_inspect_model(component_bounds)`` pages no longer kills the paging
   cursor, and every interference pair carries ``label``/``source_model_id``/
   ``label_state`` next to the native ``component_path``/``model_name``.
3. BUG-307: the default compact result keeps one summary block (no duplicated
   inspection copy), publishes ``center_of_gravity_mm`` beside
   ``center_of_gravity``, and ``surfaces[]`` cylinder records carry ``radius_mm``.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from creo_mechdog import bridge  # noqa: E402
from creo_mechdog import generic_bridge as gb
from tools.test_feedback0358_pattern_scope import wait_job  # noqa: E402

#: The split coplanar front face of the C-slot channel (y = 0 plane).
PLANE_FRONT = {"kind": "plane", "normal": [0.0, -1.0, 0.0], "offset": 0.0}


def read_manifest(job_id: str) -> dict:
    return json.loads((ROOT / "jobs" / job_id / "job.json").read_text(encoding="utf-8"))


def scalars(job: dict) -> tuple[float, float, list[float]]:
    result = job.get("result") or {}
    block = result.get("inspection") or result.get("inspection_summary") or {}
    return (
        float(block["volume_mm3"]),
        float(block["total_surface_area_mm2"]),
        [float(v) for v in block["center_of_gravity"][:3]],
    )


def build_channel(model_name: str) -> dict:
    """40x12x10 block whose y=0 front face is split into two coplanar patches."""
    created = gb.submit(
        [
            {
                "op": "sketch",
                "label": "sk_base",
                "plane": "XY",
                "entities": [
                    {"type": "rectangle", "name": "r", "min": [0.0, 0.0], "max": [40.0, 12.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "base",
                "sketch": "sk_base",
                "depth": 10.0,
                "mode": "add",
                "direction": "positive",
            },
            {
                "op": "sketch",
                "label": "sk_notch",
                "plane": "XY",
                "offset": 0.0,
                "entities": [
                    {"type": "rectangle", "name": "n", "min": [15.0, 0.0], "max": [25.0, 3.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "notch",
                "sketch": "sk_notch",
                "depth": 10.0,
                "mode": "cut",
                "direction": "positive",
            },
        ],
        model_name=model_name,
        model_type="part",
    )
    job = wait_job(created["job_id"])
    assert job["status"] == "succeeded", job
    return created


def chamfer_set(x: float, with_surface: bool) -> dict:
    entry = {
        "edge": {
            "kind": "geometry_selector",
            "target": "edge",
            "point_mm": [x, 0.0, 0.0],
            "tolerance_mm": 0.5,
        }
    }
    if with_surface:
        entry["reference_surface"] = dict(PLANE_FRONT)
    return entry


def case_1_feat180(suffix: str) -> None:
    def chamfer_plan(mode: str, separate_ops: bool, bad: bool = False) -> list[dict]:
        if bad:
            return [
                {
                    "op": "chamfer",
                    "label": "cham_bad",
                    "chamfer_type": "d1_d2",
                    "distance_1": 1.5,
                    "distance_2": 3.0,
                    "references": [
                        {
                            "edge": {
                                "kind": "geometry_selector",
                                "target": "edge",
                                "point_mm": [7.5, 0.0, 0.0],
                                "tolerance_mm": 0.5,
                            }
                        }
                    ],
                    "reference_mode": "single_feature",
                    "reference_surface": {
                        "kind": "plane",
                        "normal": [0.0, -1.0, 0.0],
                        "offset": 50.0,
                    },
                }
            ]
        if separate_ops:
            return [
                {
                    "op": "chamfer",
                    "label": f"cham_{index}",
                    "chamfer_type": "d1_d2",
                    "distance_1": 1.5,
                    "distance_2": 3.0,
                    "references": [chamfer_set(x, False)],
                    "reference_mode": "single_feature",
                    "reference_surface": dict(PLANE_FRONT),
                }
                for index, x in enumerate((7.5, 32.5))
            ]
        return [
            {
                "op": "chamfer",
                "label": "cham",
                "chamfer_type": "d1_d2",
                "distance_1": 1.5,
                "distance_2": 3.0,
                "references": [
                    chamfer_set(7.5, mode == "sequential"),
                    chamfer_set(32.5, mode == "sequential"),
                ],
                "reference_mode": mode,
                # FEAT-177: per-set surfaces are sequential-only; the shared
                # operation-level surface is the single_feature form.
                **({} if mode == "sequential" else {"reference_surface": dict(PLANE_FRONT)}),
            }
        ]

    def chamfer_job(model_name: str, mode: str, separate_ops: bool) -> dict:
        created = build_channel(model_name)
        base = wait_job(created["job_id"])
        submitted = gb.submit(
            chamfer_plan(mode, separate_ops),
            model_id=created["model_id"],
            expected_revision=base["revision"],
        )
        return wait_job(submitted["job_id"])

    # Two independent models A/B: A = one sequential op (per-set plane surface),
    # B = two legacy chamfer ops. Same chamfer geometry must come out.
    one_op = chamfer_job(f"live_f180_one_{suffix}", "sequential", False)
    two_op = chamfer_job(f"live_f180_two_{suffix}", "single_feature", True)
    assert one_op["status"] == "succeeded", one_op
    assert two_op["status"] == "succeeded", two_op
    assert one_op["result"].get("saved_file_reloaded_and_verified") is True, one_op
    assert two_op["result"].get("saved_file_reloaded_and_verified") is True, two_op
    vol_a, area_a, cg_a = scalars(one_op)
    vol_b, area_b, cg_b = scalars(two_op)
    assert vol_a == vol_b, (vol_a, vol_b)
    assert area_a == area_b, (area_a, area_b)
    assert cg_a == cg_b, (cg_a, cg_b)
    # Analytic check: 40x12x10 base minus the 10x3x10 notch (4500) minus two
    # 1.5x3.0 chamfer triangles over 15 mm edges (2 x 33.75).
    assert abs(vol_a - 4432.5) < 0.05, vol_a
    print(
        f"1a. FEAT-180 ONE-OP sequential vs TWO-OP: V={vol_a:.6f} A={area_a:.6f} "
        f"cg={json.dumps(cg_a)} dV=0.0 dA=0.0 reloaded=True "
        f"(jobs {one_op['job_id']} / {two_op['job_id']})",
        flush=True,
    )

    # Probe: single_feature mode with two sets and the operation-level plane
    # surface (support boundary, reported either way).
    probe = chamfer_job(f"live_f180_sf_{suffix}", "single_feature", False)
    if probe["status"] == "succeeded":
        vol_c, area_c, cg_c = scalars(probe)
        assert (vol_c, area_c, cg_c) == (vol_a, area_a, cg_a), (vol_c, area_c, cg_c)
        print(
            f"1b. FEAT-180 single_feature two sets: SUPPORTED, V/A/cg identical "
            f"(job {probe['job_id']})",
            flush=True,
        )
    else:
        print(
            f"1b. FEAT-180 single_feature two sets: NOT SUPPORTED on Creo 10 "
            f"(job {probe['job_id']}): {str(probe.get('message'))[:200]}",
            flush=True,
        )

    # 0-hit negative: a plane matching neither adjacent face must refuse with
    # the adjacent-face diagnostics instead of guessing.
    bad_base = build_channel(f"live_f180_bad_{suffix}")
    bad_base_job = wait_job(bad_base["job_id"])
    bad = gb.submit(
        chamfer_plan("single_feature", False, bad=True),
        model_id=bad_base["model_id"],
        expected_revision=bad_base_job["revision"],
    )
    bad_job = wait_job(bad["job_id"])
    message = str(bad_job.get("message") or "")
    assert bad_job["status"] == "failed", bad_job
    assert "adjacent" in message, message
    assert "0 of 2" in message, message
    print(f"1c. FEAT-180 0-hit refusal: {message[:180]}", flush=True)


def case_2_bug306_feat179(suffix: str) -> None:
    def block(model_name: str) -> dict:
        created = gb.submit(
            [
                {
                    "op": "sketch",
                    "label": "sk_b",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "r",
                            "min": [0.0, 0.0],
                            "max": [20.0, 20.0],
                        }
                    ],
                },
                {
                    "op": "extrude",
                    "label": "body",
                    "sketch": "sk_b",
                    "depth": 10.0,
                    "mode": "add",
                    "direction": "positive",
                },
            ],
            model_name=model_name,
            model_type="part",
        )
        job = wait_job(created["job_id"])
        assert job["status"] == "succeeded", job
        return created

    part_a = block(f"live_b306_a_{suffix}")
    part_b = block(f"live_b306_b_{suffix}")
    asm = gb.submit(
        [
            {
                "op": "assemble_component",
                "label": "i001",
                "source_model_id": part_a["model_id"],
                "translation": [0.0, 0.0, 0.0],
                "placement": "fixed",
            },
            {
                "op": "assemble_component",
                "label": "i002",
                "source_model_id": part_b["model_id"],
                "translation": [15.0, 0.0, 0.0],
                "placement": "fixed",
            },
            {
                "op": "assemble_component",
                "label": "i003",
                "source_model_id": part_b["model_id"],
                "translation": [50.0, 0.0, 0.0],
                "placement": "fixed",
            },
        ],
        model_name=f"live_b306_asm_{suffix}",
        model_type="assembly",
    )
    asm_job = wait_job(asm["job_id"])
    assert asm_job["status"] == "succeeded", asm_job
    asm_id = asm["model_id"]
    revision = asm_job["revision"]

    # Page 1 of component_bounds, then a read-only interference check, then
    # page 2 with the same cursor: BUG-306 must keep the cursor valid.
    page1 = gb.inspect_model(asm_id, detail="full", section="component_bounds", limit=1)
    assert page1["next_cursor"], page1
    interference = gb.check_interference(asm_id)
    assert interference["has_interference"] is True, interference
    assert interference["interference_count"] == 1, interference
    pair = interference["interferences"][0]
    labels = {pair["part_1"].get("label"), pair["part_2"].get("label")}
    assert labels == {"i001", "i002"}, pair
    for side_name in ("part_1", "part_2"):
        side = pair[side_name]
        assert side["label_state"] == "single", side
        assert side["source_model_id"] in {part_a["model_id"], part_b["model_id"]}, side
        assert side.get("source_revision") in (1, 2), side
        assert isinstance(side.get("component_path"), list) and side["component_path"], side
        assert side.get("model_name"), side
    assert interference["total_interference_volume_mm3"] > 500.0, interference
    page2 = gb.inspect_model(
        asm_id, detail="full", section="component_bounds", limit=1, cursor=page1["next_cursor"]
    )
    seen = [item["feature_id"] for item in page1["data"]["component_bounds"]]
    seen += [item["feature_id"] for item in page2["data"]["component_bounds"]]
    cursor = page2.get("next_cursor")
    while cursor:
        page = gb.inspect_model(
            asm_id, detail="full", section="component_bounds", limit=1, cursor=cursor
        )
        seen += [item["feature_id"] for item in page["data"]["component_bounds"]]
        cursor = page.get("next_cursor")
    assert len(seen) == 3 and len(set(seen)) == 3, seen
    print(
        f"2. BUG-306+FEAT-179: cursor survived read-only check_interference, "
        f"components paged {seen}, pair {sorted(labels)} vol="
        f"{interference['total_interference_volume_mm3']:.3f} mm3 "
        f"(snapshot {str(page1.get('snapshot_hash') or '')[:8]} / {interference['job_id']})",
        flush=True,
    )
    del revision


def case_3_bug307(suffix: str) -> None:
    created = gb.submit(
        [
            {
                "op": "sketch",
                "label": "sk_p",
                "plane": "XY",
                "entities": [
                    {"type": "rectangle", "name": "r", "min": [0.0, 0.0], "max": [30.0, 30.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "plate",
                "sketch": "sk_p",
                "depth": 8.0,
                "mode": "add",
                "direction": "positive",
            },
            {
                "op": "sketch",
                "label": "sk_h",
                "plane": "XY",
                "offset": 8.0,
                "entities": [
                    {"type": "circle", "name": "c", "center": [15.0, 15.0], "radius": 5.0}
                ],
            },
            {
                "op": "extrude",
                "label": "hole",
                "sketch": "sk_h",
                "depth": 8.0,
                "mode": "cut",
                "direction": "negative",
            },
        ],
        model_name=f"live_b307_{suffix}",
        model_type="part",
    )
    job = wait_job(created["job_id"])
    assert job["status"] == "succeeded", job
    manifest = read_manifest(created["job_id"])
    compact = bridge.compact_job(manifest)
    result = compact["result"]
    assert "inspection_summary" in result, sorted(result)
    assert "inspection" not in result, sorted(result)
    summary = result["inspection_summary"]
    assert "center_of_gravity_mm" in summary, sorted(summary)
    assert summary["center_of_gravity_mm"] == summary["center_of_gravity"], summary
    compact_bytes = len(json.dumps(compact, ensure_ascii=False).encode("utf-8"))

    surfaces = gb.inspect_model(created["model_id"], detail="full", section="surfaces")
    cylinders = [
        item for item in surfaces["data"]["surfaces"] if isinstance(item, dict) and "radius" in item
    ]
    assert cylinders, surfaces["data"]["surfaces"]
    for item in cylinders:
        assert item["radius_mm"] == item["radius"], item
    radii = sorted({float(item["radius_mm"]) for item in cylinders})
    assert 5.0 in radii, radii
    print(
        f"3. BUG-307: compact single summary block {compact_bytes} bytes, "
        f"center_of_gravity_mm={json.dumps(summary['center_of_gravity_mm'][:3])}, "
        f"surfaces radius_mm={json.dumps(radii)} (job {created['job_id']})",
        flush=True,
    )


def main() -> int:
    session = bridge.session_status(connect_timeout_seconds=15)
    assert session.get("connected"), session
    suffix = uuid.uuid4().hex[:6]
    case_1_feat180(suffix)
    case_2_bug306_feat179(suffix)
    case_3_bug307(suffix)
    print("CASE_PASS 3/3", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
