"""Regression tests for H-845 v0.90.0 feedback fixes (BUG-315, BUG-316, FEAT-189)."""

from __future__ import annotations

import copy
import math
import unittest
from pathlib import Path

from creo_mechdog import model_queries, schema, server
from creo_mechdog.bridge_parts.job_compact import summary_job
from creo_mechdog.server_parts import tools_server

ROOT = Path(__file__).resolve().parents[2]


class TestFeat189ChamferAngleReference(unittest.TestCase):
    def test_auto_planar_neighbor_string_shorthand_and_dict(self) -> None:
        op = schema.ChamferOp(
            op="chamfer",
            label="hex_chamf",
            size=2.0,
            chamfer_type="distance_angle",
            angle_deg=25.0,
            angle_reference="auto_planar_neighbor",
            reference_mode="sequential",
            references=[{"edge": {"kind": "edge", "id": 1}}, {"edge": {"kind": "edge", "id": 2}}],
        )
        self.assertEqual(op.angle_reference, {"kind": "auto_planar_neighbor"})

        op_norm = schema.ChamferOp(
            op="chamfer",
            label="hex_norm",
            size=2.0,
            chamfer_type="distance_angle",
            angle_deg=25.0,
            angle_reference={"kind": "auto_planar_neighbor", "prefer_normal": [0, 2, 0]},
            references=[{"edge": {"kind": "edge", "id": 3}}],
        )
        self.assertEqual(op_norm.angle_reference["prefer_normal"], [0.0, 1.0, 0.0])

        op_pref = schema.ChamferOp(
            op="chamfer",
            label="hex_small",
            size=1.5,
            chamfer_type="distance_angle",
            angle_deg=30.0,
            angle_reference={"kind": "auto_planar_neighbor", "prefer": "smallest_area"},
            references=[{"edge": {"kind": "edge", "id": 4}}],
        )
        self.assertEqual(op_pref.angle_reference["prefer"], "smallest_area")

        # Also verify plan-level validate_operations accepts auto_planar_neighbor.
        validated = schema.validate_operations(
            [
                {
                    "op": "chamfer",
                    "label": "hex_plan_ch",
                    "size": 2.0,
                    "chamfer_type": "distance_angle",
                    "angle_deg": 25.0,
                    "angle_reference": "auto_planar_neighbor",
                    "reference_mode": "sequential",
                    "references": [{"edge": {"kind": "edge", "id": 1}}],
                }
            ]
        )
        self.assertEqual(validated[0]["angle_reference"], {"kind": "auto_planar_neighbor"})

    def test_per_set_angle_reference_in_sequential_mode(self) -> None:
        op = schema.ChamferOp(
            op="chamfer",
            label="per_set_ang",
            size=1.0,
            chamfer_type="distance_angle",
            angle_deg=25.0,
            reference_mode="sequential",
            references=[
                {
                    "edge": {"kind": "edge", "id": 10},
                    "angle_reference": {"kind": "surface", "id": 100},
                },
                {
                    "edge": {"kind": "edge", "id": 11},
                    "angle_reference": "auto_planar_neighbor",
                },
            ],
        )
        self.assertIsNone(op.angle_reference)
        self.assertEqual(op.references[0]["angle_reference"], {"kind": "surface", "id": 100})
        self.assertEqual(op.references[1]["angle_reference"], {"kind": "auto_planar_neighbor"})

    def test_per_set_angle_reference_validation_errors(self) -> None:
        with self.assertRaisesRegex(ValueError, "sequential"):
            schema.ChamferOp(
                op="chamfer",
                label="bad_mode",
                size=1.0,
                chamfer_type="distance_angle",
                angle_deg=25.0,
                reference_mode="single_feature",
                references=[
                    {
                        "edge": {"kind": "edge", "id": 10},
                        "angle_reference": {"kind": "surface", "id": 100},
                    }
                ],
            )
        with self.assertRaisesRegex(ValueError, "requires angle_reference"):
            schema.ChamferOp(
                op="chamfer",
                label="missing_all",
                size=1.0,
                chamfer_type="distance_angle",
                angle_deg=25.0,
                references=[{"edge": {"kind": "edge", "id": 10}}],
            )
        with self.assertRaisesRegex(ValueError, "omit angle_reference"):
            schema.ChamferOp(
                op="chamfer",
                label="missing_one",
                size=1.0,
                chamfer_type="distance_angle",
                angle_deg=25.0,
                reference_mode="sequential",
                references=[
                    {
                        "edge": {"kind": "edge", "id": 10},
                        "angle_reference": {"kind": "surface", "id": 100},
                    },
                    {"edge": {"kind": "edge", "id": 11}},
                ],
            )
        with self.assertRaisesRegex(ValueError, "cannot be zero"):
            schema.ChamferOp(
                op="chamfer",
                label="zero_norm",
                size=1.0,
                chamfer_type="distance_angle",
                angle_deg=25.0,
                angle_reference={"kind": "auto_planar_neighbor", "prefer_normal": [0, 0, 0]},
                references=[{"edge": {"kind": "edge", "id": 10}}],
            )


