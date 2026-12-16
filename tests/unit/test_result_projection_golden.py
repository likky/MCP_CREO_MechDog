"""Offline boundary-2 golden contract tests (native result -> full/compact projections)."""

from __future__ import annotations

import copy
import unittest

import bridge
from creo_mechdog.compact_sections import (
    OPERATION_KEYS,
    PROTECTED_RESULT_KEYS,
    apply_sections,
)
from creo_mechdog.job_projection import compact_operation
from creo_mechdog.operation_results import annotate_native_result
from creo_mechdog.results.limits import (
    LOFT_PRECHECK_COMPACT_KEYS,
    OUTCOME_OPERATION_KEYS,
    ROUND_PRECHECK_COMPACT_KEYS,
)
from creo_mechdog.schema import validate_operations
from tests.unit.golden_support import REPO_ROOT, assert_golden


def _make_manifest(
    *,
    kind: str,
    inputs: list[dict],
    annotated_result: dict,
    readonly: bool = False,
    revision: int = 1,
) -> dict:
    return {
        "job_id": "a" * 32,
        "kind": kind,
        "model_id": "b" * 32,
        "status": "succeeded" if annotated_result.get("success") else "failed",
        "stage": "verified",
        "revision": revision,
        "readonly": readonly,
        "created_at": "2026-12-16T00:00:00+00:00",
        "finished_at": "2026-12-16T00:00:05+00:00",
        "message": annotated_result.get("message", "ok"),
        "operations": inputs,
        "result": copy.deepcopy(annotated_result),
    }


