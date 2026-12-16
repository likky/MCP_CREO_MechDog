"""Unit tests for declarative field-tier budget trimming (DEV-127)."""

from __future__ import annotations

import copy
import json
import unittest

from creo_mechdog.model_queries import (
    RESPONSE_BUDGET,
    enforce_model_summary_budget,
    serialized_size,
)
from creo_mechdog.results.field_tiers import (
    FIELD_RULES,
    find_unregistered_fields,
    source_refs_by_key,
)
from creo_mechdog.results.status import enforce_compact_budget
from tests.unit.golden_support import REPO_ROOT, assert_golden


def _op_record(index: int = 0, *, op: str = "extrude", failed: bool = False) -> dict:
    return {
        "op": op,
        "index": index,
        "label": f"op_{index:03d}",
        "succeeded": not failed,
        "execution_status": "failed" if failed else "succeeded",
        "effect_status": "rolled_back" if failed else "committed",
        "unchanged": False,
        "message": "failed" if failed else "ok",
    }


def _sample_value(key: str):
    if key == "precheck":
        return {
            "non_tangent_edge_count": 3,
            "estimated_material_delta_mm3": -1.5,
            "half_thickness_warning": False,
        }
    if key == "edge_filter_matches":
        return [{"kind": "edge_filter", "scanned_edges": 4, "matched_count": 2}]
    if key == "endpoint_weld":
        return {"policy": "weld", "applied": True}
    if key == "arc_endpoint_normalization":
        return {"max_move_mm": 0.0001, "endpoint_count": 2}
    if key == "arc_cocircular":
        return {"bound_mm": 0.001, "applied": True}
    if key == "constraint_placement":
        return {"placement_matches_constraints": True}
    if key == "group":
        return {
            "quilt_ids": [1],
            "quilt_count": 1,
            "face_count": 6,
            "boundary_edges": 12,
            "joined_edges": 12,
            "open_edges": 0,
            "gap_max_mm": 0.0,
            "overlap_area_mm2": 0.0,
            "state": "closed",
            "state_reason": "closed_quilt",
            "boundary_closed": True,
            "open_edge_records_total": 0,
            "open_edge_records_truncated": False,
        }
    return f"sentinel_{key}"


