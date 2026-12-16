"""FEAT-178 + BUG-304 regression tests.

FEAT-178: edge_filter.near_point_mm without an explicit expected_count_mode is
derived as 'closest' instead of being refused; explicit values keep their
exact/at_least semantics and explicit invalid combinations stay refused.

BUG-304: when outline_vs_tessellation.state='mismatch', the model summary
recommends the measured envelope key and flags that native_outline_mm
under-reports cylinder envelopes.
"""

import unittest

from creo_mechdog import geometry_selectors, model_queries, schema


class Feat178NearPointModeDerivationTests(unittest.TestCase):
    base = {"kind": "edge_filter", "curve_type": "line", "length_range_mm": [2.5, 2.6]}

    def test_near_point_without_mode_derives_closest(self):
        normalized = geometry_selectors.validate_edge_filter(
            {**self.base, "expected_count": 2, "near_point_mm": [1.0, 2.0, 3.0]}
        )
        self.assertEqual(normalized["expected_count_mode"], "closest")
        self.assertEqual(normalized["expected_count_mode_source"], "derived_near_point")
        self.assertEqual(normalized["expected_count"], 2)
        self.assertEqual(normalized["near_point_mm"], [1.0, 2.0, 3.0])

    def test_explicit_closest_stays_closest_without_a_source_marker(self):
        normalized = geometry_selectors.validate_edge_filter(
            {
                **self.base,
                "expected_count": 2,
                "expected_count_mode": "closest",
                "near_point_mm": [1.0, 2.0, 3.0],
            }
        )
        self.assertEqual(normalized["expected_count_mode"], "closest")
        self.assertNotIn("expected_count_mode_source", normalized)

    def test_explicit_exact_with_near_point_still_refused(self):
        with self.assertRaisesRegex(
            ValueError, "near_point_mm is only meaningful with expected_count_mode='closest'"
        ):
            geometry_selectors.validate_edge_filter(
                {
                    **self.base,
                    "expected_count": 2,
                    "expected_count_mode": "exact",
                    "near_point_mm": [1.0, 2.0, 3.0],
                }
            )
        with self.assertRaisesRegex(ValueError, "near_point_mm is only meaningful"):
            geometry_selectors.validate_edge_filter(
                {
                    **self.base,
                    "expected_count": 2,
                    "expected_count_mode": "at_least",
                    "near_point_mm": [1.0, 2.0, 3.0],
                }
            )

    def test_without_near_point_the_mode_default_is_unchanged(self):
        exact = geometry_selectors.validate_edge_filter({**self.base, "expected_count": 8})
        self.assertEqual(exact["expected_count_mode"], "exact")
        self.assertNotIn("expected_count_mode_source", exact)

        at_least = geometry_selectors.validate_edge_filter(
            {**self.base, "expected_count": 4, "expected_count_mode": "at_least"}
        )
        self.assertEqual(at_least["expected_count_mode"], "at_least")
        self.assertNotIn("expected_count_mode_source", at_least)

        bare = geometry_selectors.validate_edge_filter(dict(self.base))
        self.assertEqual(bare["expected_count_mode"], "exact")
        self.assertNotIn("expected_count_mode_source", bare)

    def test_derived_closest_still_requires_expected_count(self):
        with self.assertRaisesRegex(ValueError, "derived as 'closest' from near_point_mm") as ctx:
            geometry_selectors.validate_edge_filter({**self.base, "near_point_mm": [1.0, 2.0, 3.0]})
        self.assertIn("requires expected_count", str(ctx.exception))

    def test_explicit_closest_without_expected_count_keeps_the_plain_error(self):
        with self.assertRaisesRegex(ValueError, "requires expected_count") as ctx:
            geometry_selectors.validate_edge_filter(
                {**self.base, "expected_count_mode": "closest", "near_point_mm": [1.0, 2.0, 3.0]}
            )
        self.assertNotIn("derived", str(ctx.exception))

    def test_malformed_near_point_is_still_refused(self):
        with self.assertRaisesRegex(ValueError, "near_point_mm"):
            geometry_selectors.validate_edge_filter(
                {**self.base, "expected_count": 2, "near_point_mm": [1.0, 2.0]}
            )

    def test_derived_filter_is_admitted_by_plan_validation(self):
        ops = schema.validate_operations(
            [
                {
                    "op": "round",
                    "label": "rnd_derived",
                    "radius": 3.81,
                    "references": [
                        {
                            "edge": {
                                "kind": "edge_filter",
                                "curve_type": "line",
                                "length_range_mm": [2.5, 2.6],
                                "expected_count": 2,
                                "near_point_mm": [1.0, 2.0, 3.0],
                            }
                        }
                    ],
                }
            ]
        )
        self.assertEqual(ops[0]["references"][0]["edge"]["kind"], "edge_filter")
        self.assertNotIn("expected_count_mode", ops[0]["references"][0]["edge"])


