"""Parametrized >32 KiB budget trimming & protected-key regression tests (DEV-126)."""

from __future__ import annotations

import copy
import unittest

from creo_mechdog.compact_sections import PROTECTED_RESULT_KEYS, apply_sections
from creo_mechdog.model_queries import RESPONSE_BUDGET, serialized_size
from creo_mechdog.results.limits import (
    FAILED_EVIDENCE_KEYS,
    OUTCOME_OPERATION_KEYS,
    PROTECTED_OPERATION_KEYS,
    ROUND_PRECHECK_COMPACT_KEYS,
    SAMPLE_LIMIT,
)
from creo_mechdog.results.status import enforce_compact_budget


def _base_op(index: int = 0, *, op: str = "extrude", failed: bool = False) -> dict:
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


def _sample_value_for_key(key: str):
    if key == "edge_filter_matches":
        return [{"reference_index": 0, "matched_count": 4, "matched_edge_ids": [1, 2, 3, 4]}]
    if key == "precheck":
        return {
            "non_tangent_edge_count": 4,
            "estimated_material_delta_mm3": -3.25,
            "half_thickness_warning": False,
        }
    if key in ("succeeded", "unchanged", "dry_run", "has_interference", "axis_auto_reordered"):
        return True
    if key in ("index", "resolved_count", "operations_total"):
        return 3
    if key in ("warnings", "angles_deg", "quilt_ids", "purged_labels", "feature_errors"):
        return [f"sample_{key}"]
    return f"sentinel_{key}"


