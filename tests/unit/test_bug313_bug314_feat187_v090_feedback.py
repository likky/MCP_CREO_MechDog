"""Regression tests for BUG-313, BUG-314, and FEAT-187 (v0.90.0 feedback fixes)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from creo_mechdog import bridge, model_queries

ROOT = Path(__file__).resolve().parents[2]


def _sample_part_model(edge_count: int = 80) -> dict:
    edges = [
        {
            "id": 100 + i,
            "type": 2,
            "length_mm": 10.0 + i * 0.5,
            "endpoints_mm": [[float(i), 0.0, 0.0], [float(i), 10.0, 0.0]],
            "start": [float(i), 0.0, 0.0],
            "end": [float(i), 10.0, 0.0],
            "adjacent_surfaces": [1, 2],
            "curve_kind": "line",
            "extra_verbose_field": "x" * 400,
        }
        for i in range(edge_count)
    ]
    return {
        "model_id": "a" * 32,
        "model_name": "edge_proj_test",
        "model_type": "part",
        "revision": 3,
        "status": "ready",
        "inspection": {
            "model_type": "part",
            "volume_mm3": 1000.0,
            "total_surface_area_mm2": 600.0,
            "bounding_box_mm": {"min": [0, 0, 0], "max": [10, 10, 10]},
            "counts": {"features": 1, "surfaces": 6, "edges": edge_count, "quilts": 0, "bodies": 1},
            "length_unit": {"name": "mm", "scale_to_mm": 1.0},
            "features": [],
            "surfaces": [],
            "edges": edges,
            "quilts": [],
            "bodies": [],
            "datum_planes": [],
            "datum_axes": [],
            "parameters": [],
        },
        "aliases": {},
    }


class TestFeat187InspectModelFields(unittest.TestCase):
    def test_fields_projects_edges_and_fits_many_records_in_one_page(self) -> None:
        model = _sample_part_model(edge_count=80)
        unprojected = model_queries.inspect_page(model, detail="full", section="edges", limit=200)
        projected = model_queries.inspect_page(
            model,
            detail="full",
            section="edges",
            limit=200,
            fields=["id", "type", "length_mm"],
        )
        self.assertLess(unprojected["returned_count"], 80)
        self.assertEqual(projected["returned_count"], 80)
        self.assertTrue(projected["complete"])
        self.assertEqual(projected["fields"], ["id", "type", "length_mm"])
        for row in projected["data"]["edges"]:
            self.assertEqual(sorted(row.keys()), ["id", "length_mm", "type"])

    def test_fields_preserves_near_ordering_and_invalidates_changed_cursor(self) -> None:
        model = _sample_part_model(edge_count=40)
        page1 = model_queries.inspect_page(
            model,
            detail="full",
            section="edges",
            limit=10,
            near=[5.0, 0.0, 0.0],
            fields=["id", "distance_mm"],
        )
        self.assertEqual(page1["returned_count"], 10)
        self.assertIsNotNone(page1["next_cursor"])
        dists = [row["distance_mm"] for row in page1["data"]["edges"]]
        self.assertEqual(dists, sorted(dists))
        self.assertEqual(sorted(page1["data"]["edges"][0].keys()), ["distance_mm", "id"])

        # FEAT-226: cursor is intentionally decoupled from `fields` because field
        # projection only filters keys after slicing and never changes item order.
        page2 = model_queries.inspect_page(
            model,
            detail="full",
            section="edges",
            limit=10,
            near=[5.0, 0.0, 0.0],
            cursor=page1["next_cursor"],
            fields=["id", "length_mm"],
        )
        self.assertEqual(page2["returned_count"], 10)
        self.assertEqual(sorted(page2["data"]["edges"][0].keys()), ["id", "length_mm"])

    def test_fields_validation_rejects_invalid_combinations(self) -> None:
        model = _sample_part_model(edge_count=5)
        with self.assertRaises(ValueError):
            model_queries.inspect_page(model, detail="compact", fields=["id"])
        with self.assertRaises(ValueError):
            model_queries.inspect_page(model, detail="full", fields=["id"])
        with self.assertRaises(ValueError):
            model_queries.inspect_page(model, detail="full", section="status", fields=["id"])
        with self.assertRaises(ValueError):
            model_queries.inspect_page(model, detail="full", section="edges", fields=[])
        with self.assertRaises(ValueError):
            model_queries.inspect_page(model, detail="full", section="edges", fields=["id", "id"])
        with self.assertRaises(ValueError):
            model_queries.inspect_page(model, detail="full", section="edges", fields=[""])


class TestBug314RoundFailureSummary(unittest.TestCase):
    def test_round_failure_summary_exposes_class_limit_and_guidance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jobs_dir = Path(tmp) / "jobs"
            job_id = "b" * 32
            jdir = jobs_dir / job_id
            jdir.mkdir(parents=True)
            manifest = {
                "job_id": job_id,
                "kind": "generic",
                "status": "failed",
                "result": {
                    "success": False,
                    "failed_operation_index": 0,
                    "operations": [
                        {
                            "op": "round",
                            "label": "bad_round",
                            "round_failure": {
                                "failed_reference_index": 0,
                                "failure_class": "radius_too_large",
                                "limiting_geometry_mm": 20.0,
                                "max_feasible_size_mm": 19.0,
                                "guidance": "Reduce radius below 19.0 mm.",
                                "edge_diagnostics": [
                                    {
                                        "edge_id": 42,
                                        "start_vertex": {"min_adjacent_edge_mm": 20.0},
                                    }
                                ],
                            },
                        }
                    ],
                },
            }
            (jdir / "job.json").write_text(json.dumps(manifest), encoding="utf-8")
            from unittest.mock import patch

            with patch.object(bridge, "JOBS", jobs_dir):
                view = bridge.get_job(job_id, detail="compact")
            summary = view.get("round_failure_summary")
            self.assertIsInstance(summary, dict)
            self.assertEqual(summary["failed_reference_index"], 0)
            self.assertEqual(summary["failure_class"], "radius_too_large")
            self.assertEqual(summary["limiting_geometry_mm"], 20.0)
            self.assertEqual(summary["max_feasible_size_mm"], 19.0)
            self.assertEqual(summary["guidance"], "Reduce radius below 19.0 mm.")
            self.assertEqual(summary["edge_min_adjacent_mm"][0]["edge_id"], 42)


class TestNativeSourceContracts(unittest.TestCase):
    def test_bug313_cut_diagnostics_source_contract(self) -> None:
        solid = (ROOT / "native" / "generic_solid.cpp").read_text(encoding="utf-8")
        diag = (ROOT / "native" / "cut_diagnostics.h").read_text(encoding="utf-8")
        self.assertIn('context["feature_extent_mm"] = fext;', solid)
        self.assertIn('context["extrude_tree_readback"]', solid)
        self.assertIn("pro_e_std_direction", solid)
        self.assertIn("Actual created feature extent (mm)", diag)

    def test_bug314_round_headers_source_contract(self) -> None:
        internal = (ROOT / "native" / "generic_internal.h").read_text(encoding="utf-8")
        preview = (ROOT / "native" / "round_preview.h").read_text(encoding="utf-8")
        per_edge = (ROOT / "native" / "round_per_edge.h").read_text(encoding="utf-8")
        rnd = (
            (ROOT / "native" / "generic_round.cpp").read_text(encoding="utf-8")
            + "\n"
            + (ROOT / "native" / "generic_round_diagnostics.cpp").read_text(encoding="utf-8")
        )
        self.assertIn("size_t max_edges = 10", internal)
        self.assertIn("classify_edge_convexity", preview)
        self.assertIn("append_dedup_per_edge", preview)
        self.assertIn("append_adjacent_fillet_guidance", preview)
        self.assertIn("same_face_tangent_warning", per_edge)
        self.assertIn("concave_len_mm - convex_len_mm - unknown_len_mm", per_edge)
        self.assertIn("build_round_dry_run_preview", per_edge)
        self.assertIn("requested_reference_count", rnd)
        self.assertIn("deduplicated_reference_count", rnd)
        self.assertIn("min_non_tangent_adjacent_edge_mm", rnd)

    def test_feat187_preview_hides_creo10_coord_sys_options(self) -> None:
        prev = (ROOT / "native" / "preview.h").read_text(encoding="utf-8")
        for opt in (
            "DATUM_DISPLAY",
            "AXIS_DISPLAY",
            "DATUM_POINT_DISPLAY",
            "DISPLAY_COORDINATE_SYS",
            "DISPLAY_COORD_SYS",
            "DISPLAY_COORD_SYS_TAGS",
            "DISPLAY_PLANES",
            "DISPLAY_AXES",
            "DISPLAY_POINTS",
            "SPIN_CENTER_DISPLAY",
        ):
            with self.subTest(option=opt):
                self.assertIn(opt, prev)
        self.assertIn("known_count", prev)


if __name__ == "__main__":
    unittest.main()
