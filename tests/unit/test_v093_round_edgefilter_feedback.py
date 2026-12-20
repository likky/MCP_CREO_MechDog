"""Regression tests for v0.93.0 gear-pump feedback fixes (BUG-321, BUG-322, FEAT-193, FEAT-194)."""

from __future__ import annotations

import unittest
from pathlib import Path

from creo_mechdog.geometry_selectors import validate_edge_filter
from creo_mechdog.results.limits import compact_edge_filter_matches

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestEdgeFilterConvexityAndStandaloneTangent(unittest.TestCase):
    """FEAT-193: edge_filter.convexity and standalone exclude_tangent/coplanar_edges."""

    def test_convexity_convex_and_concave_accepted(self) -> None:
        out_cvx = validate_edge_filter({"kind": "edge_filter", "convexity": "convex"})
        self.assertEqual(out_cvx["convexity"], "convex")

        out_ccv = validate_edge_filter({"kind": "edge_filter", "convexity": " CONCAVE "})
        self.assertEqual(out_ccv["convexity"], "concave")

    def test_convexity_invalid_rejected(self) -> None:
        for bad in ("tangent", "unknown", "", 123, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_edge_filter({"kind": "edge_filter", "convexity": bad})

    def test_standalone_exclude_tangent_and_coplanar_accepted(self) -> None:
        out_tan = validate_edge_filter(
            {"kind": "edge_filter", "exclude_tangent_edges": True, "expected_count": 8}
        )
        self.assertTrue(out_tan["exclude_tangent_edges"])

        out_cop = validate_edge_filter({"kind": "edge_filter", "exclude_coplanar_edges": True})
        self.assertTrue(out_cop["exclude_coplanar_edges"])

    def test_exclude_tangent_false_alone_still_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_edge_filter({"kind": "edge_filter", "exclude_tangent_edges": False})

    def test_bounded_edge_filter_matches_preserves_convexity(self) -> None:
        rows = [
            {
                "kind": "edge_filter",
                "matched_count": 20,
                "convexity": "convex",
                "exclude_tangent_edges": True,
            }
        ]
        bounded = compact_edge_filter_matches(rows)
        self.assertEqual(bounded[0]["convexity"], "convex")
        self.assertTrue(bounded[0]["exclude_tangent_edges"])


class TestNativeRoundPreviewAndDihedralContracts(unittest.TestCase):
    """BUG-321, BUG-322 & FEAT-193 native header contracts."""

    def test_detect_duplicate_circle_pairs_checks_shared_endpoint(self) -> None:
        text = (REPO_ROOT / "native" / "round_preview.h").read_text(encoding="utf-8")
        start = text.index("inline J detect_duplicate_circle_pairs(")
        end = text.index("inline double conservative_max_feasible_size_mm(")
        body = text[start:end]
        self.assertIn("arcs_share_endpoint", body)
        self.assertIn("ep_tol", body)

    def test_collect_feasibility_warnings_checks_arc_radius_pole(self) -> None:
        text = (REPO_ROOT / "native" / "round_preview.h").read_text(encoding="utf-8")
        self.assertIn("arc_radius_mm", text)
        self.assertIn("round_size_reaches_arc_radius", text)

    def test_edge_dihedral_header_exposes_convexity_filter(self) -> None:
        text = (REPO_ROOT / "native" / "edge_dihedral.h").read_text(encoding="utf-8")
        self.assertIn("edge_filter_needs_dihedral", text)
        self.assertIn("edge_passes_dihedral_filter", text)
        self.assertIn('"convex"', text)
        self.assertIn('"concave"', text)


class TestCreoModelingSkillV093Updates(unittest.TestCase):
    """FEAT-194: creo-modeling skill updates for v0.93.0."""

    def test_skill_docs_cover_v093_feedback(self) -> None:
        skill_dir = REPO_ROOT / ".agents" / "skills" / "creo-modeling"
        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("0.93.0", skill_md)
        self.assertIn("BUG-321", skill_md)
        self.assertIn("FEAT-193", skill_md)

        visual_md = (skill_dir / "references" / "visual_check.md").read_text(encoding="utf-8")
        self.assertIn('"op": "check_interference"', visual_md)

        features_md = (skill_dir / "references" / "features.md").read_text(encoding="utf-8")
        self.assertIn("start_mm", features_md)
        self.assertIn("end_mm", features_md)

        round_md = (skill_dir / "references" / "round.md").read_text(encoding="utf-8")
        self.assertIn("round_size_reaches_arc_radius", round_md)
        self.assertIn('convexity: "convex" | "concave"', round_md)


if __name__ == "__main__":
    unittest.main()
