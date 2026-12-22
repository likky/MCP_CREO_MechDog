"""Unit tests for v0.101.0 rubber-track feedback fixes (FEAT-217, BUG-336, FEAT-218, FEAT-219)."""

from __future__ import annotations

import asyncio
import math
import os
import unittest
from pathlib import Path
from unittest import mock

from pydantic import ValidationError

from creo_mechdog import server
from creo_mechdog.model_queries import serialized_size
from creo_mechdog.schema import validate_operations
from creo_mechdog.schemas.pattern import CurveArrayExtrudeOp
from creo_mechdog.sketch_primitives import expand_curve_array_extrude
from creo_mechdog.surface_ops import ProbePointsOp

ROOT = Path(__file__).resolve().parents[2]


def _circle_path(n_pts: int, radius: float = 200.0) -> list[list[float]]:
    return [
        [
            round(radius * math.cos(2.0 * math.pi * i / n_pts), 6),
            round(radius * math.sin(2.0 * math.pi * i / n_pts), 6),
        ]
        for i in range(n_pts)
    ]


class TrackFeedbackV0101Tests(unittest.TestCase):
    def _caps(self, **kwargs):
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            return asyncio.run(server.creo_capabilities(**kwargs))

    def test_feat217_path_points_limit_raised_to_2000(self) -> None:
        pts_621 = _circle_path(621, radius=500.0)
        op = CurveArrayExtrudeOp(
            op="curve_array_extrude",
            label="drive_windows",
            path_points=pts_621,
            closed=True,
            count=12,
            profile=[{"type": "rectangle", "name": "r", "min": [-5, -5], "max": [5, 5]}],
            mode="cut",
            depth=20.0,
        )
        self.assertEqual(len(op.path_points), 621)

        with self.assertRaises(ValidationError):
            CurveArrayExtrudeOp(
                op="curve_array_extrude",
                label="too_many_pts",
                path_points=_circle_path(2001, radius=500.0),
                closed=True,
                count=12,
                profile=[{"type": "rectangle", "name": "r", "min": [-5, -5], "max": [5, 5]}],
                mode="cut",
                depth=20.0,
            )

    def test_feat217_single_sketch_batch_mode_for_non_overlapping_cuts(self) -> None:
        pts = _circle_path(360, radius=400.0)
        raw_cut = {
            "op": "curve_array_extrude",
            "label": "drive_windows",
            "path_points": pts,
            "closed": True,
            "count": 63,
            "align_tangent": True,
            "profile": [{"type": "rectangle", "name": "w", "min": [-8, -10], "max": [8, 10]}],
            "mode": "cut",
            "direction": "symmetric",
            "depth": 30.0,
        }
        # Default batch_mode="auto" merges non-overlapping cuts into 1 sketch + 1 extrude.
        ops_auto = expand_curve_array_extrude(raw_cut)
        self.assertEqual(len(ops_auto), 2)
        self.assertEqual(ops_auto[0]["op"], "sketch")
        self.assertEqual(ops_auto[1]["op"], "extrude")
        self.assertEqual(len(ops_auto[0]["entities"]), 63)
        self.assertEqual(ops_auto[1]["label"], "drive_windows")

        # Explicit per_instance keeps 2 * 63 = 126 ops.
        ops_per = expand_curve_array_extrude({**raw_cut, "batch_mode": "per_instance"})
        self.assertEqual(len(ops_per), 126)

        # Overlapping cuts fall back to per_instance under batch_mode="auto".
        overlapping_cut = {
            **raw_cut,
            "count": 63,
            "profile": [{"type": "rectangle", "name": "w", "min": [-50, -50], "max": [50, 50]}],
        }
        ops_overlap = expand_curve_array_extrude(overlapping_cut)
        self.assertEqual(len(ops_overlap), 126)

        # mode="add" defaults to per_instance under auto, but single_sketch forces 2 ops.
        raw_add = {**raw_cut, "count": 6, "mode": "add"}
        self.assertEqual(len(expand_curve_array_extrude(raw_add)), 12)
        self.assertEqual(
            len(expand_curve_array_extrude({**raw_add, "batch_mode": "single_sketch"})), 2
        )

    def test_feat217_radial_plane_mode_and_station_profiles(self) -> None:
        # CCW square loop in XY: bottom edge goes +X so outer normal is -Y.
        square_ccw = [[0.0, 0.0], [100.0, 0.0], [100.0, 100.0], [0.0, 100.0]]
        type_a = [{"type": "rectangle", "name": "lug_a", "min": [-10, 10], "max": [10, 40]}]
        type_b = [{"type": "rectangle", "name": "lug_b", "min": [-10, -40], "max": [10, -10]}]
        op = {
            "op": "curve_array_extrude",
            "label": "tread_lugs",
            "plane": "XY",
            "plane_mode": "radial",
            "radial_side": "outer",
            "radial_offset": 20.0,
            "path_points": square_ccw,
            "closed": True,
            "count": 8,
            "station_profiles": [type_a, type_b],
            "mode": "add",
            "direction": "negative",
            "depth": 32.0,
            "draft_angle": 25.0,
        }
        expanded = validate_operations([op])
        self.assertEqual(len(expanded), 16)  # 8 stations * (sketch + extrude)

        # Station 1 (s=0) is at (0, 0) along +X edge -> outer normal = (0, -1, 0), u = (1, 0, 0), v = (0, 0, 1)
        sk1 = expanded[0]
        ext1 = expanded[1]
        self.assertEqual(sk1["op"], "sketch")
        self.assertEqual(sk1["plane"]["origin"], [0.0, -20.0, 0.0])
        self.assertEqual(sk1["plane"]["normal"], [0.0, -1.0, 0.0])
        self.assertEqual(sk1["plane"]["u_axis"], [1.0, 0.0, 0.0])
        self.assertEqual(sk1["plane"]["v_axis"], [0.0, 0.0, 1.0])
        self.assertEqual(sk1["entities"][0]["name"], "lug_a_s1")
        self.assertEqual(ext1["draft_angle"], 25.0)
        self.assertEqual(ext1["direction"], "negative")

        # Station 4 (s=150, even station -> type_b) is at right edge midpoint (100, 50) going +Y -> outer normal (+1, 0, 0)
        sk4 = expanded[6]
        self.assertEqual(sk4["plane"]["origin"], [120.0, 50.0, 0.0])
        self.assertEqual(sk4["plane"]["normal"], [1.0, 0.0, 0.0])
        self.assertEqual(sk4["plane"]["u_axis"], [0.0, 1.0, 0.0])
        self.assertEqual(sk4["plane"]["v_axis"], [0.0, 0.0, 1.0])
        self.assertEqual(sk4["entities"][0]["name"], "lug_b_s4")

        # Verify right-handed frame (u x v == normal) on every radial station.
        for idx in range(0, len(expanded), 2):
            pl = expanded[idx]["plane"]
            u, v, n = pl["u_axis"], pl["v_axis"], pl["normal"]
            uxv = [
                u[1] * v[2] - u[2] * v[1],
                u[2] * v[0] - u[0] * v[2],
                u[0] * v[1] - u[1] * v[0],
            ]
            for a, b in zip(uxv, n):
                self.assertAlmostEqual(a, b, places=6)

        # radial + single_sketch must be rejected.
        with self.assertRaises(ValidationError):
            CurveArrayExtrudeOp(**{**op, "batch_mode": "single_sketch"})

    def test_bug336_probe_points_interval_semantics_documented_and_emitted(self) -> None:
        cpp = (ROOT / "native" / "point_probe.cpp").read_text(encoding="utf-8")
        self.assertIn("interval_basis", cpp)
        self.assertIn("signed_offset_along_unit_direction_from_point_mm", cpp)
        self.assertIn("inside_solid_method", cpp)
        self.assertIn("interval_origin_mm", cpp)
        self.assertIn("material_intervals_world_mm", cpp)

        dir_desc = ProbePointsOp.model_fields["direction"].description or ""
        self.assertIn("material_intervals_world_mm", dir_desc)
        self.assertIn("point_mm", dir_desc)

    def test_feat218_exact_keyword_compact_and_verbose_expansion(self) -> None:
        compact_sweep = self._caps(keyword="sweep")
        self.assertTrue(compact_sweep.get("exact_match"))
        self.assertEqual(list(compact_sweep["matching_operations"].keys()), ["sweep"])
        self.assertEqual(compact_sweep["matching_families"], {})
        self.assertIn("related_operations", compact_sweep)
        self.assertIn("related_families", compact_sweep)
        self.assertLess(serialized_size(compact_sweep), 6000)

        verbose_sweep = self._caps(keyword="sweep", verbose=True)
        self.assertNotIn("exact_match", verbose_sweep)
        self.assertGreater(verbose_sweep["matching_operation_count"], 1)
        self.assertGreater(verbose_sweep["matching_family_count"], 0)

        curve_arr = self._caps(keyword="curve_array_extrude")
        self.assertTrue(curve_arr.get("exact_match"))
        fields = curve_arr["matching_operations"]["curve_array_extrude"]["fields"]
        self.assertIn("2000", fields["path_points"]["description"])
        self.assertIn("batch_mode", fields)
        self.assertIn("plane_mode", fields)
        self.assertIn("station_profiles", fields)

        tm_py = (ROOT / "src" / "creo_mechdog" / "server_parts" / "tools_model.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("wait_seconds max is 25s", tm_py)

    def test_feat219_creo_modeling_skill_synced(self) -> None:
        skill_dir = ROOT / ".agents" / "skills" / "creo-modeling"
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        features = (skill_dir / "references" / "features.md").read_text(encoding="utf-8")
        sweep = (skill_dir / "references" / "sweep.md").read_text(encoding="utf-8")
        spec = (skill_dir / "references" / "spec_parsing.md").read_text(encoding="utf-8")
        vis = (skill_dir / "references" / "visual_check.md").read_text(encoding="utf-8")
        jobs = (skill_dir / "references" / "job_results.md").read_text(encoding="utf-8")

        self.assertIn("0.101.0", skill)
        self.assertIn("25 s", skill)
        self.assertIn('plane_mode="radial"', features)
        self.assertIn("batch_mode", features)
        self.assertIn("2–2000", features)
        self.assertIn("sample_points_world_mm", sweep)
        self.assertIn("v_local = v_txt - y_start", spec)
        self.assertIn("material_intervals_world_mm", vis)
        self.assertIn("探点组合矩阵", vis)
        self.assertIn("25 s", jobs)


if __name__ == "__main__":
    unittest.main()
