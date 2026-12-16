"""Regression unit tests for BUG-297 and FEAT-173 (2026-12-15 quad-drone feedback)."""

from __future__ import annotations

import asyncio
import unittest
from pathlib import Path

from creo_mechdog import blend_callback, bridge, seeds, server
from creo_mechdog.generic_parts.preflight import callback_free_route_hint
from creo_mechdog.results.limits import OUTCOME_OPERATION_KEYS
from tools.native_code import read_native

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestBug297Feat173(unittest.TestCase):
    def test_measured_bbox_mm_prefers_solid_face_tessellation_with_outline_fallback(self) -> None:
        verify_src = read_native("generic_verify.cpp")
        self.assertIn("J measured_bbox_mm(const J &state)", verify_src)
        tess_idx = verify_src.index('state.contains("bounding_box_mm")')
        body_idx = verify_src.index('state.contains("bodies")')
        self.assertLess(tess_idx, body_idx)
        self.assertIn("solid_face_tessellation", verify_src)
        self.assertIn("native_body_outline", verify_src)

    def test_axis_pattern_native_auto_reorder_and_rejection_contract(self) -> None:
        placement_src = read_native("placement.cpp")
        self.assertIn("AutoReorderAxisBeforeLeader", placement_src)
        self.assertIn("AXIS_PATTERN_AXIS_AFTER_LEADER", placement_src)
        self.assertIn("is_pure_datum_feature_type", placement_src)
        self.assertIn("axis_auto_reordered", placement_src)
        self.assertIn("auto_reordered_feature_ids", placement_src)

        dispatch_src = read_native("generic_dispatch.cpp")
        self.assertIn('"axis_auto_reordered"', dispatch_src)
        self.assertIn('"auto_reordered_feature_ids"', dispatch_src)

    def test_compact_operation_keys_preserve_axis_auto_reorder_fields(self) -> None:
        self.assertIn("axis_auto_reordered", OUTCOME_OPERATION_KEYS)
        self.assertIn("auto_reordered_feature_ids", OUTCOME_OPERATION_KEYS)
        manifest = {
            "job_id": "job-axis-reorder",
            "kind": "generic",
            "model_id": "m1",
            "status": "succeeded",
            "revision": 2,
            "operations": [{"op": "axis_pattern"}],
            "result": {
                "success": True,
                "saved_file_reloaded_and_verified": True,
                "operations": [
                    {
                        "op": "axis_pattern",
                        "label": "p03_pat",
                        "execution_status": "succeeded",
                        "effect_status": "committed",
                        "axis_auto_reordered": True,
                        "auto_reordered_feature_ids": [12],
                        "instance_count": 2,
                        "angles_deg": [0.0, 180.0],
                    }
                ],
            },
        }
        compact = bridge.compact_job(manifest)
        op_out = compact["result"]["operations"][0]
        self.assertTrue(op_out["axis_auto_reordered"])
        self.assertEqual(op_out["auto_reordered_feature_ids"], [12])

    def test_new_loft_part_docs_clarify_single_part_continuation_and_revolve_alt(self) -> None:
        self.assertIn("creo_execute_plan", seeds.CALLBACK_FREE_ROUTE["note"])
        hint = callback_free_route_hint(has_loft=True, has_panel=False)
        self.assertIn("creo_execute_plan", hint)
        self.assertIn("revolve(mode='add')", hint)

        guidance = blend_callback.callback_guidance({"readiness": "not_loaded"})
        note = guidance["unaffected_alternatives"]["creo_new_loft_part"]["note"]
        self.assertIn("creo_execute_plan", note)

        caps = asyncio.run(server.creo_capabilities(category="surface"))
        routes = caps["callback_free_alternatives"]["routes"]
        self.assertTrue(any("creo_execute_plan" in r["scope"] for r in routes))
        self.assertTrue(any("revolve(mode='add')" in r["scope"] for r in routes))

        recipe = asyncio.run(server.creo_get_recipe(topic="solid_blend_and_seeds"))[
            "content_markdown"
        ]
        self.assertIn("creo_execute_plan", recipe)
        self.assertIn('revolve(mode="add")', recipe)

    def test_creo_modeling_skill_synced_with_quad_drone_findings(self) -> None:
        skill_root = REPO_ROOT / ".agents" / "skills" / "creo-modeling"
        skill_md = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        sweep_md = (skill_root / "references" / "sweep.md").read_text(encoding="utf-8")
        job_results_md = (skill_root / "references" / "job_results.md").read_text(encoding="utf-8")
        lessons_md = (skill_root / "references" / "lessons.md").read_text(encoding="utf-8")

        self.assertIn("creo_execute_plan", skill_md)
        self.assertIn('revolve(mode="add")', skill_md)
        self.assertIn("axis_auto_reordered", sweep_md)
        self.assertIn("BUG-297", job_results_md)
        self.assertIn("axis_auto_reordered", job_results_md)
        self.assertIn("四旋翼无人机", lessons_md)


if __name__ == "__main__":
    unittest.main()