class FieldTierRegistryTests(unittest.TestCase):
    def test_top_level_rules_have_unique_paths_and_source_refs(self) -> None:
        top_paths = [rule.path for rule in FIELD_RULES if "." not in rule.path]
        self.assertEqual(len(top_paths), len(set(top_paths)))
        refs = source_refs_by_key(tier="essential")
        self.assertTrue(all(bool(ref) for ref in refs.values()))
        joined_refs = " ".join(refs.values())
        for expected_ref in (
            "BUG-118",
            "BUG-119",
            "BUG-169",
            "BUG-241",
            "BUG-242/#4",
            "BUG-272",
            "BUG-276",
            "BUG-278",
            "BUG-293",
            "FEAT-065",
            "FEAT-101",
            "FEAT-142",
            "FEAT-155",
            "FEAT-156",
            "FEAT-162",
            "FEAT-163",
            "FEAT-164",
        ):
            self.assertIn(expected_ref, joined_refs)

    def test_every_essential_top_level_field_survives_stage2a_and_stage2b(self) -> None:
        for rule in FIELD_RULES:
            if "." in rule.path or rule.tier != "essential":
                continue
            with self.subTest(path=rule.path, source_ref=rule.source_ref):
                op_name = rule.op_tiers[0][0] if rule.op_tiers else "extrude"
                rec = _op_record(op=op_name)
                val = _sample_value(rule.path)
                rec[rule.path] = val
                rec["extrude_depth"] = {"depth_mm": 10.0, "diag_blob": "d" * 40_000}
                rec["metadata"] = {"trace": "v" * 20_000}
                summary = {"result": {"success": True, "operations": [rec]}}
                trimmed = enforce_compact_budget(summary)
                self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
                kept = trimmed["result"]["operations"][0]
                self.assertEqual(kept[rule.path], val)
                self.assertNotIn("metadata", kept)
                self.assertNotIn("extrude_depth", kept)
                self.assertEqual(kept["truncated_tiers"], ["verbose", "diagnostic"])

    def test_tiered_degradation_ladder_drops_verbose_before_diagnostic(self) -> None:
        # Fixture 1: verbose-only overflow preserves diagnostic fields.
        rec1 = _op_record()
        rec1["material_delta_mm3"] = 4800.0
        rec1["extrude_depth"] = {"depth_mm": 20.0, "scheme": "blind"}
        rec1["cut_direction"] = {"vector": [0, 0, -1]}
        rec1["metadata"] = {"huge_mesh": "m" * 35_000}
        out1 = enforce_compact_budget({"result": {"success": True, "operations": [rec1]}})
        self.assertLessEqual(serialized_size(out1), RESPONSE_BUDGET)
        kept1 = out1["result"]["operations"][0]
        self.assertEqual(kept1["truncated_tiers"], ["verbose"])
        self.assertNotIn("metadata", kept1)
        self.assertEqual(kept1["extrude_depth"], {"depth_mm": 20.0, "scheme": "blind"})
        self.assertEqual(kept1["cut_direction"], {"vector": [0, 0, -1]})
        self.assertEqual(kept1["material_delta_mm3"], 4800.0)

        # Fixture 2: verbose + diagnostic overflow drops both, preserves essential.
        rec2 = _op_record()
        rec2["feature_id"] = 77
        rec2["material_delta_mm3"] = 4800.0
        rec2["solver"] = {"trace": "s" * 35_000}
        rec2["extrude_depth"] = {"depth_mm": 20.0}
        rec2["metadata"] = {"huge_mesh": "m" * 35_000}
        out2 = enforce_compact_budget({"result": {"success": True, "operations": [rec2]}})
        self.assertLessEqual(serialized_size(out2), RESPONSE_BUDGET)
        kept2 = out2["result"]["operations"][0]
        self.assertEqual(kept2["truncated_tiers"], ["verbose", "diagnostic"])
        self.assertNotIn("metadata", kept2)
        self.assertNotIn("solver", kept2)
        self.assertNotIn("extrude_depth", kept2)
        self.assertEqual(kept2["feature_id"], 77)
        self.assertEqual(kept2["material_delta_mm3"], 4800.0)

    def test_failed_record_trimmed_last_and_keeps_promoted_failure_evidence(self) -> None:
        ok_rec = _op_record(index=0, failed=False)
        ok_rec["metadata"] = {"blob": "x" * 22_000}
        fail_rec = _op_record(index=1, failed=True)
        fail_rec["failed_stage"] = "regeneration"
        fail_rec["feature_errors"] = {"total": 1, "truncated": False, "sample": [{"code": -4}]}
        fail_rec["cut_geometry_context"] = {"overlap_mm": 0.0}
        fail_rec["solver"] = {"notes": "s" * 40_000}
        fail_rec["metadata"] = {"blob": "y" * 20_000}

        summary = {
            "result": {
                "success": False,
                "failed_operation_index": 1,
                "operations": [ok_rec, fail_rec],
            }
        }
        out = enforce_compact_budget(summary)
        self.assertLessEqual(serialized_size(out), RESPONSE_BUDGET)
        kept_fail = out["result"]["operations"][1]
        self.assertEqual(kept_fail["failed_stage"], "regeneration")
        self.assertEqual(kept_fail["feature_errors"]["sample"][0]["code"], -4)
        self.assertEqual(kept_fail["cut_geometry_context"], {"overlap_mm": 0.0})
        self.assertNotIn("metadata", kept_fail)
        self.assertNotIn("solver", kept_fail)

    def test_essential_only_overflow_reports_result_budget_honestly(self) -> None:
        rec = _op_record(failed=True)
        rec["material_removed_mm3"] = 512.0
        rec["failed_stage"] = "regeneration"
        summary = {
            "result": {
                "success": False,
                "failed_operation_index": 0,
                "message": "Protected failure",
                "operations": [rec],
            }
        }
        out = enforce_compact_budget(summary, budget=128)
        self.assertTrue(out["result"]["result_budget"]["exceeded"])
        self.assertEqual(out["result"]["operations"][0]["material_removed_mm3"], 512.0)

    def test_model_summary_budget_tier_degradation_and_overflow(self) -> None:
        base = {
            "model_id": "m" * 32,
            "model_name": "bracket",
            "model_type": "part",
            "status": "ready",
            "revision": 3,
            "part_file": "bracket.prt",
            "part_sha256": "a" * 64,
            "detail": "compact",
            "complete": True,
            "sections_available": ["features", "surfaces"],
            "snapshot": {"source": "saved_verified", "revision": 3},
            "feature_state": {
                "tombstone_count": 2,
                "suppressed_count": 0,
                "tombstones": {"t1": 1, "t2": 2},
                "suppressed": {},
                "entries_truncated": False,
            },
            "inspection": {
                "model_type": "part",
                "inspection_available": True,
                "has_solid": True,
                "healthy": True,
                "volume_mm3": 12000.0,
                "total_surface_area_mm2": 3400.0,
                "bounding_box_mm": {"min": [0, 0, 0], "max": [10, 20, 30]},
                "counts": {"features": 5, "surfaces": 6},
                "bounding_box_extremes": {"x": {"min": {"value_mm": 0.0}, "note": "e" * 1200}},
                "round_chamfer_inventory": {
                    "feature_count": 50,
                    "returned_count": 50,
                    "truncated": False,
                    "items": [{"feature_id": i, "size_mm": 2.0} for i in range(50)],
                },
                "topology_normalization": {"rules": ["rule1", "rule2"]},
                "counts_convention": "Creo splits cylinders",
                "envelope_basis_note": "tessellated vs native",
            },
        }
        # Normal: within 32 KiB -> returned untouched (same object)
        untouched = enforce_model_summary_budget(base, budget=RESPONSE_BUDGET)
        self.assertIs(untouched, base)

        # Verbose overflow: drops inventory.items & prose, keeps bounding_box_extremes
        over_verbose = enforce_model_summary_budget(copy.deepcopy(base), budget=3500)
        self.assertLessEqual(serialized_size(over_verbose), 3500)
        self.assertTrue(over_verbose["detail_truncated"])
        self.assertEqual(over_verbose["truncated_tiers"], ["verbose"])
        self.assertNotIn("items", over_verbose["inspection"]["round_chamfer_inventory"])
        self.assertIn("bounding_box_extremes", over_verbose["inspection"])
        self.assertEqual(over_verbose["revision"], 3)

        # Diagnostic overflow: drops bounding_box_extremes, keeps essential scalars
        over_diag = enforce_model_summary_budget(copy.deepcopy(base), budget=2000)
        self.assertLessEqual(serialized_size(over_diag), 2000)
        self.assertEqual(over_diag["truncated_tiers"], ["verbose", "diagnostic"])
        self.assertNotIn("bounding_box_extremes", over_diag["inspection"])
        self.assertEqual(over_diag["inspection"]["volume_mm3"], 12000.0)
        self.assertEqual(over_diag["revision"], 3)

        # Essential overflow: reports result_budget.exceeded=True, preserves essential
        over_essential = enforce_model_summary_budget(copy.deepcopy(base), budget=128)
        self.assertTrue(over_essential["result_budget"]["exceeded"])
        self.assertEqual(over_essential["inspection"]["volume_mm3"], 12000.0)
        self.assertEqual(over_essential["revision"], 3)

    def test_golden_native_full_records_have_no_unregistered_fields_drift(self) -> None:
        results_dir = REPO_ROOT / "tests" / "unit" / "golden" / "results"
        unregistered: set[str] = set()
        for path in sorted(results_dir.glob("*_full.json")):
            payload = json.loads(path.read_text(encoding="utf-8"))
            for op in payload.get("operations") or []:
                if isinstance(op, dict):
                    unregistered.update(find_unregistered_fields(op))
        assert_golden(
            self,
            "unregistered_native_fields",
            {"unregistered_fields": sorted(unregistered)},
        )


if __name__ == "__main__":
    unittest.main()
