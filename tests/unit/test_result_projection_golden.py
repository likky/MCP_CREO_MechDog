"""Offline boundary-2 golden contract tests (real native schema -> full/compact)."""

from __future__ import annotations

import copy
import unittest

import bridge
from creo_mechdog import native_planar_wall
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
                    "op": "sketch",
                    "label": "pocket_sk",
                    "plane": "XY",
                    "offset": 20.0,
                    "dimensioning": "coordinates",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "pocket_rect",
                            "min": [-10.0, -10.0],
                            "max": [10.0, 10.0],
                        }
                    ],
                },
                {
                    "op": "extrude",
                    "label": "pocket_cut",
                    "sketch": "pocket_sk",
                    "mode": "cut",
                    "depth_type": "blind",
                    "depth": 5.0,
                    "direction": "negative",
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
            "volume_mm3": 93057.522204,
            "expected_volume_mm3": 93057.522204,
            "extrude_count": 2,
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
                    "op": "sketch",
                    "index": 2,
                    "label": "pocket_sk",
                    "succeeded": True,
                    "feature_id": 43,
                    "native_section": {
                        "available": True,
                        "closed_contours": 1,
                        "open_ends": 0,
                        "b_spline_entities": 0,
                        "solved_section_area_mm2": 400.0,
                    },
                },
                {
                    "op": "extrude",
                    "index": 3,
                    "label": "pocket_cut",
                    "succeeded": True,
                    "feature_id": 44,
                    "volume_before_mm3": 96000.0,
                    "volume_after_mm3": 94000.0,
                    "material_delta_mm3": -2000.0,
                    "material_removed_mm3": 2000.0,
                    "cut_side": "inside",
                    "extrude_direction": "negative",
                    "extrude_depth": {
                        "source": "feature_tree",
                        "query_code": 0,
                        "requested_depth_type": "blind",
                        "requested_depth_mm": 5.0,
                        "effective_depth_type": "blind",
                        "effective_depth_mm": 5.0,
                        "defaulted_fields": [],
                    },
                    "cut_interval_mm": {
                        "available": True,
                        "direction": "negative",
                        "direction_sign": -1,
                        "normal": [0.0, 0.0, 1.0],
                        "axis": [0.0, 0.0, -1.0],
                        "start_offset_mm": 0.0,
                        "end_offset_mm": 5.0,
                        "start_point_mm": [0.0, 0.0, 20.0],
                        "end_point_mm": [0.0, 0.0, 15.0],
                        "effective_depth_mm": 5.0,
                        "effective_depth_type": "blind",
                    },
                },
                {
                    "op": "hole",
                    "index": 4,
                    "label": "mount_hole",
                    "succeeded": True,
                    "feature_id": 45,
                    "volume_before_mm3": 94000.0,
                    "volume_after_mm3": 93057.522204,
                    "material_delta_mm3": -942.477796,
                    "material_removed_mm3": 942.477796,
                    "axes": [
                        {
                            "id": 91,
                            "start": [15.0, -10.0, 20.0],
                            "end": [15.0, -10.0, 8.0],
                        }
                    ],
                    "depth_basis": "blind",
                    "depth_scheme_code": 0,
                    "depth_scheme_query": 0,
                },
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        cut_compact = compact_summary["result"]["operations"][3]
        hole_compact = compact_summary["result"]["operations"][4]
        self.assertEqual(cut_compact["cut_interval_mm"]["effective_depth_mm"], 5.0)
        self.assertAlmostEqual(cut_compact["material_removed_mm3"], 2000.0)
        self.assertAlmostEqual(hole_compact["material_removed_mm3"], 942.477796)
        self.assertEqual(hole_compact["depth_basis"], "blind")
        self.assertNotIn("cut_interval_mm", hole_compact)
        assert_golden(self, "results/extrude_hole_full", full_result)
        assert_golden(self, "results/extrude_hole_compact", compact_summary)

    def test_golden_round_chamfer_dry_run_full_and_compact(self) -> None:
        inputs = validate_operations(
            [
                {
                    "op": "round",
                    "label": "dry_twin_round",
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
                    "op": "round",
                    "label": "dry_thin_wall_round",
                    "size": 1.0,
                    "dry_run": True,
                    "references": [{"edge": {"kind": "edge", "id": 201}}],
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
                    "label": "dry_twin_round",
                    "succeeded": True,
                    "dry_run": True,
                    "resolved_count": 25,
                    "edge_filter_matches": [
                        {
                            "kind": "edge_filter",
                            "scanned_edges": 48,
                            "matched_count": 25,
                            "matched_edge_ids": list(range(101, 126)),
                            "expected_count_mode": "exact",
                            "merge_same_circle": True,
                            "exclude_tangent_edges": True,
                            "dropped_same_circle_ids": [126, 127],
                            "matched_edge_summaries": [
                                {"id": eid, "type": "line", "length_mm": 40.0}
                                for eid in range(101, 126)
                            ],
                        }
                    ],
                    "degenerate_full_round": {
                        "edge_id_1": 101,
                        "edge_id_2": 102,
                        "edge_distance_mm": 2.0,
                        "requested_size_mm": 1.0,
                        "mutually_exclusive": True,
                        "twin_pair_count": 1,
                        "pairs": [{"edge_id_1": 101, "edge_id_2": 102, "edge_distance_mm": 2.0}],
                        "guidance": (
                            "Opposing twin edges on a 2.0 mm wall require radius < 1.0 mm "
                            "or split round features."
                        ),
                    },
                    "precheck": {
                        "tangent_edge_ids": [120, 121],
                        "non_tangent_edge_count": 23,
                        "non_tangent_total_length_mm": 120.5,
                        "estimated_material_delta_mm3": -12.345,
                        "suggested_expected_material_delta_mm3": {
                            "min": -16.66575,
                            "max": -8.02425,
                        },
                        "half_thickness_warning": True,
                        "half_thickness_warning_source": "twin_pairs",
                        "twin_pair_count": 1,
                        "suggested_groups": [
                            {"name": "group_a", "edge_ids": [101, 103]},
                            {"name": "group_b", "edge_ids": [102, 104]},
                        ],
                    },
                },
                {
                    "op": "round",
                    "index": 1,
                    "label": "dry_thin_wall_round",
                    "succeeded": True,
                    "dry_run": True,
                    "resolved_count": 2,
                    "precheck": {
                        "tangent_edge_ids": [],
                        "non_tangent_edge_count": 2,
                        "non_tangent_total_length_mm": 30.0,
                        "estimated_material_delta_mm3": -6.438055,
                        "suggested_expected_material_delta_mm3": {
                            "min": -8.691374,
                            "max": -4.184736,
                        },
                        "half_thickness_warning": True,
                        "half_thickness_warning_source": "adjacent_wall_span",
                        "thin_wall_edge_ids": [201, 202],
                        "min_adjacent_wall_width_mm": 2.0,
                        "half_thickness_note": (
                            "Requested radius is at or above half of an adjacent side-wall width "
                            "(approx_width_mm <= 2*R). Keep opposing sides in separate round "
                            "features or use surface_type='full_round'."
                        ),
                    },
                },
                {
                    "op": "chamfer",
                    "index": 2,
                    "label": "dry_chamfer",
                    "succeeded": True,
                    "dry_run": True,
                    "resolved_count": 1,
                    "resolved_references": [{"kind": "edge", "id": 12}],
                    "precheck": {
                        "tangent_edge_ids": [],
                        "non_tangent_edge_count": 1,
                        "non_tangent_total_length_mm": 40.0,
                        "estimated_material_delta_mm3": -5.0,
                        "suggested_expected_material_delta_mm3": {"min": -6.75, "max": -3.25},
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
        twin_compact = compact_summary["result"]["operations"][0]
        thin_compact = compact_summary["result"]["operations"][1]
        chamfer_compact = compact_summary["result"]["operations"][2]

        self.assertTrue(twin_compact["dry_run"])
        self.assertEqual(twin_compact["resolved_count"], 25)
        match0 = twin_compact["edge_filter_matches"][0]
        self.assertEqual(match0["kind"], "edge_filter")
        self.assertEqual(match0["scanned_edges"], 48)
        self.assertEqual(match0["matched_count"], 25)
        self.assertTrue(match0["merge_same_circle"])
        self.assertTrue(match0["exclude_tangent_edges"])
        self.assertEqual(match0["dropped_same_circle_ids"], [126, 127])
        self.assertNotIn("matched_edge_summaries", match0)
        self.assertEqual(match0["matched_edge_summaries_count"], 25)
        self.assertEqual(match0["matched_edge_ids"]["total"], 25)
        self.assertTrue(match0["matched_edge_ids"]["truncated"])
        self.assertEqual(len(match0["matched_edge_ids"]["sample"]), 20)

        deg = twin_compact["degenerate_full_round"]
        self.assertEqual(deg["edge_id_1"], 101)
        self.assertEqual(deg["edge_id_2"], 102)
        self.assertTrue(deg["mutually_exclusive"])
        self.assertEqual(deg["pairs"][0]["edge_distance_mm"], 2.0)

        self.assertEqual(twin_compact["precheck"]["half_thickness_warning_source"], "twin_pairs")
        self.assertEqual(twin_compact["precheck"]["suggested_groups_count"], 2)
        self.assertEqual(twin_compact["precheck"]["suggested_group_sizes"], [2, 2])

        self.assertEqual(
            thin_compact["precheck"]["half_thickness_warning_source"], "adjacent_wall_span"
        )
        self.assertEqual(thin_compact["precheck"]["thin_wall_edge_ids"], [201, 202])
        self.assertEqual(thin_compact["precheck"]["min_adjacent_wall_width_mm"], 2.0)

        self.assertEqual(chamfer_compact["resolved_references"], [{"kind": "edge", "id": 12}])
        self.assertEqual(chamfer_compact["precheck"]["tangent_edge_count"], 0)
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
        full_op = full_result["operations"][0]
        compact_op = compact_summary["result"]["operations"][0]
        self.assertEqual(full_op["section_area_agreement"]["status"], "ok")
        self.assertEqual(compact_op["section_area_agreement"], full_op["section_area_agreement"])
        self.assertEqual(compact_op["bspline_fit"], full_op["bspline_fit"])
        self.assertEqual(compact_op["bspline_fairness"], full_op["bspline_fairness"])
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
            "volume_mm3": 19200.0,
            "expected_volume_mm3": 19200.0,
            "operations": [
                {
                    "op": "sheetmetal_planar_wall",
                    "index": 0,
                    "label": "base_wall",
                    "succeeded": True,
                    "feature": "base_wall",
                    "feature_id": 7,
                    "sketch": "base_wall_sk",
                    "form": "rectangle",
                    "length": 120.0,
                    "width": 80.0,
                    "thickness": 2.0,
                    "direction": "positive",
                    "origin": [0.0, 0.0],
                    "profile_points": None,
                    "profile_area_mm2": None,
                    "square": False,
                    "dimension_count": 8,
                    "volume_mm3": 19200.0,
                    "frame": {
                        "origin": [0.0, 0.0, 0.0],
                        "u_axis": [1.0, 0.0, 0.0],
                        "v_axis": [0.0, 1.0, 0.0],
                        "normal": [0.0, 0.0, 1.0],
                    },
                    "envelope": {
                        "u": {"min": 0.0, "max": 120.0},
                        "v": {"min": 0.0, "max": 80.0},
                        "n": {"min": 0.0, "max": 2.0},
                    },
                    "bounds_mm": {"min": [0.0, 0.0, 0.0], "max": [120.0, 80.0, 2.0]},
                    "sheetmetal_body": True,
                    "sheetmetal_bodies": 1,
                    "material_bodies": 1,
                    "thickness_source": "parameter",
                    "thickness_measured_mm": 2.0,
                    "thickness_verified": True,
                    "thickness_body_code": 0,
                    "thickness_geometry_span_mm": 2.0,
                    "wall_created_this_job": True,
                    "thickness_validation": {
                        "status": "verified",
                        "source": "api",
                        "value_mm": 2.0,
                        "reason": None,
                        "context": "current_plan",
                    },
                    "body_linked": True,
                }
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        native_planar_wall.annotate_result(full_result)
        self.assertTrue(full_result["planar_wall"]["verified"])
        self.assertEqual(full_result["planar_wall"]["problems"], [])

        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        self.assertTrue(compact_summary["result"]["planar_wall"]["verified"])
        wall_op = compact_summary["result"]["operations"][0]
        self.assertEqual(wall_op["length"], 120.0)
        self.assertEqual(wall_op["width"], 80.0)
        self.assertEqual(wall_op["thickness"], 2.0)
        self.assertEqual(wall_op["direction"], "positive")
        self.assertEqual(wall_op["volume_mm3"], 19200.0)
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
                        "component_id": 15,
                        "phase": "post_save_reload",
                        "scope": "planar",
                        "constraint_count": 1,
                        "placement_matches_constraints": True,
                        "distance_tolerance_mm": 0.01,
                        "angle_tolerance_deg": 0.1,
                        "measured_count": 1,
                        "max_distance_error_mm": 0.0002,
                        "max_angle_error_deg": 0.001,
                        "residuals": [
                            {
                                "index": 0,
                                "type": "mate",
                                "signed_distance_error_mm": 0.0002,
                                "angle_error_deg": 0.001,
                            }
                        ],
                        "transform": [
                            [1.0, 0.0, 0.0, 0.0],
                            [0.0, 1.0, 0.0, 0.0],
                            [0.0, 0.0, 1.0, 10.0],
                            [0.0, 0.0, 0.0, 1.0],
                        ],
                    },
                },
                {
                    "op": "check_interference",
                    "index": 1,
                    "label": None,
                    "succeeded": True,
                    "method": "pro_fit_exact",
                    "exact_check_available": True,
                    "pro_fit_code": 0,
                    "has_interference": False,
                    "interference_count": 0,
                    "total_interference_volume_mm3": 0.0,
                    "interferences": [],
                },
            ],
        }
        full_result = annotate_native_result(
            copy.deepcopy(raw_result), readonly=False, inputs=inputs
        )
        compact_summary = bridge.compact_job(
            _make_manifest(kind="generic", inputs=inputs, annotated_result=full_result)
        )
        cp = compact_summary["result"]["operations"][0]["constraint_placement"]
        self.assertTrue(cp["placement_matches_constraints"])
        self.assertNotIn("status", cp)
        ci = compact_summary["result"]["operations"][1]
        self.assertEqual(ci["method"], "pro_fit_exact")
        self.assertEqual(ci["interferences"], [])
        self.assertFalse(ci["has_interference"])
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

        def _read(rel: str) -> str:
            return (REPO_ROOT / rel).read_text(encoding="utf-8", errors="replace")

        round_h = _read("native/round_per_edge.h")
        for token in (
            '"edge_id_1"',
            '"edge_id_2"',
            '"edge_distance_mm"',
            '"requested_size_mm"',
            '"mutually_exclusive"',
            '"twin_pair_count"',
            '"suggested_groups"',
            '"group_a"',
            '"group_b"',
            '"twin_pairs"',
            '"adjacent_wall_span"',
            '"min_adjacent_wall_width_mm"',
            '"thin_wall_edge_ids"',
        ):
            with self.subTest(file="native/round_per_edge.h", token=token):
                self.assertIn(token, round_h)

        selectors_cpp = (
            _read("native/geometry_selectors.cpp")
            + "\n"
            + _read("native/geometry_selectors_filter.cpp")
        )
        for token in (
            '"edge_filter"',
            '"scanned_edges"',
            '"matched_count"',
            '"matched_edge_ids"',
            '"expected_count_mode"',
            '"merge_same_circle"',
            '"exclude_tangent_edges"',
            '"matched_edge_summaries"',
            '"dropped_same_circle_ids"',
            '"selected_edge_ids"',
        ):
            with self.subTest(file="native/geometry_selectors.cpp", token=token):
                self.assertIn(token, selectors_cpp)

        solid_cpp = (
            _read("native/generic_solid.cpp")
            + "\n"
            + _read("native/generic_redefine_body.cpp")
            + "\n"
            + _read("native/generic_revolve_centerline.cpp")
        )
        for token in (
            '"material_removed_mm3"',
            '"cut_interval_mm"',
            '"start_offset_mm"',
            '"end_offset_mm"',
            '"effective_depth_mm"',
            '"effective_depth_type"',
        ):
            with self.subTest(file="native/generic_solid.cpp", token=token):
                self.assertIn(token, solid_cpp)

        hole_cpp = _read("native/generic_hole.cpp")
        for token in (
            '"material_removed_mm3"',
            '"depth_basis"',
            '"depth_scheme_code"',
            '"depth_scheme_query"',
        ):
            with self.subTest(file="native/generic_hole.cpp", token=token):
                self.assertIn(token, hole_cpp)

        asm_cpp = _read("native/assembly_constraints.cpp")
        for token in (
            '"placement_matches_constraints"',
            '"max_distance_error_mm"',
            '"max_angle_error_deg"',
            '"pro_fit_exact"',
            '"aabb_proxy_only"',
            '"interferences"',
        ):
            with self.subTest(file="native/assembly_constraints.cpp", token=token):
                self.assertIn(token, asm_cpp)

        native_sources = "\n".join(
            path.read_text(encoding="utf-8", errors="replace")
            for path in sorted(native_dir.glob("*.cpp"))
        )
        for field in ("edge_filter_matches", "degenerate_full_round", "material_removed_mm3"):
            with self.subTest(whitelist_field=field):
                self.assertIn(f'"{field}"', native_sources)
                self.assertIn(field, OUTCOME_OPERATION_KEYS)
                self.assertIn(field, OPERATION_KEYS)

        annotations_src = _read("src/creo_mechdog/results/annotations.py")
        for token in (
            '"section_area_agreement"',
            '"analytic_mm2"',
            '"kernel_mm2"',
            '"delta_pct"',
            '"SKETCH_AREA_MISMATCH"',
        ):
            with self.subTest(file="annotations.py", token=token):
                self.assertIn(token, annotations_src)
        self.assertIn("section_area_agreement", OUTCOME_OPERATION_KEYS)
        self.assertIn("section_area_agreement", OPERATION_KEYS)

        self.assertIn("non_tangent_edge_count", ROUND_PRECHECK_COMPACT_KEYS)
        self.assertIn("estimated_material_delta_mm3", ROUND_PRECHECK_COMPACT_KEYS)
        self.assertIn("half_thickness_warning", ROUND_PRECHECK_COMPACT_KEYS)


if __name__ == "__main__":
    unittest.main()
