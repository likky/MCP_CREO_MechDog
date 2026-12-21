"""Offline unit tests for v0.99.0 rover feedback fixes (BUG-332, FEAT-212, FEAT-213, FEAT-214)."""

from __future__ import annotations

import unittest
from pathlib import Path

from pydantic import ValidationError

from creo_mechdog import geometry_selectors, schema
from creo_mechdog.bridge_parts import jobs_view
from creo_mechdog.results import model_summary

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestBug332EdgeFilterAndRound(unittest.TestCase):
    def test_edge_filter_accepts_spline_curve_type(self) -> None:
        normalized = geometry_selectors.validate_edge_filter(
            {
                "kind": "edge_filter",
                "curve_type": "spline",
                "adjacent_surface_types": ["cylinder", "cylinder"],
                "exclude_tangent_edges": True,
                "near_point_mm": [0.0, -9.85, 9.85],
                "expected_count": 1,
                "expected_count_mode": "closest",
                "propagate_tangent_chain": True,
            }
        )
        self.assertEqual(normalized["curve_type"], "spline")
        self.assertEqual(normalized["adjacent_surface_types"], ["cylinder", "cylinder"])
        self.assertTrue(normalized["propagate_tangent_chain"])
        self.assertEqual(normalized["expected_count_mode"], "closest")

    def test_edge_filter_near_point_rules_enforced(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires at least one filter criterion"):
            geometry_selectors.validate_edge_filter(
                {
                    "kind": "edge_filter",
                    "near_point_mm": [0.0, 0.0, 0.0],
                    "expected_count": 1,
                    "expected_count_mode": "closest",
                }
            )
        with self.assertRaisesRegex(
            ValueError, "only meaningful with expected_count_mode='closest'"
        ):
            geometry_selectors.validate_edge_filter(
                {
                    "kind": "edge_filter",
                    "curve_type": "spline",
                    "near_point_mm": [0.0, 0.0, 0.0],
                    "expected_count": 1,
                    "expected_count_mode": "exact",
                }
            )

    def test_round_op_propagate_chain_validated_and_dumped(self) -> None:
        ops = schema.OPERATIONS.validate_python(
            [
                {
                    "op": "round",
                    "label": "rnd_tpipe",
                    "size": 3.0,
                    "propagate": "chain",
                    "references": [{"edge": {"kind": "edge", "id": 91}}],
                }
            ]
        )
        dumped = schema.dump_plan_operations(ops)
        self.assertEqual(dumped[0]["propagate"], "chain")

        with self.assertRaises(ValidationError):
            schema.OPERATIONS.validate_python(
                [
                    {
                        "op": "round",
                        "label": "rnd_bad",
                        "size": 3.0,
                        "propagate": "tangent",
                        "references": [{"edge": {"kind": "edge", "id": 91}}],
                    }
                ]
            )

    def test_native_edge_filter_multiset_and_spline_hooks_present(self) -> None:
        plane_h = (REPO_ROOT / "native" / "edge_filter_plane.h").read_text(encoding="utf-8")
        self.assertIn("edge_match_surface_types_distinct", plane_h)
        chain_h = (REPO_ROOT / "native" / "edge_tangent_chain.h").read_text(encoding="utf-8")
        self.assertIn("ProEdgeXyzdataEval", chain_h)
        self.assertIn("edges_g1_chain_compatible", chain_h)
        filter_cpp = (REPO_ROOT / "native" / "geometry_selectors_filter.cpp").read_text(
            encoding="utf-8"
        )
        self.assertIn("closest_applied_before_propagation", filter_cpp)
        self.assertIn('curve_type == "spline"', filter_cpp)

    def test_round_failure_summary_surfaces_open_tangent_chain(self) -> None:
        # Verify jobs_view forwards open_tangent_chain_detected and missing_tangent_neighbor_ids
        src = (REPO_ROOT / "src" / "creo_mechdog" / "bridge_parts" / "jobs_view.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("open_tangent_chain_detected", src)
        self.assertIn("missing_tangent_neighbor_ids", src)
        self.assertTrue(callable(jobs_view.get_job))


class TestFeat212AssemblyObbBoundingBox(unittest.TestCase):
    def test_inspection_summary_preserves_obb_corners_bbox(self) -> None:
        state = {
            "healthy": True,
            "has_solid": True,
            "model_type": "assembly",
            "bounding_box_mm": {
                "min": [-30.95, -25.65, -5.0],
                "max": [20.35, 25.65, 5.0],
                "size": [51.3, 51.3, 10.0],
            },
            "obb_corners_bounding_box_mm": {
                "min": [-33.13, -27.83, -5.0],
                "max": [22.53, 27.83, 5.0],
                "size": [55.66, 55.66, 10.0],
                "basis": "transformed_component_local_aabb_corners",
            },
            "bounding_box_source": "solid_face_tessellation",
        }
        summary = model_summary.inspection_summary(state)
        self.assertIn("obb_corners_bounding_box_mm", summary)
        self.assertEqual(
            summary["obb_corners_bounding_box_mm"]["basis"],
            "transformed_component_local_aabb_corners",
        )

    def test_native_solid_bounds_computes_obb_corners(self) -> None:
        bounds_h = (REPO_ROOT / "native" / "solid_bounds.h").read_text(encoding="utf-8")
        self.assertIn("obb_corners_bounding_box_mm", bounds_h)
        self.assertIn("transformed_component_local_aabb_corners", bounds_h)


class TestFeat213RecordedConstraintsWithFixedPose(unittest.TestCase):
    def test_assemble_op_fixed_with_constraints_validation(self) -> None:
        sample_constraint = {
            "type": "mate",
            "assembly_component": "base_blk",
            "assembly_reference": {"kind": "surface", "id": 10},
            "component_reference": {"kind": "surface", "id": 20},
        }
        ops = schema.OPERATIONS.validate_python(
            [
                {
                    "op": "assemble_component",
                    "label": "top_blk",
                    "source_model_id": "a" * 32,
                    "placement": "fixed_with_constraints",
                    "translation": [10.0, 20.0, 30.0],
                    "constraints": [sample_constraint],
                }
            ]
        )
        dumped = schema.dump_plan_operations(ops)
        self.assertEqual(dumped[0]["placement"], "fixed_with_constraints")
        self.assertEqual(len(dumped[0]["constraints"]), 1)

        with self.assertRaises(ValidationError):
            schema.OPERATIONS.validate_python(
                [
                    {
                        "op": "assemble_component",
                        "label": "top_blk",
                        "source_model_id": "a" * 32,
                        "placement": "fixed_with_constraints",
                        "constraints": [],
                    }
                ]
            )

    def test_component_constraints_preserve_fixed_pose(self) -> None:
        sample_constraint = {
            "type": "align",
            "assembly_component": "base_blk",
            "assembly_reference": {"kind": "surface", "id": 10},
            "component_reference": {"kind": "surface", "id": 20},
        }
        ops = schema.OPERATIONS.validate_python(
            [
                {
                    "op": "component_constraints",
                    "component": "top_blk",
                    "preserve_fixed_pose": True,
                    "constraints": [sample_constraint],
                }
            ]
        )
        dumped = schema.dump_plan_operations(ops)
        self.assertTrue(dumped[0]["preserve_fixed_pose"])

    def test_native_inactive_constraint_attribute_wired(self) -> None:
        asm_cpp = (REPO_ROOT / "native" / "assembly_constraints.cpp").read_text(encoding="utf-8")
        self.assertIn("PRO_ASM_CONSTR_ATTR_INACTIVE", asm_cpp)
        self.assertIn("fixed_with_constraints", asm_cpp)
        self.assertIn("preserve_fixed_pose", asm_cpp)


class TestFeat214SkillDocsSynced(unittest.TestCase):
    def test_creo_modeling_skill_mentions_new_rules(self) -> None:
        round_md = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "round.md"
        ).read_text(encoding="utf-8")
        self.assertIn("near_point_mm", round_md)
        self.assertIn("expected_count_mode", round_md)
        self.assertIn("BUG-332", round_md)
        asm_md = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "assembly.md"
        ).read_text(encoding="utf-8")
        self.assertIn("obb_corners_bounding_box_mm", asm_md)
        self.assertIn("fixed_with_constraints", asm_md)
        self.assertIn("preserve_fixed_pose", asm_md)


if __name__ == "__main__":
    unittest.main()