class TestFeat189EdgeEnrichment(unittest.TestCase):
    def test_legacy_edges_gain_type_name_and_midpoint_without_mutation(self) -> None:
        raw_edges = [
            {
                "id": 1,
                "type": 2,
                "start": [0.0, 0.0, 0.0],
                "end": [10.0, 4.0, 0.0],
                "length_mm": 10.77,
            },
            {
                "id": 2,
                "type": 3,
                "arc": {
                    "origin": [0.0, 0.0, 0.0],
                    "v1": [1.0, 0.0, 0.0],
                    "v2": [0.0, 1.0, 0.0],
                    "radius": 5.0,
                    "start_angle": 0.0,
                    "end_angle": math.pi,
                },
                "length_mm": 5.0 * math.pi,
            },
            {
                "id": 3,
                "type": 12,
                "curve_midpoint": [2.0, 3.0, 4.0],
                "length_mm": 12.0,
            },
        ]
        model = {
            "model_id": "b" * 32,
            "model_name": "edge_enrich_test",
            "model_type": "part",
            "revision": 1,
            "status": "ready",
            "inspection": {
                "model_type": "part",
                "volume_mm3": 100.0,
                "total_surface_area_mm2": 100.0,
                "bounding_box_mm": {"min": [0, 0, 0], "max": [10, 10, 10]},
                "counts": {"features": 1, "surfaces": 6, "edges": 3, "quilts": 0, "bodies": 1},
                "length_unit": {"name": "mm", "scale_to_mm": 1.0},
                "features": [],
                "surfaces": [],
                "edges": copy.deepcopy(raw_edges),
                "quilts": [],
                "bodies": [],
                "datum_planes": [],
                "datum_axes": [],
                "parameters": [],
            },
            "aliases": {},
        }
        snapshot_before = copy.deepcopy(model["inspection"]["edges"])
        page = model_queries.inspect_page(
            model,
            detail="full",
            section="edges",
            limit=20,
            fields=["id", "type_name", "length_mm", "midpoint_mm"],
        )
        rows = page["data"]["edges"]
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["type_name"], "line")
        self.assertEqual(rows[0]["midpoint_mm"], [5.0, 2.0, 0.0])
        self.assertEqual(rows[1]["type_name"], "arc")
        self.assertAlmostEqual(rows[1]["midpoint_mm"][0], 0.0, places=6)
        self.assertAlmostEqual(rows[1]["midpoint_mm"][1], 5.0, places=6)
        self.assertAlmostEqual(rows[1]["midpoint_mm"][2], 0.0, places=6)
        self.assertEqual(rows[2]["type_name"], "spline")
        self.assertEqual(rows[2]["midpoint_mm"], [2.0, 3.0, 4.0])
        self.assertEqual(model["inspection"]["edges"], snapshot_before)


class TestBug316CapabilitiesServerAndExport(unittest.TestCase):
    def test_capabilities_formats_types_cleanly_and_keeps_transform13_desc(self) -> None:
        resp = tools_server._category_capabilities_response("assembly", {})
        for op_entry in resp["matching_operations"].values():
            for field_info in op_entry.get("fields", {}).values():
                tstr = field_info["type"]
                self.assertNotIn("BeforeValidator(", tstr)
                self.assertNotIn("FieldInfo(", tstr)
                self.assertNotIn("0x", tstr)
        kw_resp = tools_server._category_capabilities_response(None, {}, keyword="transform_13")
        t13 = kw_resp["matching_operations"]["assemble_component"]["fields"]["transform_13"]
        self.assertIn("rotation_matrix", t13["description"])
        self.assertNotIn("BeforeValidator(", t13["type"])

    def test_instructions_drop_hidden_creo_check_update(self) -> None:
        self.assertNotIn("creo_check_update", server.mcp.instructions)
        self.assertIn("creo_startup_status", server.mcp.instructions)

    def test_jpeg_options_omits_default_view_when_view_matrix_set(self) -> None:
        custom = schema.JpegOptions(view_matrix=[[1, 0, 0], [0, 0, 1], [0, -1, 0]]).model_dump()
        self.assertNotIn("view", custom)
        self.assertIn("view_matrix", custom)
        named = schema.JpegOptions(view="front").model_dump()
        self.assertEqual(named["view"], "front")

    def test_summary_job_preserves_preview_file_and_status(self) -> None:
        manifest = {
            "job_id": "1" * 32,
            "kind": "generic",
            "model_id": "2" * 32,
            "status": "succeeded",
            "stage": "verified",
            "revision": 7,
            "readonly": True,
            "result": {
                "success": True,
                "part_file": "D:/out/a.asm.1",
                "preview_file": "D:/out/a.jpg",
                "preview_status": "written",
                "sha256": "a" * 64,
            },
        }
        summary = summary_job(manifest)
        self.assertEqual(summary["result"]["preview_file"], "D:/out/a.jpg")
        self.assertEqual(summary["result"]["preview_status"], "written")


class TestNativeLayoutLimits(unittest.TestCase):
    def test_modified_native_sources_within_2000_lines(self) -> None:
        for rel in ("native/generic_round.cpp", "native/geometry_selectors.cpp"):
            with (ROOT / rel).open(encoding="utf-8") as handle:
                count = sum(1 for _ in handle)
            self.assertLessEqual(count, 2000, f"{rel} has {count} lines (> 2000)")
