"""Unit tests for v0.98.0 gear-pump TXT-only feedback fixes (BUG-331, FEAT-210, FEAT-211)."""

from __future__ import annotations

import unittest
from pathlib import Path

from creo_mechdog import geometry_selectors, plan_mirror, references, schema
from creo_mechdog.results import limits as result_limits

ROOT = Path(__file__).resolve().parents[2]


class TestBug331InlineStartOffset(unittest.TestCase):
    """BUG-331: inline creo_execute_plan(operations=[...]) must preserve extrude.start_offset."""

    def test_dump_plan_operations_preserves_start_offset(self) -> None:
        raw_ops = [
            {
                "op": "sketch",
                "label": "sk_bolt_shank",
                "plane": "YZ",
                "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "diameter": 6.0}],
            },
            {
                "op": "extrude",
                "label": "ext_bolt_shank",
                "sketch": "sk_bolt_shank",
                "mode": "add",
                "direction": "positive",
                "depth": 20.0,
                "start_offset": 4.15,
            },
        ]
        validated = schema.OPERATIONS.validate_python(raw_ops)
        dumped = schema.dump_plan_operations(validated)
        self.assertEqual(len(dumped), 2)
        self.assertEqual(dumped[1].get("start_offset"), 4.15)

        adapted, receipts = plan_mirror.adapt_start_offset_extrudes(dumped)
        self.assertEqual(len(receipts), 1)
        self.assertEqual(receipts[0]["start_offset_mm"], 4.15)
        by_label = {op["label"]: op for op in adapted}
        derived_label = receipts[0]["derived_sketch"]
        self.assertIn(derived_label, by_label)
        self.assertEqual(by_label[derived_label]["plane"], "YZ")
        self.assertAlmostEqual(by_label[derived_label]["offset"], 4.15, places=9)
        self.assertEqual(by_label["ext_bolt_shank"]["sketch"], derived_label)
        self.assertNotIn("start_offset", by_label["ext_bolt_shank"])

    def test_dump_plan_operations_start_offset_all_principal_and_analytic_planes(self) -> None:
        raw_ops = [
            {
                "op": "sketch",
                "label": "sk_xy",
                "plane": "XY",
                "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "radius": 5.0}],
            },
            {
                "op": "extrude",
                "label": "e_xy",
                "sketch": "sk_xy",
                "depth": 10.0,
                "start_offset": 3.5,
            },
            {
                "op": "sketch",
                "label": "sk_xz",
                "plane": "XZ",
                "entities": [{"type": "circle", "name": "c2", "center": [0, 0], "radius": 5.0}],
            },
            {
                "op": "extrude",
                "label": "e_xz",
                "sketch": "sk_xz",
                "depth": 10.0,
                "start_offset": 2.5,
            },
            {
                "op": "sketch",
                "label": "sk_ana",
                "plane": {
                    "origin": [1.0, 2.0, 3.0],
                    "normal": [0.0, 0.0, 1.0],
                    "u_axis": [1.0, 0.0, 0.0],
                    "v_axis": [0.0, 1.0, 0.0],
                },
                "entities": [{"type": "circle", "name": "c3", "center": [0, 0], "radius": 5.0}],
            },
            {
                "op": "extrude",
                "label": "e_ana",
                "sketch": "sk_ana",
                "depth": 8.0,
                "start_offset": 6.0,
            },
        ]
        validated = schema.OPERATIONS.validate_python(raw_ops)
        dumped = schema.dump_plan_operations(validated)
        adapted, receipts = plan_mirror.adapt_start_offset_extrudes(dumped)
        self.assertEqual(len(receipts), 3)
        by_label = {op["label"]: op for op in adapted}
        self.assertAlmostEqual(by_label[receipts[0]["derived_sketch"]]["offset"], 3.5, places=9)
        # XZ canonical normal is -Y, so +2.5 shift along +normal yields Y = -2.5.
        self.assertAlmostEqual(by_label[receipts[1]["derived_sketch"]]["offset"], -2.5, places=9)
        self.assertEqual(
            by_label[receipts[2]["derived_sketch"]]["plane"]["origin"],
            [1.0, 2.0, 9.0],
        )


class TestFeat210PropagateTangentChain(unittest.TestCase):
    """FEAT-210: edge_filter.propagate_tangent_chain validation, projection, and docs."""

    def test_edge_filter_accepts_propagate_tangent_chain_bool(self) -> None:
        normalized = geometry_selectors.validate_edge_filter(
            {
                "kind": "edge_filter",
                "on_face": {"kind": "plane", "normal": [0, 0, 1], "offset": 41.0},
                "y_range_mm": [-39.0, -35.0],
                "propagate_tangent_chain": True,
            },
            "references[0].edge",
        )
        self.assertTrue(normalized["propagate_tangent_chain"])

    def test_edge_filter_rejects_non_bool_propagate_tangent_chain(self) -> None:
        with self.assertRaisesRegex(ValueError, "propagate_tangent_chain must be a boolean"):
            geometry_selectors.validate_edge_filter(
                {
                    "kind": "edge_filter",
                    "curve_type": "arc",
                    "propagate_tangent_chain": "yes",
                },
                "references[0].edge",
            )

    def test_edge_filter_rejects_propagate_tangent_chain_without_criterion(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires at least one filter criterion"):
            geometry_selectors.validate_edge_filter(
                {"kind": "edge_filter", "propagate_tangent_chain": True},
                "references[0].edge",
            )

    def test_compact_edge_filter_matches_projects_propagation_fields(self) -> None:
        compact = result_limits.compact_edge_filter_matches(
            [
                {
                    "kind": "edge_filter",
                    "scanned_edges": 120,
                    "matched_count": 5,
                    "matched_edge_ids": [10, 11, 12, 13, 14],
                    "propagate_tangent_chain": True,
                    "seed_matched_count": 3,
                    "propagated_edge_count": 2,
                    "propagated_edge_ids": [13, 14],
                }
            ]
        )
        self.assertEqual(len(compact), 1)
        self.assertTrue(compact[0]["propagate_tangent_chain"])
        self.assertEqual(compact[0]["seed_matched_count"], 3)
        self.assertEqual(compact[0]["propagated_edge_count"], 2)
        self.assertEqual(compact[0]["propagated_edge_ids"], [13, 14])

    def test_reference_syntax_documents_propagate_tangent_chain(self) -> None:
        info = references.reference_capabilities()
        self.assertIn("propagate_tangent_chain", info["syntax"]["edge_filter_dihedral"])


class TestFeat211SkillSync(unittest.TestCase):
    """FEAT-211: creo-modeling skill baseline version and analytic plane field names."""

    def test_cut_md_uses_u_axis_and_v_axis(self) -> None:
        text = (ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "cut.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("u_axis=[1,0,0]", text)
        self.assertIn("v_axis=[0,0,-1]", text)
        self.assertNotIn("u=[1,0,0]", text)
        self.assertNotIn("v=[0,0,1]", text)

    def test_skill_md_and_round_md_mention_v098(self) -> None:
        skill_text = (ROOT / ".agents" / "skills" / "creo-modeling" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        round_text = (
            ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "round.md"
        ).read_text(encoding="utf-8")
        self.assertIn("0.98.0", skill_text)
        self.assertIn("propagate_tangent_chain", round_text)
        self.assertIn("open_tangent_chain", round_text)


if __name__ == "__main__":
    unittest.main()
