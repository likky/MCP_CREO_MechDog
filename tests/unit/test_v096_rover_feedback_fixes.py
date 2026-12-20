"""Unit tests for v0.96.0 Mars Rover feedback fixes (BUG-328..329, FEAT-205..207)."""

from __future__ import annotations

import math
import unittest
from pathlib import Path

from creo_mechdog.plan_mirror import adapt_feature_mirrors
from creo_mechdog.schema import validate_operations
from creo_mechdog.sketch_primitives import (
    expand_helical_sweep,
    expand_helical_sweep_ops,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def _sample_lug_profile() -> list[dict]:
    return [
        {"type": "line", "name": "l1", "start": [-0.5, -2.5], "end": [2.3, 0.2]},
        {"type": "line", "name": "l2", "start": [2.3, 0.2], "end": [0.5, 2.4]},
        {"type": "line", "name": "l3", "start": [0.5, 2.4], "end": [-2.2, -0.2]},
        {"type": "line", "name": "l4", "start": [-2.2, -0.2], "end": [-0.5, -2.5]},
    ]


class TestV096RoverFeedbackFixes(unittest.TestCase):
    def test_feat206_start_direction_and_receipt_fields(self) -> None:
        # With axis=[0,0,-1] and default u=[1,0,0], v = axis x u = [0,-1,0].
        # Passing start_direction=[-1,1,0] (135 deg in world XY) and start_angle_deg=0
        # pins the start point unambiguously to (-16.970563, +16.970563, 12.5).
        op = {
            "op": "helical_sweep",
            "label": "lug_sd",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "start_direction": [-1.0, 1.0, 0.0],
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "start_angle_deg": 0.0,
            "handedness": "right",
            "points_per_turn": 32,
            "frame_mode": "constant_normal",
            "profile": _sample_lug_profile(),
        }
        expanded = expand_helical_sweep(op)
        swp = [e for e in expanded if e["op"] == "sweep"][0]
        meta = swp["helical_sweep"]
        self.assertIn("local_u_axis", meta)
        self.assertIn("local_v_axis", meta)
        self.assertIn("axis_unit", meta)
        self.assertIn("start_point_mm", meta)
        self.assertIn("end_point_mm", meta)
        self.assertAlmostEqual(meta["start_point_mm"][0], -24.0 * math.sqrt(0.5), places=4)
        self.assertAlmostEqual(meta["start_point_mm"][1], 24.0 * math.sqrt(0.5), places=4)
        self.assertAlmostEqual(meta["start_point_mm"][2], 12.5, places=4)
        # Right-hand rule around -Z rotates CW in world XY: 135 deg -> 90 deg (0, +24, 0)
        self.assertAlmostEqual(meta["end_point_mm"][0], 0.0, places=4)
        self.assertAlmostEqual(meta["end_point_mm"][1], 24.0, places=4)
        self.assertAlmostEqual(meta["end_point_mm"][2], 0.0, places=4)

    def test_feat206_parallel_start_direction_rejected(self) -> None:
        with self.assertRaises(Exception) as ctx:
            validate_operations(
                [
                    {
                        "op": "helical_sweep",
                        "label": "bad_sd",
                        "origin": [0.0, 0.0, 0.0],
                        "axis": [0.0, 0.0, 1.0],
                        "start_direction": [0.0, 0.0, 5.0],
                        "radius": 20.0,
                        "pitch": 50.0,
                        "height": 10.0,
                        "profile": _sample_lug_profile(),
                    }
                ]
            )
        self.assertIn("start_direction", str(ctx.exception))

    def test_feat205_constant_normal_follow_axis_rotates_frames(self) -> None:
        op = {
            "op": "helical_sweep",
            "label": "n11_lug",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "start_direction": [-1.0, 1.0, 0.0],
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "start_angle_deg": 0.0,
            "handedness": "right",
            "points_per_turn": 64,
            "frame_mode": "constant_normal_follow_axis",
            "twist_segments": 6,
            "profile": _sample_lug_profile(),
        }
        expanded = expand_helical_sweep(op)
        sweeps = [e for e in expanded if e["op"] == "sweep"]
        self.assertEqual(len(sweeps), 6)
        # Midpoint twist angles should progress monotonically across the 45 deg sweep
        mids = [s["helical_sweep"]["twist_midpoint_deg"] for s in sweeps]
        self.assertAlmostEqual(mids[0], 3.75, places=3)
        self.assertAlmostEqual(mids[-1], 41.25, places=3)
        self.assertEqual(sweeps[0]["helical_sweep"]["twist_segment_count"], 6)
        self.assertAlmostEqual(
            sweeps[0]["helical_sweep"]["max_angular_deviation_deg"], 3.75, places=3
        )
        # u_axis must rotate around Z between first and last segment
        u0 = sweeps[0]["profile_frame"]["u_axis"]
        u5 = sweeps[-1]["profile_frame"]["u_axis"]
        dot_u = sum(u0[i] * u5[i] for i in range(3))
        angle_deg = math.degrees(math.acos(max(-1.0, min(1.0, dot_u))))
        self.assertAlmostEqual(angle_deg, 37.5, places=2)

    def test_bug328_mirror_axis_pattern_over_helical_sweep_single_segment(self) -> None:
        raw_ops = [
            {
                "op": "datum_axis",
                "label": "z_axis",
                "references": [
                    {"kind": "datum_plane", "axis": "x"},
                    {"kind": "datum_plane", "axis": "y"},
                ],
            },
            {
                "op": "helical_sweep",
                "label": "n11_lug",
                "origin": [0.0, 0.0, 12.5],
                "axis": [0.0, 0.0, -1.0],
                "start_direction": [-1.0, 1.0, 0.0],
                "radius": 24.0,
                "pitch": 100.0,
                "height": 12.5,
                "start_angle_deg": 0.0,
                "handedness": "right",
                "points_per_turn": 32,
                "frame_mode": "constant_normal",
                "profile": _sample_lug_profile(),
            },
            {
                "op": "axis_pattern",
                "label": "n12_pat",
                "leader": "n11_lug",
                "axis": {"kind": "datum_feature", "label": "z_axis"},
                "count": 10,
                "full_circle": True,
            },
            {
                "op": "mirror",
                "label": "n13_mir",
                "plane": {"kind": "datum_plane", "axis": "z"},
                "references": [{"kind": "feature", "label": "n12_pat"}],
            },
        ]
        pre = expand_helical_sweep_ops(raw_ops)
        adapted, adaptations = adapt_feature_mirrors(pre)
        validated = validate_operations(adapted)
        ops_by_kind = [o["op"] for o in validated]
        self.assertNotIn("mirror", ops_by_kind)
        self.assertEqual(ops_by_kind.count("curve_from_points"), 2)
        self.assertEqual(ops_by_kind.count("sweep"), 2)
        self.assertEqual(ops_by_kind.count("axis_pattern"), 2)
        self.assertEqual(len(adaptations), 1)
        self.assertEqual(adaptations[0]["source_op"], "axis_pattern")
        self.assertEqual(adaptations[0]["mirrored_pattern"], "n13_mir")

    def test_bug328_feat205_mirror_axis_pattern_over_follow_axis_multi_segment(self) -> None:
        raw_ops = [
            {
                "op": "datum_axis",
                "label": "z_axis",
                "references": [
                    {"kind": "datum_plane", "axis": "x"},
                    {"kind": "datum_plane", "axis": "y"},
                ],
            },
            {
                "op": "helical_sweep",
                "label": "n11_lug",
                "origin": [0.0, 0.0, 12.5],
                "axis": [0.0, 0.0, -1.0],
                "start_direction": [-1.0, 1.0, 0.0],
                "radius": 24.0,
                "pitch": 100.0,
                "height": 12.5,
                "start_angle_deg": 0.0,
                "handedness": "right",
                "points_per_turn": 48,
                "frame_mode": "constant_normal_follow_axis",
                "twist_segments": 3,
                "profile": _sample_lug_profile(),
            },
            {
                "op": "axis_pattern",
                "label": "n12_pat",
                "leader": "n11_lug",
                "axis": {"kind": "datum_feature", "label": "z_axis"},
                "count": 10,
                "full_circle": True,
            },
            {
                "op": "mirror",
                "label": "n13_mir",
                "plane": {"kind": "datum_plane", "axis": "z"},
                "references": [{"kind": "feature", "label": "n12_pat"}],
            },
        ]
        pre = expand_helical_sweep_ops(raw_ops)
        adapted, adaptations = adapt_feature_mirrors(pre)
        validated = validate_operations(adapted)
        ops_by_kind = [o["op"] for o in validated]
        self.assertNotIn("mirror", ops_by_kind)
        self.assertEqual(ops_by_kind.count("curve_from_points"), 6)
        self.assertEqual(ops_by_kind.count("sweep"), 6)
        self.assertEqual(ops_by_kind.count("axis_pattern"), 6)
        self.assertEqual(len(adaptations), 3)

    def test_bug328_mirror_error_message_lists_expanded_ops(self) -> None:
        raw_ops = [
            {
                "op": "sketch",
                "label": "s1",
                "plane": "XY",
                "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "radius": 5}],
            },
            {
                "op": "extrude",
                "label": "e1",
                "sketch": "s1",
                "depth": 10,
                "mode": "add",
            },
            {
                "op": "shell",
                "label": "sh1",
                "thickness": 1.0,
                "remove_surfaces": [{"kind": "plane", "normal": [0, 0, 1], "offset": 10.0}],
            },
            {
                "op": "mirror",
                "label": "m1",
                "plane": {"kind": "datum_plane", "axis": "x"},
                "references": [{"kind": "feature", "label": "sh1"}],
            },
        ]
        with self.assertRaises(ValueError) as ctx:
            adapt_feature_mirrors(raw_ops)
        msg = str(ctx.exception)
        self.assertIn("helical_sweeps", msg)
        self.assertIn("axis_patterns", msg)

    def test_bug329_native_sweep_orphan_cleanup_present(self) -> None:
        cpp = (REPO_ROOT / "native" / "mirror_draft_sweep.cpp").read_text(encoding="utf-8")
        self.assertIn("BUG-329", cpp)
        self.assertIn("SWEEP_CLEANED_ORPHAN_BODIES", cpp)
        self.assertIn("ProSolidBodyDelete", cpp)

    def test_feat207_skill_docs_updated_for_v096(self) -> None:
        skill = (REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        features = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "features.md"
        ).read_text(encoding="utf-8")
        sweep = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "sweep.md"
        ).read_text(encoding="utf-8")
        self.assertIn("0.96.0", skill)
        self.assertIn("constant_normal_follow_axis", skill)
        self.assertIn("REVOLVE_SKETCH_POINTS_DISTORTED", features)
        self.assertIn("BUG-328", features)
        self.assertIn("start_direction", sweep)
        self.assertIn("constant_normal_follow_axis", sweep)


if __name__ == "__main__":
    unittest.main()
