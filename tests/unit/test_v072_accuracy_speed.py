"""Unit tests for v0.72.0 (FEAT-160 & BUG-282):

- N1: section_area_agreement cross-check & spline fidelity note
- N2: profile.input_entity_count & sampled_segment_count
- N4: no contradictory recovery_guidance when failed_model_cleanup erased new model
- N5: round dry_run precheck (estimated delta, tangent filter, twin-pair suggested_groups)
- N6 & skip_preview: replace_if_exists & skip_preview tool parameters
- N7: inline_wait sets wait_mode='inline' and waited_seconds from inline_wait_ms
- A5: step_verifications includes the final operation
- A9: JpegOptions fit/zoom validation & preview.h pan/zoom wiring
"""

from __future__ import annotations

import asyncio
import os
import unittest
from pathlib import Path
from unittest import mock

from pydantic import ValidationError

from creo_mechdog import inline_wait, rollback_status, server
from creo_mechdog.results.annotations import annotate_profiles
from creo_mechdog.schemas.export_import import JpegOptions

REPO_ROOT = Path(__file__).resolve().parents[2]


class V072AccuracySpeedTests(unittest.TestCase):
    def test_n1_section_area_agreement_warns_on_mismatch_and_n2_counts(self):
        inputs = [
            {
                "op": "sketch",
                "label": "sk_sp",
                "plane": "XY",
                "entities": [
                    {
                        "type": "spline",
                        "name": "sp",
                        "points": [[0, 0], [10, 1], [20, 6], [30, 1], [40, 0]],
                    },
                    {"type": "line", "name": "l1", "start": [40, 0], "end": [40, -5]},
                    {"type": "line", "name": "l2", "start": [40, -5], "end": [0, -5]},
                    {"type": "line", "name": "l3", "start": [0, -5], "end": [0, 0]},
                ],
            }
        ]
        result = {
            "operations": [
                {
                    "op": "sketch",
                    "label": "sk_sp",
                    "native_section": {"solved_section_area_mm2": 269.6897},
                }
            ]
        }
        annotate_profiles(result, inputs)
        op = result["operations"][0]
        # N2: input_entity_count reflects 4 logical input entities; sampled_segment_count has segments
        self.assertEqual(op["profile"]["input_entity_count"], 4)
        self.assertGreater(op["profile"]["sampled_segment_count"], 4)
        self.assertTrue(op["profile"]["contains_interpolating_spline"])
        self.assertIn("analytic-input-only", op["profile"]["area_fidelity_note"])
        # N1: cross-check flags mismatch > 0.5%
        agree = op["section_area_agreement"]
        self.assertEqual(agree["status"], "mismatch")
        self.assertGreater(abs(agree["delta_pct"]), 0.5)
        self.assertIn("warning", agree)
        self.assertTrue(
            any(w.get("code") == "SKETCH_AREA_MISMATCH" for w in result.get("warnings", []))
        )

    def test_n1_section_area_agreement_ok_within_threshold(self):
        inputs = [
            {
                "op": "sketch",
                "label": "sk_rect",
                "plane": "XY",
                "entities": [
                    {"type": "rectangle", "name": "r", "min": [0, 0], "max": [20, 10]},
                ],
            }
        ]
        result = {
            "operations": [
                {
                    "op": "sketch",
                    "label": "sk_rect",
                    "native_section": {"solved_section_area_mm2": 200.0},
                }
            ]
        }
        annotate_profiles(result, inputs)
        op = result["operations"][0]
        self.assertEqual(op["section_area_agreement"]["status"], "ok")
        self.assertAlmostEqual(op["section_area_agreement"]["delta_pct"], 0.0, places=4)
        self.assertNotIn("warnings", result)

    def test_n4_no_recovery_guidance_when_new_model_erased(self):
        manifest = {
            "status": "failed",
            "result": {
                "success": False,
                "failed_stage": "execute_extrude",
                "rollback_status": "not_attempted",
                "failed_model_cleanup": {"attempted": True, "status": "erased"},
                "terminal_effect": {
                    "managed_model": {
                        "effect": "no_effect",
                        "status": "confirmed",
                        "reason": "new_model_cleanup_confirmed",
                    }
                },
            },
        }
        rollback_status.ensure_native_outcome(manifest)
        self.assertNotIn("recovery_guidance", manifest)
        self.assertNotIn("recovery_guidance", manifest["result"])

        # Existing model without rollback still gets recovery_guidance
        manifest_existing = {
            "status": "failed",
            "result": {
                "success": False,
                "failed_stage": "execute_extrude",
                "rollback_status": "failed",
            },
        }
        rollback_status.ensure_native_outcome(manifest_existing)
        self.assertIn("recovery_guidance", manifest_existing)

    def test_n6_and_skip_preview_exposed_on_plan_and_ir_tools(self):
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            tools = {t.name: t for t in asyncio.run(server.mcp.list_tools())}
        for name in ("creo_execute_plan", "creo_execute_ir"):
            props = tools[name].input_schema.get("properties", {})
            self.assertIn("replace_if_exists", props)
            self.assertIn("skip_preview", props)
            self.assertEqual(props["replace_if_exists"].get("default"), False)
            self.assertEqual(props["skip_preview"].get("default"), False)

    def test_n7_inline_wait_populates_waited_seconds_and_wait_mode(self):
        merged = inline_wait._merge_terminal_receipt(
            {"job_id": "a" * 32, "status": "queued"},
            {"job_id": "a" * 32, "status": "succeeded", "wait_seconds": 0, "waited_seconds": 0.0},
            elapsed_ms=3456,
        )
        self.assertTrue(merged["inline_completed"])
        self.assertEqual(merged["wait_mode"], "inline")
        self.assertAlmostEqual(merged["waited_seconds"], 3.456, places=3)

    def test_a9_jpeg_options_fit_and_zoom_validation(self):
        opt = JpegOptions(view="iso", fit="tight", zoom=2.5, width_px=1200, height_px=900)
        self.assertEqual(opt.view, "isometric")
        self.assertEqual(opt.fit, "tight")
        self.assertEqual(opt.zoom, 2.5)
        with self.assertRaises(ValidationError):
            JpegOptions(zoom=0.0)
        with self.assertRaises(ValidationError):
            JpegOptions(zoom=25.0)
        with self.assertRaises(ValidationError):
            JpegOptions(fit="invalid")  # type: ignore[arg-type]

    def test_native_n5_n6_a5_a9_source_wiring(self):
        round_h = (REPO_ROOT / "native" / "round_per_edge.h").read_text(encoding="utf-8")
        self.assertIn("build_round_precheck_metrics", round_h)
        self.assertIn("suggested_groups", round_h)
        self.assertIn("estimated_material_delta_mm3", round_h)

        run_cpp = (REPO_ROOT / "native" / "generic_run.cpp").read_text(encoding="utf-8")
        self.assertIn("replace_if_exists", run_cpp)
        self.assertIn("BUG-282 (A5)", run_cpp)

        preview_h = (REPO_ROOT / "native" / "preview.h").read_text(encoding="utf-8")
        self.assertIn("ProWindowPanZoomMatrixSet", preview_h)
        self.assertIn("effective_zoom", preview_h)


if __name__ == "__main__":
    unittest.main()
