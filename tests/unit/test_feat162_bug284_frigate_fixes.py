"""Regression tests for FEAT-162 and BUG-284 (2026-12-13 frigate feedback fixes)."""

from __future__ import annotations

import pathlib
import typing
import unittest

from pydantic import ValidationError

import creo_mechdog.server  # noqa: F401  # initialize facade before server_parts
from creo_mechdog import (
    capabilities,
    capability_pages,
    compact_sections,
    cut_geometry_context,
    geometry_deviation,
    job_pages,
    references,
)
from creo_mechdog.generic_parts.preflight import callback_free_route_hint
from creo_mechdog.results import limits as result_limits
from creo_mechdog.schemas.export_import import JpegOptions
from creo_mechdog.schemas.solid import BooleanOp, ExtrudeOp
from creo_mechdog.server_parts import tools_model_io, tools_surface


class Feat162Bug284Tests(unittest.TestCase):
    def test_p0_1_usable_now_and_callback_free_alternatives(self):
        fams = capabilities.families()
        projected = capabilities.project_worker_availability(
            fams,
            identity=None,
            runtime=None,
            callback_runtime={"readiness": "unknown", "reason": "not_loaded"},
        )
        self.assertFalse(projected["loft"]["usable_now"])
        self.assertFalse(projected["surface_loft"]["usable_now"])
        self.assertTrue(projected["sketch_dimensioning"]["usable_now"])

        summary = capability_pages._section_summary({"families": projected})
        self.assertFalse(summary["loft"]["usable_now"])
        self.assertFalse(summary["surface_loft"]["usable_now"])
        self.assertTrue(summary["sketch_dimensioning"]["usable_now"])

        loft_hint = callback_free_route_hint(has_loft=True, has_panel=False)
        self.assertIn("draft_angle", loft_hint)
        self.assertIn("boolean_bodies", loft_hint)
        self.assertIn("label", loft_hint)

        panel_hint = callback_free_route_hint(has_loft=False, has_panel=True)
        self.assertIn("boolean_bodies", panel_hint)

    def test_p0_2_boolean_bodies_label_ref_schema_and_docs(self):
        op = BooleanOp(
            op="boolean_bodies",
            label="bulb_intersect",
            method="intersect",
            targets=[{"kind": "body", "label": "bulb_rev"}],
            tools=[{"kind": "body", "label": "bulb_side"}],
        )
        self.assertEqual(op.targets[0]["label"], "bulb_rev")
        self.assertEqual(op.tools[0]["label"], "bulb_side")

        ref_caps = references.reference_capabilities()
        bb_ex = ref_caps["by_tool"]["creo_boolean_bodies"]
        self.assertIn("targets_by_label", bb_ex)
        self.assertIn("tools_by_label", bb_ex)
        self.assertIn("label", bb_ex["requires"])
        self.assertIn("label", tools_surface.creo_boolean_bodies.__doc__ or "")

    def test_p1_1_cut_geometry_context_both_sides_material_and_into_material_hint(self):
        raw = {
            "status": "no_material_removed",
            "operation": "extrude",
            "mode": "cut",
            "direction": "positive",
            "direction_sign": 1,
            "sketch_frame": {
                "available": True,
                "origin_mm": [0.0, -6900.0, 0.0],
                "normal": [0.0, -1.0, 0.0],
            },
            "depth_interval_mm": {
                "available": True,
                "start_offset_mm": 0.0,
                "end_offset_mm": 1500.0,
                "effective_depth_mm": 1500.0,
            },
            "material_interval_mm": {
                "available": True,
                "min": -13800.0,
                "max": 0.0,
                "positive_side_mm": None,
                "negative_side_mm": [-13800.0, 0.0],
                "positive_side_has_material": False,
                "negative_side_has_material": True,
                "basis": "conservative_orientation_box",
                "query_code": 0,
            },
            "volume_mm3": {"before": 1000.0, "after": 1000.0, "removed": 0.0},
        }
        ctx = cut_geometry_context.normalize_cut_geometry_context(raw)
        self.assertTrue(ctx["material_interval_mm"]["available"])
        self.assertFalse(ctx["material_interval_mm"]["positive_side_has_material"])
        self.assertTrue(ctx["material_interval_mm"]["negative_side_has_material"])
        self.assertIn("-13800", ctx["summary"])
        self.assertIn("into_material=true", ctx["summary"])
        self.assertIn('direction="negative"', ctx["summary"])
        self.assertTrue(any("into_material=true" in s for s in ctx["suggestions"]))
        self.assertTrue(any('direction="negative"' in s for s in ctx["suggestions"]))

    def test_p1_2_extrude_into_material_for_add_and_compact_preservation(self):
        op = ExtrudeOp(
            op="extrude",
            label="stern_bar",
            sketch="sk_bar",
            mode="add",
            depth=10200.0,
            into_material=True,
        )
        self.assertTrue(op.into_material)
        with self.assertRaises(ValidationError):
            ExtrudeOp(
                op="extrude",
                label="surf_bad",
                sketch="sk_bar",
                mode="surface",
                depth=10.0,
                into_material=True,
            )
        for key in ("extrude_direction", "direction_may_be_flipped", "material_side_warning"):
            self.assertIn(key, compact_sections.OPERATION_KEYS)
            self.assertIn(key, result_limits.OUTCOME_OPERATION_KEYS)

    def test_p1_3_geometry_deviation_inclined_default_and_failed_operation_hint(self):
        native_dev = {
            "available": True,
            "max_deviation_mm": 0.012946,
            "warning_threshold_mm": 0.0005,
            "enforced": True,
            "tolerance_source": "inclined_plane_default",
            "suggested_geometry_tolerance_mm": 0.026,
            "stages": {},
        }
        norm = geometry_deviation.normalize_geometry_deviation(native_dev)
        self.assertEqual(norm["tolerance_source"], "inclined_plane_default")
        self.assertAlmostEqual(norm["suggested_geometry_tolerance_mm"], 0.026)

        res = {
            "failed_operation": {"index": 0, "op": "sketch", "label": "skf_pos_4"},
            "operations": [{"op": "sketch", "label": "skf_pos_4", "geometry_deviation": norm}],
        }
        geometry_deviation.attach_failed_operation_geometry_deviation(res)
        fo = res["failed_operation"]
        self.assertAlmostEqual(fo["suggested_geometry_tolerance_mm"], 0.026)
        self.assertIn("geometry_tolerance_mm=0.026", fo["hint"])

        # Verify native C++ source appends hint for input_precision and inclined_plane_default.
        src = pathlib.Path("native/sketch_coordinates.cpp").read_text(encoding="utf-8")
        self.assertIn('tol_source == "input_precision"', src)
        self.assertIn('tol_source == "inclined_plane_default"', src)

    def test_p2_1_single_op_subtree_inline_when_within_budget(self):
        manifest = {
            "job_id": "job_inline_op",
            "status": "completed",
            "operations": [{"op": "sketch", "label": "sk1"}, {"op": "extrude", "label": "e1"}],
            "result": {
                "operations": [
                    {"op": "sketch", "label": "sk1", "feature_id": 10},
                    {
                        "op": "extrude",
                        "label": "e1",
                        "feature_id": 11,
                        "extrude_depth": {"depth_mm": 20.0, "direction": "positive"},
                        "add_volume_check": {"before_mm3": 0.0, "after_mm3": 100.0, "reason": None},
                    },
                ]
            },
        }
        page = job_pages.job_page(manifest, section="operations_result[1]")
        self.assertTrue(page["complete"])
        self.assertTrue(page["subtree_inline"])
        self.assertEqual(page["total"], 1)
        self.assertEqual(page["returned_count"], 1)
        self.assertIsNone(page["next_cursor"])
        self.assertEqual(page["data"]["operations_result[1]"][0]["label"], "e1")
        self.assertEqual(page["data"]["operations_result[1]"][0]["extrude_depth"]["depth_mm"], 20.0)

    def test_p2_2_jpeg_options_bbox_and_target_mm(self):
        opts = JpegOptions(view="iso", fit="bbox", zoom=2.5, target_mm=[1000.0, 0.0, -5600.0])
        dumped = opts.model_dump()
        self.assertEqual(dumped["view"], "isometric")
        self.assertEqual(dumped["fit"], "bbox")
        self.assertAlmostEqual(dumped["zoom"], 2.5)
        self.assertEqual(dumped["target_mm"], [1000.0, 0.0, -5600.0])

        with self.assertRaises(ValidationError):
            JpegOptions(target_mm=[1.0, 2.0])
        with self.assertRaises(ValidationError):
            JpegOptions(target_mm=[1.0, True, 3.0])

        # Tool annotation documents fit, zoom, and target_mm.
        hints = typing.get_type_hints(tools_model_io.creo_export_model, include_extras=True)
        ann = hints["jpeg_options"]
        desc = ann.__metadata__[0].description
        self.assertIn("tight", desc)
        self.assertIn("bbox", desc)
        self.assertIn("zoom", desc)
        self.assertIn("target_mm", desc)

    def test_p2_3_capability_boundary_notes(self):
        fams = capabilities.families()
        self.assertIn("Creo 10.0.0.0", fams["datums"]["limits"])
        self.assertIn("auto_included_dependencies", fams["feature_lifecycle"]["dependency_rule"])
        self.assertIn("label", fams["boolean_bodies"]["scope"])


if __name__ == "__main__":
    unittest.main()
