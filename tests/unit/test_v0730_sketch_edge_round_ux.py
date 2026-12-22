"""Unit tests for v0.73.0 (FEAT-161 / BUG-283):

- P1-1: Arc.arc_policy="minor"/"major" + [self_intersecting] major-arc (>180 deg) attribution
- P1-2: edge_filter.on_face {kind:"plane", normal, offset, tolerance_mm?}
- P1-3 / P2-1: references.py edge_filter real keys & geometry_selector (no circular_edge/edge_types)
- P2-2: endpoint_policy="weld" conservative default max_endpoint_move_mm=0.01
- P2-4: detail="full" page-1 pinned operations_summary when paginated
- P2-5: b_spline.through_points parametrization="uniform" + US spelling "parameterization" alias
- P2-6: AssemblyPose rotation_matrix docs align with rotation_input="orthonormalize"
"""

from __future__ import annotations

import json
import unittest

from creo_mechdog import geometry_selectors, job_pages, profile_diagnostics, references, schema
from creo_mechdog.schemas.entities import Arc, BSpline
from creo_mechdog.schemas.transform import AssemblyPose


class TestArcPolicyAndMajorArcDiagnostics(unittest.TestCase):
    def test_arc_policy_minor_picks_shortest_sweep_for_start_end(self) -> None:
        # Center (0,0), start (10,0) [0 deg], end (0,-10) [-90 deg].
        # CCW sweep is 270 deg; CW sweep is 90 deg. arc_policy='minor' must pick dir=-1.
        arc = Arc(
            type="arc",
            name="a_minor",
            center=[0.0, 0.0],
            start=[10.0, 0.0],
            end=[0.0, -10.0],
            arc_policy="minor",
        )
        self.assertEqual(arc.dir, -1)

    def test_arc_policy_minor_rejects_180_deg_ambiguous(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            Arc(
                type="arc",
                name="a_semi",
                center=[0.0, 0.0],
                start=[10.0, 0.0],
                end=[-10.0, 0.0],
                arc_policy="minor",
            )
        self.assertIn("180", str(ctx.exception))

    def test_arc_policy_minor_rejects_major_three_points(self) -> None:
        # Three points spanning 270 deg around (0,0)
        with self.assertRaises(ValueError) as ctx:
            Arc(
                type="arc",
                name="a_3pt_major",
                three_points=[[10.0, 0.0], [-10.0, 0.0], [0.0, -10.0]],
                arc_policy="minor",
            )
        self.assertIn("arc_policy='minor'", str(ctx.exception))

    def test_self_intersecting_names_major_arc_sweep(self) -> None:
        # Closed 4-curve contour where a_bad accidentally sweeps 270 deg instead of 90 deg,
        # crossing non-adjacent segment l2 at x=-5, y=+sqrt(75).
        entities = [
            {
                "type": "arc",
                "name": "a_bad",
                "center": [0.0, 0.0],
                "radius": 10.0,
                "start_angle": 0.0,
                "end_angle": -90.0,
                "dir": 1,  # 270 deg major arc!
            },
            {"type": "line", "name": "l1", "start": [0.0, -10.0], "end": [-5.0, -10.0]},
            {"type": "line", "name": "l2", "start": [-5.0, -10.0], "end": [-5.0, 15.0]},
            {"type": "line", "name": "l3", "start": [-5.0, 15.0], "end": [10.0, 0.0]},
        ]
        with self.assertRaises(ValueError) as ctx:
            profile_diagnostics.validate_solid_profile(entities)
        msg = str(ctx.exception)
        self.assertIn("self_intersecting", msg)
        self.assertIn("Major-arc hint", msg)
        self.assertIn("a_bad", msg)
        self.assertIn("270.0 deg", msg)


class TestEdgeFilterOnFacePlaneAndDocs(unittest.TestCase):
    def test_on_face_plane_normalized_unit_normal(self) -> None:
        ef = geometry_selectors.validate_edge_filter(
            {
                "kind": "edge_filter",
                "on_face": {"kind": "plane", "normal": [0.0, 2.0, 0.0], "offset": -0.5},
                "exclude_tangent_edges": True,
            }
        )
        self.assertEqual(ef["on_face"]["kind"], "plane")
        self.assertAlmostEqual(ef["on_face"]["normal"][1], 1.0)
        self.assertAlmostEqual(ef["on_face"]["offset"], -0.5)

    def test_on_face_plane_rejects_zero_normal(self) -> None:
        with self.assertRaises(ValueError):
            geometry_selectors.validate_edge_filter(
                {
                    "kind": "edge_filter",
                    "on_face": {"kind": "plane", "normal": [0.0, 0.0, 0.0], "offset": 0.0},
                }
            )

    def test_references_docs_no_stale_edge_types_or_circular_edge(self) -> None:
        doc = references.reference_capabilities()
        round_doc = doc["by_tool"]["creo_round"]
        dumped = json.dumps(round_doc)
        self.assertNotIn("edge_types", dumped)
        self.assertNotIn("min_length_mm", dumped)
        self.assertNotIn("circular_edge", dumped)
        self.assertIn("geometry_selector", dumped)
        self.assertIn("length_range_mm", dumped)
        self.assertIn("on_face", dumped)


class TestBSplineUniformAndAlias(unittest.TestCase):
    def test_bspline_uniform_and_us_spelling_alias(self) -> None:
        pts = [[0.0, 0.0], [1.0, 2.0], [5.0, 2.5], [10.0, 0.0], [12.0, -1.0]]
        b_uk = BSpline(
            type="b_spline",
            name="bs_uk",
            through_points=pts,
            parametrization="uniform",
        )
        b_us = BSpline.model_validate(
            {
                "type": "b_spline",
                "name": "bs_us",
                "through_points": pts,
                "parameterization": "uniform",
            }
        )
        self.assertEqual(b_uk.control_points, b_us.control_points)
        self.assertEqual(b_uk.knots, b_us.knots)
        # Uniform knots differ from centripetal for non-uniform chord spacing
        b_cent = BSpline(
            type="b_spline",
            name="bs_cent",
            through_points=pts,
            parametrization="centripetal",
        )
        self.assertNotEqual(b_uk.knots, b_cent.knots)


class TestWeldDefaultAndRotationDocs(unittest.TestCase):
    def test_weld_default_in_validate_operations(self) -> None:
        ops = schema.validate_operations(
            [
                {
                    "op": "sketch",
                    "label": "sk_w",
                    "plane": "XY",
                    "endpoint_policy": "weld",
                    "entities": [
                        {"type": "line", "name": "l1", "start": [0, 0], "end": [10, 0]},
                        {"type": "line", "name": "l2", "start": [10, 0], "end": [10, 10]},
                        {"type": "line", "name": "l3", "start": [10, 10], "end": [0, 10]},
                        {"type": "line", "name": "l4", "start": [0, 10], "end": [0, 0]},
                    ],
                }
            ]
        )
        self.assertEqual(ops[0]["endpoint_policy"], "weld")

    def test_rotation_matrix_docs_mention_orthonormalize(self) -> None:
        desc = AssemblyPose.model_fields["rotation_matrix"].description
        self.assertIn("rotation_input='orthonormalize'", desc)
        self.assertIn("rotation_input='as_given'", desc)


class TestFullDetailPageOneOperationsSummary(unittest.TestCase):
    def test_paginated_full_response_pins_operations_summary_on_page_1(self) -> None:
        # Build a synthetic manifest larger than job_pages.INLINE_WHOLE_BUDGET so
        # detail='full' paginates instead of returning the whole view inline.
        big_payload = "x" * 25000
        manifest = {
            "job_id": "job_test_p24",
            "status": "succeeded",
            "model_id": "mdl_test",
            "revision": 2,
            "operations": [
                {"op": "sketch", "label": "sk1", "pad": big_payload},
                {"op": "extrude", "label": "ext1", "pad": big_payload},
                {"op": "round", "label": "rnd1", "pad": big_payload},
            ],
            "result": {
                "operations": [
                    {
                        "op": "sketch",
                        "label": "sk1",
                        "execution_status": "succeeded",
                        "effect_status": "applied",
                    },
                    {
                        "op": "extrude",
                        "label": "ext1",
                        "execution_status": "succeeded",
                        "effect_status": "applied",
                        "material_delta_mm3": 1000.0,
                    },
                    {
                        "op": "round",
                        "label": "rnd1",
                        "execution_status": "succeeded",
                        "effect_status": "applied",
                        "material_delta_mm3": -12.44,
                        "per_edge": [
                            {"edge_id": 1, "status": "succeeded"},
                            {"edge_id": 2, "status": "failed"},
                        ],
                    },
                ]
            },
        }
        page1 = job_pages.job_page(manifest)
        self.assertFalse(page1["complete"])
        self.assertIn("operations_summary", page1)
        summary = page1["operations_summary"]
        self.assertEqual(len(summary), 3)
        self.assertEqual(summary[1]["label"], "ext1")
        self.assertAlmostEqual(summary[1]["material_delta_mm3"], 1000.0)
        self.assertEqual(summary[2]["per_edge_counts"]["succeeded"], 1)
        self.assertEqual(summary[2]["per_edge_counts"]["failed"], 1)


if __name__ == "__main__":
    unittest.main()
