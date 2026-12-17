"""BUG-307: response_detail field aliases and the compact duplicate-block dedup.

Repro (2026-12-17 gripper feedback): ① the compact ``result.inspection_summary``
named the centroid ``center_of_gravity`` while ``detail="summary"`` named it
``center_of_gravity_mm``, and ``surfaces[]`` named a cylinder radius ``radius``
while ``surface_filter`` takes ``radius_mm``; ② a split job result published the
identical authoritative summary twice (``result.inspection`` AND
``result.inspection_summary``), pushing a two-op part receipt past 30 KB.
"""

import copy
import json
import unittest

from creo_mechdog import bridge
from creo_mechdog.model_queries import inspection_summary, normalize_summary, section_records

SUMMARY_SOURCE = {
    "inspection_available": True,
    "healthy": True,
    "has_solid": True,
    "units": "mm",
    "center_of_gravity": [1.5, -28.3, 18.9],
    "volume_mm3": 3527.5,
    "counts": {"features": 2, "surfaces": 4, "edges": 8, "bodies": 1},
}

SURFACES = [
    {"id": 147, "type": 36, "radius": 3.0, "area_mm2": 2178.5},
    {"id": 148, "type": 36, "radius": 2.0, "area_mm2": 74.0},
    {"id": 149, "type": 36, "radius_mm": 1.5, "radius": 1.5, "area_mm2": 22.0},
    {"id": 150, "type": 42, "area_mm2": 10.0},
]


class FieldAliasTests(unittest.TestCase):
    def test_inspection_summary_publishes_both_centroid_keys(self):
        summary = inspection_summary({**SUMMARY_SOURCE, "surfaces": []})
        self.assertEqual(summary["center_of_gravity"], [1.5, -28.3, 18.9])
        self.assertEqual(summary["center_of_gravity_mm"], [1.5, -28.3, 18.9])

    def test_normalize_summary_aliases_stored_summaries(self):
        stored = normalize_summary(dict(SUMMARY_SOURCE))
        self.assertEqual(stored["center_of_gravity_mm"], [1.5, -28.3, 18.9])
        self.assertEqual(stored["center_of_gravity"], [1.5, -28.3, 18.9])
        assembly = normalize_summary(
            {"model_type": "assembly", "center_of_gravity": [0.0, 0.0, 1.0]}
        )
        self.assertEqual(assembly["center_of_gravity_mm"], [0.0, 0.0, 1.0])

    def test_surfaces_section_adds_radius_mm_alias(self):
        model = {"model_id": "a" * 32, "inspection": {"surfaces": copy.deepcopy(SURFACES)}}
        records = section_records(model, "surfaces")
        self.assertEqual(records[0]["radius"], 3.0)
        self.assertEqual(records[0]["radius_mm"], 3.0)
        self.assertEqual(records[1]["radius_mm"], 2.0)
        # An existing radius_mm is never overwritten and non-cylinders stay as-is.
        self.assertEqual(records[2]["radius_mm"], 1.5)
        self.assertNotIn("radius_mm", records[3])
        # The stored payload is not rewritten.
        self.assertNotIn("radius_mm", model["inspection"]["surfaces"][0])


class CompactDedupTests(unittest.TestCase):
    def _split_manifest(self):
        return {
            "job_id": "j307",
            "status": "succeeded",
            "result": {
                "success": True,
                "inspection_summary": dict(SUMMARY_SOURCE),
                "operations": [],
            },
        }

    def test_default_compact_keeps_one_summary_block(self):
        compact = bridge.compact_job(self._split_manifest())
        result = compact["result"]
        self.assertIn("inspection_summary", result)
        self.assertNotIn("inspection", result)
        self.assertEqual(result["inspection_summary"]["center_of_gravity_mm"], [1.5, -28.3, 18.9])
        single = len(json.dumps(result["inspection_summary"], ensure_ascii=False))
        duplicated = single * 2
        self.assertLess(len(json.dumps(result, ensure_ascii=False)), duplicated)

    def test_inline_only_result_keeps_the_inspection_block(self):
        manifest = {
            "job_id": "j307i",
            "status": "succeeded",
            "result": {
                "success": True,
                "inspection": {"inspection_available": True, "volume_mm3": 5.0},
                "operations": [],
            },
        }
        result = bridge.compact_job(manifest)["result"]
        self.assertIn("inspection", result)
        self.assertNotIn("inspection_summary", result)

    def test_explicit_sections_still_find_both_block_names(self):
        summary_view = bridge.compact_job(self._split_manifest(), sections=["inspection_summary"])
        self.assertEqual(summary_view["sections_applied"], ["inspection_summary"])
        self.assertIn("inspection_summary", summary_view["result"])
        inspection_view = bridge.compact_job(self._split_manifest(), sections=["inspection"])
        self.assertIn("inspection", inspection_view["result"])

    def test_poll_view_shape_is_unchanged(self):
        poll = bridge.poll_job(self._split_manifest())
        self.assertIn("inspection_summary", poll["result"])
        self.assertNotIn("inspection", poll["result"])


if __name__ == "__main__":
    unittest.main()
