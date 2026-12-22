"""Unit regressions for v0.100.0 quadcopter drone modeling feedback fixes.

Covers BUG-333, BUG-334, BUG-335, FEAT-215, and FEAT-216.
"""

from __future__ import annotations

import asyncio
import unittest
from pathlib import Path

from creo_mechdog import session_erase
from creo_mechdog.results.limits import compact_edge_filter_matches, compact_precheck
from creo_mechdog.schema import validate_operations
from creo_mechdog.server import creo_capabilities

ROOT = Path(__file__).resolve().parents[2]


class TestV0100DroneFeedback(unittest.TestCase):
    def test_bug333_round_concave_overlap_and_postcheck_sources(self) -> None:
        round_per_edge = (ROOT / "native" / "round_per_edge.h").read_text(encoding="utf-8")
        generic_round = (ROOT / "native" / "generic_round.cpp").read_text(encoding="utf-8")
        generic_solid = (ROOT / "native" / "generic_solid.cpp").read_text(encoding="utf-8")
        cut_diag = (ROOT / "native" / "cut_diagnostics.h").read_text(encoding="utf-8")
        stl_io = (ROOT / "native" / "stl_export_io.h").read_text(encoding="utf-8")

        self.assertIn("detect_concave_fillet_overlap_risks", round_per_edge)
        self.assertIn("concave_fillet_overlap_risk", round_per_edge)
        self.assertIn("concave_overlap_risk", round_per_edge)
        self.assertIn("degenerate_round_geometry", generic_round)
        self.assertIn("Solid geometry degeneracy before cut", generic_solid)
        self.assertIn("Solid geometry degeneracy after cut", generic_solid)
        self.assertIn("possible_geometry_degeneracy", cut_diag)
        self.assertIn("open_boundary_edges=", stl_io)
        self.assertIn("anchor_mm=", stl_io)

        projected = compact_precheck(
            {
                "non_tangent_edge_count": 4,
                "half_thickness_warning": True,
                "concave_overlap_risk": True,
            },
            op="round",
        )
        self.assertTrue(projected.get("concave_overlap_risk"))

    def test_bug334_body_pattern_snapshot_group_and_native_guard(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "body_pattern",
                    "label": "bp_disc",
                    "body_id": 292,
                    "mode": "circular",
                    "count": 4,
                    "axis": "Y",
                    "increment_deg": 90.0,
                }
            ]
        )
        self.assertEqual(len(ops), 3)
        self.assertTrue(all(o.get("surface_snapshot_group") == "bp_disc" for o in ops))

        placement_cpp = (ROOT / "native" / "placement.cpp").read_text(encoding="utf-8")
        self.assertIn("body_pattern_surface_snapshots", placement_cpp)
        self.assertIn("surface_snapshot_group", placement_cpp)
        self.assertIn("feature-level axis_pattern or linear_pattern", placement_cpp)

    def test_bug335_degenerate_full_round_tolerance_and_guidance(self) -> None:
        round_per_edge = (ROOT / "native" / "round_per_edge.h").read_text(encoding="utf-8")
        self.assertIn("gap <= 0.005", round_per_edge)
        self.assertIn("For equal-radius opposing twin edges on an open end face", round_per_edge)

    def test_feat215_edge_filter_receipt_and_error_examples(self) -> None:
        projected = compact_edge_filter_matches(
            [
                {
                    "kind": "edge_filter",
                    "matched_count": 4,
                    "tolerance_mm": 0.05,
                    "effective_length_window_mm": [10.82, 10.97],
                    "matched_length_range_mm": [10.836, 10.91],
                    "propagate_tangent_chain": True,
                    "seed_matched_count": 2,
                    "propagated_edge_count": 2,
                }
            ]
        )
        self.assertEqual(len(projected), 1)
        self.assertEqual(projected[0]["tolerance_mm"], 0.05)
        self.assertEqual(projected[0]["effective_length_window_mm"], [10.82, 10.97])
        self.assertEqual(projected[0]["matched_length_range_mm"], [10.836, 10.91])

        with self.assertRaises(ValueError) as ctx:
            session_erase._validate_targets([])
        self.assertIn('{"name": "part_name", "model_type": "part"}', str(ctx.exception))

        fs_py = (ROOT / "src" / "creo_mechdog" / "feature_state.py").read_text(encoding="utf-8")
        fs_cpp = (ROOT / "native" / "feature_state.cpp").read_text(encoding="utf-8")
        self.assertIn("copy suggested_targets directly as", fs_py)
        self.assertIn("copy suggested_targets directly", fs_cpp)

    def test_feat215_capabilities_keyword_pagination_and_exact_op_first(self) -> None:
        page1 = asyncio.run(creo_capabilities(keyword="round", limit=1))
        self.assertIn("matching_operations", page1)
        op_keys = list(page1["matching_operations"].keys())
        self.assertEqual(op_keys, ["round"])
        self.assertIn("pagination", page1)
        self.assertEqual(page1["pagination"]["offset"], 0)
        self.assertEqual(page1["pagination"]["limit"], 1)
        self.assertIsNotNone(page1["pagination"]["next_cursor"])

        page2 = asyncio.run(
            creo_capabilities(
                keyword="round",
                limit=1,
                cursor=page1["pagination"]["next_cursor"],
            )
        )
        self.assertEqual(page2["pagination"]["offset"], 1)
        self.assertNotEqual(list(page2["matching_operations"].keys()), ["round"])

    def test_feat216_creo_modeling_skill_synced(self) -> None:
        skill = (ROOT / ".agents" / "skills" / "creo-modeling" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        round_ref = (
            ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "round.md"
        ).read_text(encoding="utf-8")
        asm_ref = (
            ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "assembly.md"
        ).read_text(encoding="utf-8")
        vis_ref = (
            ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "visual_check.md"
        ).read_text(encoding="utf-8")

        self.assertIn("0.100.0", skill)
        self.assertIn("concave_fillet_overlap_risk", round_ref)
        self.assertIn("matched_length_range_mm", round_ref)
        self.assertIn("p_parent = p_local * M + T", asm_ref)
        self.assertIn("component_bounds", vis_ref)
        self.assertIn("BUG-334", vis_ref)


if __name__ == "__main__":
    unittest.main()