class BudgetTrimmingRegressionTests(unittest.TestCase):
    def test_core_protected_keys_guardrail_membership(self) -> None:
        self.assertTrue(
            {
                "op",
                "index",
                "label",
                "succeeded",
                "execution_status",
                "effect_status",
                "unchanged",
                "message",
            }
            <= set(PROTECTED_OPERATION_KEYS)
        )
        self.assertTrue(
            {
                "edge_filter_matches",
                "degenerate_full_round",
                "section_area_agreement",
                "material_removed_mm3",
                "dry_run",
                "resolved_count",
                "sweep_geometry",
                "helical_sweep",
                "axis_auto_reordered",
                "bspline_fit",
                "bspline_fairness",
                "max_feasible_size_mm",
                "cut_interval_mm",
                "has_interference",
            }
            <= set(OUTCOME_OPERATION_KEYS)
        )
        self.assertTrue(
            {"precheck", "feature_errors", "round_failure", "failed_operation"}
            <= set(FAILED_EVIDENCE_KEYS)
        )
        self.assertTrue(
            {
                "success",
                "saved_file_reloaded_and_verified",
                "rollback_succeeded",
                "message",
                "code",
                "warnings",
            }
            <= set(PROTECTED_RESULT_KEYS)
        )

    def test_every_protected_operation_key_survives_32k_trim(self) -> None:
        for key in dict.fromkeys(PROTECTED_OPERATION_KEYS):
            with self.subTest(key=key):
                op = _base_op()
                op["bloat"] = "x" * 40_000
                expected = copy.deepcopy(op[key])
                summary = {"result": {"success": True, "operations": [op]}}
                self.assertGreater(serialized_size(summary), RESPONSE_BUDGET)

                trimmed = enforce_compact_budget(summary)
                self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
                kept = trimmed["result"]["operations"][0]
                self.assertNotIn("bloat", kept)
                self.assertTrue(kept["detail_truncated"])
                self.assertEqual(kept[key], expected)

    def test_every_outcome_operation_key_survives_32k_trim(self) -> None:
        for key in dict.fromkeys(OUTCOME_OPERATION_KEYS):
            with self.subTest(key=key):
                op = _base_op()
                value = _sample_value_for_key(key)
                op[key] = value
                op["bloat"] = "x" * 40_000
                summary = {"result": {"success": True, "operations": [op]}}
                self.assertGreater(serialized_size(summary), RESPONSE_BUDGET)

                trimmed = enforce_compact_budget(summary)
                self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
                kept = trimmed["result"]["operations"][0]
                self.assertNotIn("bloat", kept)
                self.assertTrue(kept["detail_truncated"])
                self.assertEqual(kept[key], value)

    def test_every_protected_result_key_survives_sections_and_32k_trim(self) -> None:
        for key in dict.fromkeys(PROTECTED_RESULT_KEYS):
            with self.subTest(key=key):
                op = _base_op()
                op["bloat"] = "x" * 40_000
                result_block = {
                    "success": True,
                    "code": 0,
                    "message": "ok",
                    "saved_file_reloaded_and_verified": True,
                    "preview": {"path": "preview.jpg"},
                    "operations": [op],
                }
                value = _sample_value_for_key(key)
                result_block.setdefault(key, value)
                expected = copy.deepcopy(result_block[key])

                summary = {"job_id": "a" * 32, "status": "succeeded", "result": result_block}
                projected = apply_sections(summary, [])
                self.assertIn(key, projected["result"])
                self.assertEqual(projected["result"][key], expected)

                # Now pass with operations kept so >32 KiB budget trimming runs too.
                projected_with_ops = apply_sections(summary, ["operations"])
                self.assertGreater(serialized_size(projected_with_ops), RESPONSE_BUDGET)
                trimmed = enforce_compact_budget(projected_with_ops)
                self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
                self.assertIn(key, trimmed["result"])
                if key == "operations_total":
                    self.assertEqual(trimmed["result"][key], 1)
                elif key == "operations_truncated":
                    self.assertFalse(trimmed["result"][key])
                else:
                    self.assertEqual(trimmed["result"][key], expected)

    def test_every_failed_evidence_key_survives_32k_trim_on_failed_record(self) -> None:
        for key in dict.fromkeys(FAILED_EVIDENCE_KEYS):
            with self.subTest(key=key):
                op = _base_op(op="round" if key == "precheck" else "extrude", failed=True)
                value = _sample_value_for_key(key)
                op[key] = value
                op["bloat"] = "x" * 40_000
                summary = {
                    "result": {
                        "success": False,
                        "failed_operation_index": 0,
                        "operations": [op],
                    }
                }
                self.assertGreater(serialized_size(summary), RESPONSE_BUDGET)

                trimmed = enforce_compact_budget(summary)
                self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
                kept = trimmed["result"]["operations"][0]
                self.assertNotIn("bloat", kept)
                self.assertEqual(kept[key], value)

    def test_multi_op_60_ops_with_tail_failure_keeps_failed_record_within_budget(self) -> None:
        ops = []
        for idx in range(60):
            is_failed = idx == 55
            rec = _base_op(idx, failed=is_failed)
            rec["bloat"] = "z" * 1_200
            if is_failed:
                rec["failed_stage"] = "regeneration"
                rec["feature_errors"] = {"total": 1, "truncated": False, "sample": [{"code": -1}]}
            ops.append(rec)

        summary = {
            "result": {
                "success": False,
                "failed_operation_index": 55,
                "operations": ops,
            }
        }
        self.assertGreater(serialized_size(summary), RESPONSE_BUDGET)

        trimmed = enforce_compact_budget(summary)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        res = trimmed["result"]
        self.assertEqual(res["operations_total"], 60)
        self.assertTrue(res["operations_truncated"])
        self.assertEqual(len(res["operations"]), SAMPLE_LIMIT + 1)
        tail = res["operations"][-1]
        self.assertEqual(tail["index"], 55)
        self.assertEqual(tail["execution_status"], "failed")
        self.assertEqual(tail["failed_stage"], "regeneration")
        self.assertEqual(tail["feature_errors"]["sample"][0]["code"], -1)

    def test_round_precheck_nested_trimming_under_32k_budget(self) -> None:
        precheck = {
            "non_tangent_edge_count": 50,
            "non_tangent_total_length_mm": 210.5,
            "estimated_material_delta_mm3": -14.2,
            "suggested_expected_material_delta_mm3": {"min": -18.0, "max": -10.0},
            "half_thickness_warning": True,
            "half_thickness_warning_source": "adjacent_wall_span",
            "twin_pair_count": 3,
            "min_adjacent_wall_width_mm": 1.2,
            "half_thickness_note": "Split opposing sides.",
            "tangent_edge_ids": list(range(1, 51)),
            "thin_wall_edge_ids": list(range(200, 230)),
            "suggested_groups": [
                {"group": 0, "edge_ids": [1, 2]},
                {"group": 1, "edge_ids": [3, 4, 5]},
            ],
        }
        op = _base_op(op="round")
        op["dry_run"] = True
        op["precheck"] = precheck
        op["bloat"] = "b" * 40_000
        summary = {"result": {"success": True, "operations": [op]}}

        trimmed = enforce_compact_budget(summary)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        kept_pre = trimmed["result"]["operations"][0]["precheck"]
        for k in ROUND_PRECHECK_COMPACT_KEYS:
            self.assertEqual(kept_pre[k], precheck[k])
        self.assertEqual(kept_pre["tangent_edge_count"], 50)
        self.assertTrue(kept_pre["tangent_edge_ids"]["truncated"])
        self.assertEqual(len(kept_pre["tangent_edge_ids"]["sample"]), SAMPLE_LIMIT)
        self.assertEqual(kept_pre["thin_wall_edge_count"], 30)
        self.assertNotIn("thin_wall_edge_ids", kept_pre)
        self.assertEqual(kept_pre["suggested_groups_count"], 2)
        self.assertEqual(kept_pre["suggested_group_sizes"], [2, 3])

    def test_edge_filter_matches_overflow_compaction_under_32k_budget(self) -> None:
        matches = [
            {
                "reference_index": i,
                "matched_count": 30,
                "expected_count": 30,
                "expected_count_mode": "exact",
                "matched_edge_ids": list(range(1000 + i * 30, 1000 + (i + 1) * 30)),
                "verbose_extra": "drop-me",
            }
            for i in range(25)
        ]
        op = _base_op(op="round")
        op["edge_filter_matches"] = matches
        op["bloat"] = "m" * 40_000
        summary = {"result": {"success": True, "operations": [op]}}

        trimmed = enforce_compact_budget(summary)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        compacted = trimmed["result"]["operations"][0]["edge_filter_matches"]
        self.assertEqual(compacted["total"], 25)
        self.assertTrue(compacted["truncated"])
        self.assertEqual(len(compacted["sample"]), SAMPLE_LIMIT)
        first = compacted["sample"][0]
        self.assertEqual(first["matched_count"], 30)
        self.assertNotIn("verbose_extra", first)
        self.assertEqual(first["matched_edge_ids"]["total"], 30)
        self.assertTrue(first["matched_edge_ids"]["truncated"])
        self.assertEqual(len(first["matched_edge_ids"]["sample"]), SAMPLE_LIMIT)

    def test_stage3_honest_budget_overflow_keeps_protected_evidence(self) -> None:
        op = _base_op(failed=True)
        op["material_removed_mm3"] = 123.45
        op["failed_stage"] = "regeneration"
        op["bloat"] = "z" * 1_000
        summary = {
            "result": {
                "success": False,
                "failed_operation_index": 0,
                "message": "Protected failure context must remain intact",
                "saved_file_reloaded_and_verified": False,
                "rollback_succeeded": True,
                "operations": [op],
            }
        }
        trimmed = enforce_compact_budget(summary, budget=256)
        res = trimmed["result"]
        self.assertTrue(res["result_budget"]["exceeded"])
        self.assertEqual(res["result_budget"]["budget_bytes"], 256)
        self.assertGreater(res["result_budget"]["serialized_bytes"], 256)
        self.assertEqual(res["message"], "Protected failure context must remain intact")
        self.assertTrue(res["rollback_succeeded"])
        self.assertEqual(res["operations"][0]["material_removed_mm3"], 123.45)
        self.assertEqual(res["operations"][0]["failed_stage"], "regeneration")


if __name__ == "__main__":
    unittest.main()