class ResultProjectionGoldenTests(unittest.TestCase):
    def test_golden_extrude_hole_full_and_compact(self) -> None:
        inputs = validate_operations(
            [
                {
                    "op": "sketch",
                    "label": "base_sk",
                    "plane": "XY",
                    "dimensioning": "coordinates",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "rect",
                            "min": [-40.0, -30.0],
                            "max": [40.0, 30.0],
                        }
                    ],
                },
                {
                    "op": "extrude",
                    "label": "base_block",
                    "sketch": "base_sk",
                    "mode": "add",
                    "depth_type": "blind",
                    "depth": 20.0,
                },
                {
                    "op": "hole",
                    "label": "mount_hole",
                    "placement": {
                        "kind": "feature_face",
                        "feature": "base_block",
                        "face": "top",
                    },
                    "reference1": {"kind": "datum_plane", "axis": "x"},
                    "reference2": {"kind": "datum_plane", "axis": "y"},
                    "offset1": 15.0,
                    "offset2": -10.0,
                    "diameter": 10.0,
                    "depth": 12.0,
                },
            ]
        )
        raw_result = {
            "success": True,
            "code": 0,
            "toolkit_code": 0,
            "message": "Native PRT saved, reloaded and verified",
            "part_file": "models/golden/base_block.prt.1",
            "sha256": "c" * 64,
            "saved_file_reloaded_and_verified": True,
            "verify_mode": "final_reload",
            "volume_mm3": 95057.522204,
            "expected_volume_mm3": 95057.522204,
            "extrude_count": 1,
            "hole_count": 1,
            "inspection_source": "saved_reloaded",
            "inspection": {"healthy": True, "has_solid": True, "units": "mm", "features": []},
            "operations": [
                {
                    "op": "sketch",
                    "index": 0,
                    "label": "base_sk",
                    "succeeded": True,
                    "feature_id": 41,
                    "native_section": {
                        "available": True,
                        "closed_contours": 1,
                        "open_ends": 0,
                        "b_spline_entities": 0,
                        "solved_section_area_mm2": 4800.0,
                    },
                },
                {
                    "op": "extrude",
                    "index": 1,
                    "label": "base_block",
                    "succeeded": True,
                    "feature_id": 42,
                    "volume_before_mm3": 0.0,
                    "volume_after_mm3": 96000.0,
                    "material_delta_mm3": 96000.0,
                    "extrude_direction": "positive",
                    "extrude_depth": {
                        "source": "feature_tree",
                        "query_code": 0,
                        "requested_depth_type": "blind",
                        "requested_depth_mm": 20.0,
                        "effective_depth_type": "blind",
                        "effective_depth_mm": 20.0,
                        "defaulted_fields": [],
                    },
                },
                {
                    "op": "hole",
                    "index": 2,
                    "label": "mount_hole",
                    "succeeded": True,
                    "feature_id": 43,
                    "volume_before_mm3": 96000.0,
                    "volume_after_mm3": 95057.522204,
                    "material_delta_mm3": -942.477796,
                    "material_removed_mm3": 942.477796,
                    "cut_interval_mm": {"min": 8.0, "max": 20.0},
                },
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        self.assertAlmostEqual(full_result["operations"][2]["material_removed_mm3"], 942.477796)
        self.assertAlmostEqual(
            compact_summary["result"]["operations"][2]["material_removed_mm3"], 942.477796
        )
        assert_golden(self, "results/extrude_hole_full", full_result)
        assert_golden(self, "results/extrude_hole_compact", compact_summary)

    def test_golden_round_chamfer_dry_run_full_and_compact(self) -> None:
        inputs = validate_operations(
            [
                {
                    "op": "round",
                    "label": "dry_top",
                    "size": 1.0,
                    "dry_run": True,
                    "references": [
                        {
                            "edge": {
                                "kind": "edge_filter",
                                "on_face": {
                                    "kind": "plane",
                                    "normal": [0.0, 0.0, 1.0],
                                    "offset": 20.0,
                                },
                                "exclude_tangent_edges": True,
                            }
                        }
                    ],
                },
                {
                    "op": "chamfer",
                    "label": "dry_chamfer",
                    "size": 0.5,
                    "dry_run": True,
                    "references": [{"edge": {"kind": "edge", "id": 12}}],
                },
            ]
        )
        raw_result = {
            "success": True,
            "code": 0,
            "toolkit_code": 0,
            "message": "Dry-run preview completed without model changes",
            "saved_file_reloaded_and_verified": False,
            "operations": [
                {
                    "op": "round",
                    "index": 0,
                    "label": "dry_top",
                    "succeeded": True,
                    "dry_run": True,
                    "resolved_count": 25,
                    "edge_filter_matches": [
                        {
                            "reference_index": 0,
                            "matched_count": 25,
                            "expected_count": 25,
                            "expected_count_mode": "exact",
                            "excluded_tangent_count": 2,
                            "excluded_coplanar_count": 0,
                            "matched_edge_ids": list(range(101, 126)),
                            "raw_verbose_trace": "drop-in-compact",
                        }
                    ],
                    "degenerate_full_round": {
                        "detected": True,
                        "pair_count": 1,
                        "pairs": [{"edge_a": 101, "edge_b": 102, "wall_width_mm": 2.0}],
                    },
                    "precheck": {
                        "non_tangent_edge_count": 23,
                        "non_tangent_total_length_mm": 120.5,
                        "tangent_edge_ids": [120, 121],
                        "estimated_material_delta_mm3": -12.345,
                        "suggested_expected_material_delta_mm3": {"min": -16.0, "max": -8.5},
                        "half_thickness_warning": True,
                        "half_thickness_warning_source": "adjacent_wall_span",
                        "twin_pair_count": 1,
                        "min_adjacent_wall_width_mm": 2.0,
                        "thin_wall_edge_ids": [101, 102],
                        "half_thickness_note": "Split twin edges across separate features.",
                        "suggested_groups": [
                            {"group": 0, "edge_ids": [101, 103]},
                            {"group": 1, "edge_ids": [102, 104]},
                        ],
                    },
                },
                {
                    "op": "chamfer",
                    "index": 1,
                    "label": "dry_chamfer",
                    "succeeded": True,
                    "dry_run": True,
                    "resolved_count": 1,
                    "resolved_references": [{"kind": "edge", "id": 12}],
                    "precheck": {
                        "non_tangent_edge_count": 1,
                        "non_tangent_total_length_mm": 40.0,
                        "tangent_edge_ids": [],
                        "estimated_material_delta_mm3": -5.0,
                        "half_thickness_warning": False,
                    },
                },
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=True, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(
                kind="generic",
                inputs=inputs,
                annotated_result=full_result,
                readonly=True,
            )
        )
        round_compact = compact_summary["result"]["operations"][0]
        self.assertTrue(round_compact["dry_run"])
        self.assertEqual(round_compact["resolved_count"], 25)
        self.assertEqual(round_compact["edge_filter_matches"][0]["matched_count"], 25)
        self.assertEqual(round_compact["edge_filter_matches"][0]["matched_edge_ids"]["total"], 25)
        self.assertTrue(round_compact["edge_filter_matches"][0]["matched_edge_ids"]["truncated"])
        self.assertEqual(
            len(round_compact["edge_filter_matches"][0]["matched_edge_ids"]["sample"]), 20
        )
        self.assertTrue(round_compact["degenerate_full_round"]["detected"])
        self.assertEqual(round_compact["precheck"]["non_tangent_edge_count"], 23)
        self.assertEqual(round_compact["precheck"]["suggested_groups_count"], 2)
        self.assertEqual(round_compact["precheck"]["suggested_group_sizes"], [2, 2])
        assert_golden(self, "results/round_chamfer_dry_run_full", full_result)
        assert_golden(self, "results/round_chamfer_dry_run_compact", compact_summary)

    def test_golden_b_spline_sketch_area_full_and_compact(self) -> None:
        inputs = validate_operations(
            [
                {
                    "op": "sketch",
                    "label": "cam_sk",
                    "plane": "XY",
                    "dimensioning": "coordinates",
                    "entities": [
                        {
                            "type": "b_spline",
                            "name": "cam_curve",
                            "degree": 3,
                            "through_points": [[0.0, 0.0], [20.0, 15.0], [50.0, 10.0]],
                            "parametrization": "centripetal",
                            "start_tangent": [1.0, 0.0],
                            "end_tangent": [0.0, -1.0],
                        },
                        {
                            "type": "line",
                            "name": "close_right",
                            "start": [50.0, 10.0],
                            "end": [50.0, 0.0],
                        },
                        {
                            "type": "line",
                            "name": "close_bottom",
                            "start": [50.0, 0.0],
                            "end": [0.0, 0.0],
                        },
                    ],
                }
            ]
        )
        raw_result = {
            "success": True,
            "code": 0,
            "toolkit_code": 0,
            "message": "Sketch solved",
            "saved_file_reloaded_and_verified": True,
            "operations": [
                {
                    "op": "sketch",
                    "index": 0,
                    "label": "cam_sk",
                    "succeeded": True,
                    "feature_id": 19,
                    "native_section": {
                        "available": True,
                        "closed_contours": 1,
                        "open_ends": 0,
                        "b_spline_entities": 1,
                        "solved_section_area_mm2": 640.65,
                    },
                }
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        full_agree = full_result["operations"][0]["section_area_agreement"]
        compact_agree = compact_summary["result"]["operations"][0]["section_area_agreement"]
        self.assertEqual(full_agree["status"], "ok")
        self.assertEqual(compact_agree, full_agree)
        assert_golden(self, "results/b_spline_sketch_area_full", full_result)
        assert_golden(self, "results/b_spline_sketch_area_compact", compact_summary)

    def test_golden_sheetmetal_wall_full_and_compact(self) -> None:
        inputs = validate_operations(
            [
                {
                    "op": "sheetmetal_planar_wall",
                    "label": "base_wall",
                    "plane": "XY",
                    "length": 120.0,
                    "width": 80.0,
                    "thickness": 2.0,
                    "direction": "positive",
                }
            ]
        )
        raw_result = {
            "success": True,
            "code": 0,
            "toolkit_code": 0,
            "message": "Sheetmetal planar wall saved, reloaded and verified",
            "part_file": "models/golden/sheetmetal_wall.prt.1",
            "sha256": "d" * 64,
            "saved_file_reloaded_and_verified": True,
            "planar_wall": {
                "sketch": "base_wall_sk",
                "length": 120.0,
                "width": 80.0,
                "thickness": 2.0,
                "direction": "positive",
                "origin": [0.0, 0.0],
                "profile": False,
                "profile_area_mm2": None,
            },
            "volume_mm3": 19200.0,
            "expected_volume_mm3": 19200.0,
            "operations": [
                {
                    "op": "sheetmetal_planar_wall",
                    "index": 0,
                    "label": "base_wall",
                    "succeeded": True,
                    "feature_id": 7,
                    "length": 120.0,
                    "width": 80.0,
                    "thickness": 2.0,
                    "direction": "positive",
                    "volume_mm3": 19200.0,
                }
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        self.assertEqual(compact_summary["result"]["planar_wall"]["thickness"], 2.0)
        assert_golden(self, "results/sheetmetal_wall_full", full_result)
        assert_golden(self, "results/sheetmetal_wall_compact", compact_summary)

    def test_golden_assembly_constraints_full_and_compact(self) -> None:
        src_a = "e" * 32
        inputs = validate_operations(
            [
                {
                    "op": "assemble_component",
                    "label": "comp_a",
                    "source_model_id": src_a,
                    "placement": "constraints",
                    "constraints": [
                        {
                            "type": "mate",
                            "assembly_component": "base_comp",
                            "assembly_reference": {
                                "kind": "geometry_selector",
                                "target": "surface",
                                "points_mm": [[0.0, 0.0, 10.0]],
                                "axis": [0.0, 0.0, 1.0],
                                "tolerance_mm": 0.01,
                            },
                            "component_reference": {
                                "kind": "geometry_selector",
                                "target": "surface",
                                "points_mm": [[0.0, 0.0, 0.0]],
                                "axis": [0.0, 0.0, -1.0],
                                "tolerance_mm": 0.01,
                            },
                        }
                    ],
                },
                {"op": "check_interference", "include_subassemblies": False},
            ]
        )
        raw_result = {
            "success": True,
            "code": 0,
            "toolkit_code": 0,
            "message": "Assembly saved, reloaded and verified",
            "part_file": "models/golden/top_asm.asm.1",
            "sha256": "f" * 64,
            "saved_file_reloaded_and_verified": True,
            "operations": [
                {
                    "op": "assemble_component",
                    "index": 0,
                    "label": "comp_a",
                    "succeeded": True,
                    "feature_id": 15,
                    "constraint_placement": {
                        "status": "solved",
                        "constraint_count": 1,
                        "transform": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 10], [0, 0, 0, 1]],
                    },
                },
                {
                    "op": "check_interference",
                    "index": 1,
                    "label": None,
                    "succeeded": True,
                    "method": "exact",
                    "exact_check_available": True,
                    "pro_fit_code": 0,
                    "has_interference": False,
                    "interference_count": 0,
                    "total_interference_volume_mm3": 0.0,
                },
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        self.assertFalse(compact_summary["result"]["operations"][1]["has_interference"])
        assert_golden(self, "results/assembly_constraints_full", full_result)
        assert_golden(self, "results/assembly_constraints_compact", compact_summary)

    def test_surface_loft_precheck_and_empty_sections_projection(self) -> None:
        loft_op = {
            "op": "surface_loft",
            "index": 0,
            "label": "hull_loft",
            "succeeded": True,
            "precheck": {
                "contract": "loft_mesh/1.0",
                "status": "passed",
                "blocking": False,
                "samples": 32,
                "pairs": [{"section": 0, "guide": 0, "gap_mm": 0.0}],
            },
        }
        projected_loft = compact_operation(loft_op)
        self.assertTrue(set(projected_loft["precheck"]) <= set(LOFT_PRECHECK_COMPACT_KEYS))
        self.assertNotIn("pairs", projected_loft["precheck"])

        summary = {
            "job_id": "a" * 32,
            "status": "succeeded",
            "result": {
                "success": True,
                "code": 0,
                "message": "ok",
                "saved_file_reloaded_and_verified": True,
                "preview": {"path": "p.jpg"},
                "geometry_deviation": {"available": True},
                "operations": [projected_loft],
            },
        }
        projected = apply_sections(summary, [])
        self.assertEqual(projected["sections_applied"], [])
        self.assertEqual(
            projected["omitted_sections"], ["geometry_deviation", "operations", "preview"]
        )
        for key in ("success", "code", "message", "saved_file_reloaded_and_verified"):
            self.assertIn(key, PROTECTED_RESULT_KEYS)
            self.assertIn(key, projected["result"])

    def test_core_diagnostic_field_names_match_producers_and_whitelists(self) -> None:
        native_dir = REPO_ROOT / "native"
        native_sources = "\n".join(
            path.read_text(encoding="utf-8", errors="replace")
            for path in sorted(native_dir.glob("*.cpp"))
        )
        annotations_src = (
            REPO_ROOT / "src" / "creo_mechdog" / "results" / "annotations.py"
        ).read_text(encoding="utf-8")

        for field in ("edge_filter_matches", "degenerate_full_round", "material_removed_mm3"):
            with self.subTest(native_field=field):
                self.assertIn(f'"{field}"', native_sources)
                self.assertIn(field, OUTCOME_OPERATION_KEYS)
                self.assertIn(field, OPERATION_KEYS)

        self.assertIn('"section_area_agreement"', annotations_src)
        self.assertIn("section_area_agreement", OUTCOME_OPERATION_KEYS)
        self.assertIn("section_area_agreement", OPERATION_KEYS)

        self.assertIn("non_tangent_edge_count", ROUND_PRECHECK_COMPACT_KEYS)
        self.assertIn("estimated_material_delta_mm3", ROUND_PRECHECK_COMPACT_KEYS)
        self.assertIn("half_thickness_warning", ROUND_PRECHECK_COMPACT_KEYS)


if __name__ == "__main__":
    unittest.main()
