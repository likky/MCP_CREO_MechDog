"""Unit tests for BUG-330, FEAT-208, FEAT-209 (helical_sweep seam overlap & frame receipts, capability hints, skill docs)."""

from __future__ import annotations

import asyncio
import math
import unittest
from pathlib import Path

from creo_mechdog.plan_mirror import adapt_feature_mirrors
from creo_mechdog.schema import validate_operations
from creo_mechdog.server import creo_capabilities
from creo_mechdog.sketch_primitives import (
    expand_helical_sweep,
    expand_helical_sweep_ops,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def _local_lug_profile() -> list[dict]:
    return [
        {
            "type": "line",
            "name": "l1",
            "start": [-1.487298, -2.194793],
            "end": [-1.487298, 1.805207],
        },
        {"type": "line", "name": "l2", "start": [-1.487298, 1.805207], "end": [1.487298, 1.966890]},
        {"type": "line", "name": "l3", "start": [1.487298, 1.966890], "end": [1.487298, -1.629694]},
        {
            "type": "line",
            "name": "l4",
            "start": [1.487298, -1.629694],
            "end": [-1.487298, -2.194793],
        },
    ]


class TestBug330Feat208HelicalFrameAndDocs(unittest.TestCase):
    def test_bug330_follow_axis_internal_seam_overlap_and_exact_caps(self) -> None:
        u = [-math.sqrt(0.5), math.sqrt(0.5), 0.0]
        v = [math.sqrt(0.5), math.sqrt(0.5), 0.0]
        op = {
            "op": "helical_sweep",
            "label": "hs_tread",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "start_direction": u,
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "start_angle_deg": 0.0,
            "handedness": "right",
            "frame_mode": "constant_normal_follow_axis",
            "twist_segments": 6,
            "profile_frame": {"u_axis": u, "v_axis": v},
            "profile": _local_lug_profile(),
        }
        expanded = expand_helical_sweep(op)
        sweeps = [e for e in expanded if e["op"] == "sweep"]
        curves = [e for e in expanded if e["op"] == "curve_from_points"]
        self.assertEqual(len(sweeps), 6)
        self.assertEqual(len(curves), 6)

        # First start and final end must remain exact (no overshoot outside [0.0, 12.5])
        self.assertAlmostEqual(curves[0]["points"][0][2], 12.5, places=6)
        self.assertAlmostEqual(curves[-1]["points"][-1][2], 0.0, places=6)

        # Internal chunks (c > 0) must overlap the previous chunk slightly to prevent coplanar seams
        self.assertNotIn("segment_overlap_mm", sweeps[0]["helical_sweep"])
        for c in range(1, 6):
            meta = sweeps[c]["helical_sweep"]
            self.assertIn("segment_overlap_mm", meta)
            self.assertGreater(meta["segment_overlap_mm"], 0.0)
            self.assertLessEqual(meta["segment_overlap_mm"], 0.02 + 1e-9)
            prev_end_z = curves[c - 1]["points"][-1][2]
            curr_start_z = curves[c]["points"][0][2]
            # Along -Z axis, overlapping backward means curr_start_z > prev_end_z
            self.assertGreater(curr_start_z, prev_end_z)
            self.assertAlmostEqual(curr_start_z - prev_end_z, meta["segment_overlap_mm"], places=5)

        # Profile frame receipts must clearly report explicit base
        for swp in sweeps:
            meta = swp["helical_sweep"]
            self.assertEqual(meta["profile_frame_source"], "explicit")
            self.assertAlmostEqual(meta["profile_frame_base_u_axis"][0], -0.707107, places=5)
            self.assertAlmostEqual(meta["profile_frame_base_v_axis"][0], 0.707107, places=5)

    def test_bug330_follow_axis_default_world_xy_and_non_z_local_uv_receipts(self) -> None:
        op_z = {
            "op": "helical_sweep",
            "label": "hs_z",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "start_direction": [-1.0, 1.0, 0.0],
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "frame_mode": "constant_normal_follow_axis",
            "twist_segments": 4,
            "profile": _local_lug_profile(),
        }
        swp_z = [e for e in expand_helical_sweep(op_z) if e["op"] == "sweep"][0]
        self.assertEqual(swp_z["helical_sweep"]["profile_frame_source"], "world_xy_default")
        self.assertEqual(swp_z["helical_sweep"]["profile_frame_base_u_axis"], [1.0, 0.0, 0.0])
        self.assertEqual(swp_z["helical_sweep"]["profile_frame_base_v_axis"], [0.0, 1.0, 0.0])

        op_x = {
            "op": "helical_sweep",
            "label": "hs_x",
            "origin": [0.0, 0.0, 0.0],
            "axis": [1.0, 0.0, 0.0],
            "radius": 20.0,
            "pitch": 80.0,
            "height": 10.0,
            "frame_mode": "constant_normal",
            "profile": _local_lug_profile(),
        }
        swp_x = [e for e in expand_helical_sweep(op_x) if e["op"] == "sweep"][0]
        self.assertEqual(swp_x["helical_sweep"]["profile_frame_source"], "local_uv_default")

    def test_bug330_surface_mode_follow_axis_has_no_overlap(self) -> None:
        op = {
            "op": "helical_sweep",
            "label": "hs_srf",
            "origin": [0.0, 0.0, 12.5],
            "axis": [0.0, 0.0, -1.0],
            "radius": 24.0,
            "pitch": 100.0,
            "height": 12.5,
            "frame_mode": "constant_normal_follow_axis",
            "twist_segments": 3,
            "mode": "surface",
            "profile": _local_lug_profile(),
        }
        sweeps = [e for e in expand_helical_sweep(op) if e["op"] == "sweep"]
        self.assertEqual(len(sweeps), 3)
        for swp in sweeps:
            self.assertNotIn("segment_overlap_mm", swp["helical_sweep"])

    def test_bug330_mirror_axis_pattern_with_explicit_profile_frame_validates(self) -> None:
        u = [-math.sqrt(0.5), math.sqrt(0.5), 0.0]
        v = [math.sqrt(0.5), math.sqrt(0.5), 0.0]
        raw_ops = [
            {
                "op": "datum_axis",
                "label": "ax_z",
                "references": [
                    {"kind": "datum_plane", "axis": "x"},
                    {"kind": "datum_plane", "axis": "y"},
                ],
            },
            {
                "op": "helical_sweep",
                "label": "hs_tread",
                "origin": [0.0, 0.0, 12.5],
                "axis": [0.0, 0.0, -1.0],
                "start_direction": u,
                "radius": 24.0,
                "pitch": 100.0,
                "height": 12.5,
                "frame_mode": "constant_normal_follow_axis",
                "twist_segments": 4,
                "profile_frame": {"u_axis": u, "v_axis": v},
                "profile": _local_lug_profile(),
            },
            {
                "op": "axis_pattern",
                "label": "pat_tread",
                "leader": "hs_tread",
                "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
                "count": 10,
                "full_circle": True,
            },
            {
                "op": "mirror",
                "label": "mir_tread",
                "plane": {"kind": "datum_plane", "axis": "z"},
                "references": [{"kind": "feature", "label": "pat_tread"}],
            },
        ]
        pre = expand_helical_sweep_ops(raw_ops)
        adapted, adaptations = adapt_feature_mirrors(pre)
        validated = validate_operations(adapted)
        self.assertEqual(len(adaptations), 4)
        self.assertEqual(sum(1 for o in validated if o["op"] == "sweep"), 8)

    def test_feat208_capabilities_include_nested_field_examples(self) -> None:
        rev_caps = asyncio.run(creo_capabilities(keyword="revolve"))
        rev_axis = rev_caps["matching_operations"]["revolve"]["fields"]["axis"]
        self.assertIn("centerline", rev_axis.get("description", ""))
        self.assertIn("start_mm", rev_axis.get("description", ""))

        mir_caps = asyncio.run(creo_capabilities(keyword="mirror"))
        mir_plane = mir_caps["matching_operations"]["mirror"]["fields"]["plane"]
        self.assertIn("datum_plane", mir_plane.get("description", ""))

        ax_caps = asyncio.run(creo_capabilities(keyword="datum_axis"))
        ax_refs = ax_caps["matching_operations"]["datum_axis"]["fields"]["references"]
        self.assertIn("datum_plane", ax_refs.get("description", ""))

        hlx_caps = asyncio.run(creo_capabilities(keyword="helical_sweep"))
        pf_desc = hlx_caps["matching_operations"]["helical_sweep"]["fields"]["profile_frame"].get(
            "description", ""
        )
        self.assertIn("world XY", pf_desc)

    def test_feat209_skill_docs_include_rover_096_lessons(self) -> None:
        sweep = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "sweep.md"
        ).read_text(encoding="utf-8")
        sketch = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "sketch.md"
        ).read_text(encoding="utf-8")
        assembly = (
            REPO_ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "assembly.md"
        ).read_text(encoding="utf-8")
        self.assertIn("profile_frame_source", sweep)
        self.assertIn("segment_overlap_mm", sweep)
        self.assertIn("centerline", sketch)
        self.assertIn("P_root = A", assembly)


if __name__ == "__main__":
    unittest.main()