def cylinder_part_inspection(**overrides):
    """A Ø7 cylinder snapshot where native_outline_mm reads ±3.412 instead of ±3.5."""
    state = {
        "model_type": "part",
        "healthy": True,
        "has_solid": True,
        "bounding_box_source": "solid_face_tessellation",
        "bounding_box_status": "measured",
        "bounding_box_mm": {"min": [-3.5, -3.5, 0.0], "max": [3.5, 3.5, 20.0]},
        "bounding_box_extremes": {
            "x": {
                "min": {"value_mm": -3.5, "point_mm": [-3.5, 0.0, 10.0], "surface_id": 7},
                "max": {"value_mm": 3.5, "point_mm": [3.5, 0.0, 10.0], "surface_id": 7},
            },
        },
        "native_outline_mm": {
            "available": True,
            "query_code": 0,
            "basis": "regeneration_outline",
            "min": [-3.412, -3.412, 0.0],
            "max": [3.412, 3.412, 20.0],
        },
        "outline_vs_tessellation": {
            "state": "mismatch",
            "max_delta_mm": 0.088,
            "tolerance_mm": 0.05,
            "basis": "native_regeneration_outline_minus_tessellated_bounds",
        },
    }
    state.update(overrides)
    return state


class Bug304EnvelopeDegradationTests(unittest.TestCase):
    def test_mismatch_recommends_the_measured_envelope_and_flags_degradation(self):
        summary = model_queries.inspection_summary(cylinder_part_inspection())
        self.assertEqual(summary["recommended_envelope_key"], "bounding_box_extremes")
        self.assertIn("under-reports cylinder envelopes", summary["envelope_basis_note"])
        self.assertIn("mismatch", summary["envelope_basis_note"])

    def test_consistent_carries_no_degradation_hint(self):
        summary = model_queries.inspection_summary(
            cylinder_part_inspection(
                native_outline_mm={
                    "available": True,
                    "query_code": 0,
                    "basis": "regeneration_outline",
                    "min": [-3.5, -3.5, 0.0],
                    "max": [3.5, 3.5, 20.0],
                },
                outline_vs_tessellation={
                    "state": "consistent",
                    "max_delta_mm": 0.004,
                    "tolerance_mm": 0.05,
                    "basis": "native_regeneration_outline_minus_tessellated_bounds",
                },
            )
        )
        self.assertNotIn("recommended_envelope_key", summary)
        self.assertNotIn("under-reports", summary["envelope_basis_note"])
        self.assertNotIn("Degraded", summary["envelope_basis_note"])
        self.assertIn("kernel regeneration outline", summary["envelope_basis_note"])

    def test_mismatch_keeps_the_existing_fields_and_shape(self):
        inspection = cylinder_part_inspection()
        summary = model_queries.inspection_summary(inspection)
        self.assertEqual(summary["primary_envelope_key"], "native_outline_mm")
        self.assertEqual(summary["outline_vs_tessellation"]["state"], "mismatch")
        self.assertEqual(summary["outline_vs_tessellation"]["max_delta_mm"], 0.088)
        self.assertEqual(summary["native_outline_mm"]["basis"], "regeneration_outline")
        self.assertEqual(summary["bounding_box_mm"]["max"], [3.5, 3.5, 20.0])
        self.assertEqual(summary["bounding_box_extremes"]["x"]["min"]["surface_id"], 7)
        self.assertIn("kernel regeneration outline", summary["envelope_basis_note"])

    def test_mismatch_without_extremes_falls_back_to_bounding_box(self):
        summary = model_queries.inspection_summary(
            cylinder_part_inspection(bounding_box_extremes=None)
        )
        self.assertEqual(summary["recommended_envelope_key"], "bounding_box_mm")
        self.assertIn("'bounding_box_mm'", summary["envelope_basis_note"])

    def test_no_comparison_block_adds_no_recommendation(self):
        state = cylinder_part_inspection()
        del state["outline_vs_tessellation"]
        summary = model_queries.inspection_summary(state)
        self.assertNotIn("recommended_envelope_key", summary)
        self.assertNotIn("Degraded", summary["envelope_basis_note"])


if __name__ == "__main__":
    unittest.main()
