"""Regression unit tests for BUG-291 and FEAT-168 (loft preflight self-intersection & YZ/XZ planes)."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from creo_mechdog import generic_bridge

REPO_ROOT = Path(__file__).resolve().parents[2]


def _rect_section(label: str, plane: str, offset: float, half: float = 10.0) -> dict:
    return {
        "op": "sketch",
        "label": label,
        "plane": plane,
        "offset": offset,
        "entities": [
            {"type": "rectangle", "name": "r1", "min": [-half, -half], "max": [half, half]},
        ],
    }


def _bowtie_section(label: str, plane: str = "XY", offset: float = 0.0) -> dict:
    """Self-intersecting closed loop (bowtie) that triggers SKETCH_SELF_INTERSECTION."""
    return {
        "op": "sketch",
        "label": label,
        "plane": plane,
        "offset": offset,
        "entities": [
            {"type": "line", "name": "e1", "start": [0.0, 0.0], "end": [20.0, 20.0]},
            {"type": "line", "name": "e2", "start": [20.0, 20.0], "end": [20.0, 0.0]},
            {"type": "line", "name": "e3", "start": [20.0, 0.0], "end": [0.0, 20.0]},
            {"type": "line", "name": "e4", "start": [0.0, 20.0], "end": [0.0, 0.0]},
        ],
    }


class TestBug291Feat168(unittest.TestCase):
    def test_self_intersecting_loft_section_rejected_at_admission(self) -> None:
        sections = [
            _bowtie_section("bulwark_lo", "XY", 0.0),
            _rect_section("bulwark_hi", "XY", 100.0, 10.0),
        ]
        with patch.object(generic_bridge, "submit") as mock_submit:
            with self.assertRaises(ValueError) as ctx:
                generic_bridge.new_loft_part(
                    seed_file=None,
                    seed_feature_id=None,
                    sections=sections,
                    label="loft_u",
                    model_name="u_test",
                )
            mock_submit.assert_not_called()
        msg = str(ctx.exception)
        self.assertIn("bulwark_lo", msg)
        self.assertIn("SKETCH_SELF_INTERSECTION", msg)
        self.assertIn("suggested_fix", msg)
        self.assertIn("single-side", msg)

    def test_yz_and_xz_parallel_sections_pass_preflight_and_bind_section_plane(self) -> None:
        for plane in ("YZ", "XZ", "XY"):
            sections = [
                _rect_section("s0", plane, 0.0, 10.0),
                _rect_section("s1", plane, 100.0, 5.0),
            ]
            captured: dict = {}

            def _fake_submit(ops, **kwargs):
                captured["ops"] = ops
                captured["loft_seed"] = kwargs.get("loft_seed")
                return {"job_id": "fake-job", "status": "queued"}

            with patch.object(generic_bridge, "submit", side_effect=_fake_submit):
                res = generic_bridge.new_loft_part(
                    seed_file=None,
                    seed_feature_id=None,
                    sections=sections,
                    label="loft_plane",
                    model_name=f"test_{plane.lower()}",
                )
            self.assertEqual(res["job_id"], "fake-job")
            self.assertEqual(captured["loft_seed"]["section_plane"], plane)

    def test_mixed_planes_or_non_increasing_offsets_rejected(self) -> None:
        mixed = [
            _rect_section("s0", "XY", 0.0, 10.0),
            _rect_section("s1", "YZ", 100.0, 5.0),
        ]
        with self.assertRaises(ValueError) as ctx1:
            generic_bridge.new_loft_part(None, None, mixed)
        self.assertIn("same principal plane", str(ctx1.exception))

        non_inc = [
            _rect_section("s0", "YZ", 100.0, 10.0),
            _rect_section("s1", "YZ", 50.0, 5.0),
        ]
        with self.assertRaises(ValueError) as ctx2:
            generic_bridge.new_loft_part(None, None, non_inc)
        self.assertIn("strictly increasing offsets", str(ctx2.exception))

    def test_skill_docs_reflect_yz_xz_loft_and_self_intersection_guard(self) -> None:
        sweep_md = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "sweep.md"
        ).read_text(encoding="utf-8")
        self.assertIn("FEAT-168", sweep_md)
        self.assertIn("YZ", sweep_md)
        self.assertIn("XZ", sweep_md)
        self.assertIn("BUG-291", sweep_md)
        self.assertIn("SKETCH_SELF_INTERSECTION", sweep_md)

        skill_md = (REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("YZ", skill_md)
        self.assertIn("XZ", skill_md)
        self.assertIn("effective_zoom", skill_md)
        self.assertIn("aspect_crop_applied", skill_md)

    def test_preview_header_exposes_top_level_effective_zoom_and_aspect_crop(self) -> None:
        preview_h = (REPO_ROOT / "native" / "preview.h").read_text(encoding="utf-8")
        self.assertIn("preview_center_crop_jpeg", preview_h)
        self.assertIn('"effective_zoom"', preview_h)
        self.assertIn('"aspect_crop_applied"', preview_h)


if __name__ == "__main__":
    unittest.main()
