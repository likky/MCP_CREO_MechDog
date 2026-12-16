"""Unit tests for BUG-298 & FEAT-174: twist-free helical_sweep, auto-chunking, receipts & summary CG."""

from __future__ import annotations

import math
import unittest

from creo_mechdog.bridge_parts.job_compact import summary_job
from creo_mechdog.compact_sections import OPERATION_KEYS
from creo_mechdog.results.limits import OUTCOME_OPERATION_KEYS
from creo_mechdog.schema import HelicalSweepOp, SweepOp, validate_operations


class TestHelicalSweepTwistFreeAndAutoChunk(unittest.TestCase):
    def test_default_constant_axis_single_chunk_principal_y(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "m6_thr",
                    "origin": [0.0, 102.75, 0.0],
                    "axis": [0.0, 1.0, 0.0],
                    "radius": 2.91981,
                    "pitch": 0.25,
                    "turns": 10.0,
                    "points_per_turn": 16,
                    "mode": "cut",
                    "profile": [
                        {
                            "type": "polyline",
                            "name": "tooth",
                            "points": [
                                [-0.05511, -0.03125],
                                [0.13019, -0.13825],
                                [0.13019, 0.13825],
                                [-0.05511, 0.03125],
                            ],
                            "closed": True,
                        }
                    ],
                }
            ]
        )
        self.assertEqual(len(ops), 2)
        curve_op, sweep_op = ops
        self.assertEqual(curve_op["op"], "curve_from_points")
        self.assertEqual(sweep_op["op"], "sweep")
        self.assertEqual(sweep_op["label"], "m6_thr")
        self.assertEqual(sweep_op["pivot_direction"], {"kind": "datum_plane", "axis": "y"})
        pf = sweep_op["profile_frame"]
        self.assertAlmostEqual(pf["u_axis"][0], 1.0, places=9)
        self.assertAlmostEqual(pf["v_axis"][1], 1.0, places=9)
        meta = sweep_op["helical_sweep"]
        self.assertEqual(meta["frame_mode"], "constant_axis")
        self.assertEqual(meta["requested_points_per_turn"], 16)
        self.assertEqual(meta["effective_points_per_turn"], 16.0)
        self.assertEqual(meta["requested_segments"], 160)
        self.assertEqual(meta["effective_segments"], 160)
        self.assertEqual(meta["chunk_count"], 1)
        self.assertFalse(meta["truncated"])
        expected_chord = round(2.91981 * (1.0 - math.cos(math.pi / 16.0)), 6)
        self.assertAlmostEqual(meta["estimated_max_chord_error_mm"], expected_chord, places=6)

    def test_auto_chunk_360_turns_phase_continuous(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "p01_thread",
                    "origin": [0.0, 102.75, 0.0],
                    "axis": [0.0, 1.0, 0.0],
                    "radius": 2.91981,
                    "pitch": 0.25,
                    "turns": 360.0,
                    "points_per_turn": 16,
                    "mode": "cut",
                    "profile": [
                        {"type": "circle", "name": "c", "center": [0.0, 0.0], "radius": 0.1}
                    ],
                }
            ]
        )
        # 360 * 16 = 5760 > 2047 => 3 chunks * 2 ops = 6 ops
        self.assertEqual(len(ops), 6)
        curves = [o for o in ops if o["op"] == "curve_from_points"]
        sweeps = [o for o in ops if o["op"] == "sweep"]
        self.assertEqual(len(curves), 3)
        self.assertEqual(len(sweeps), 3)
        for idx, (c_op, s_op) in enumerate(zip(curves, sweeps)):
            self.assertLessEqual(len(c_op["label"]), 28)
            self.assertLessEqual(len(s_op["label"]), 28)
            self.assertLessEqual(len(c_op["points"]), 2048)
            meta = s_op["helical_sweep"]
            self.assertEqual(meta["chunk_index"], idx)
            self.assertEqual(meta["chunk_count"], 3)
            self.assertFalse(meta["truncated"])
            self.assertEqual(meta["effective_segments"], 5760)
            self.assertEqual(meta["effective_points_per_turn"], 16.0)
        # Verify exact phase continuity between adjacent chunks
        for c_prev, c_next in zip(curves, curves[1:]):
            p_end = c_prev["points"][-1]
            p_start = c_next["points"][0]
            for a, b in zip(p_end, p_start):
                self.assertAlmostEqual(a, b, places=9)

    def test_auto_chunk_disabled_reports_truncation(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "trunc_test",
                    "origin": [0.0, 0.0, 0.0],
                    "axis": [0.0, 0.0, 1.0],
                    "radius": 3.0,
                    "pitch": 0.25,
                    "turns": 360.0,
                    "points_per_turn": 16,
                    "auto_chunk": False,
                    "profile": [
                        {"type": "circle", "name": "c", "center": [0.0, 0.0], "radius": 0.1}
                    ],
                }
            ]
        )
        self.assertEqual(len(ops), 2)
        meta = ops[1]["helical_sweep"]
        self.assertTrue(meta["truncated"])
        self.assertEqual(meta["effective_segments"], 2047)
        self.assertEqual(meta["chunk_count"], 1)
        self.assertAlmostEqual(meta["effective_points_per_turn"], round(2047.0 / 360.0, 4))

    def test_oblique_axis_emits_pivot_datum_plane(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "obl_hlx",
                    "origin": [1.0, 2.0, 3.0],
                    "axis": [1.0, 1.0, 0.0],
                    "radius": 5.0,
                    "pitch": 2.0,
                    "turns": 2.0,
                    "profile": [
                        {"type": "circle", "name": "c", "center": [0.0, 0.0], "radius": 0.5}
                    ],
                }
            ]
        )
        self.assertEqual(
            [o["op"] for o in ops], ["datum_points", "datum_plane", "curve_from_points", "sweep"]
        )
        sweep_op = ops[-1]
        self.assertEqual(sweep_op["pivot_direction"]["kind"], "datum_feature")
        self.assertEqual(sweep_op["pivot_direction"]["label"], ops[1]["label"])
        pf = sweep_op["profile_frame"]
        # u_axis and v_axis must be unit and orthogonal
        dot_uv = sum(a * b for a, b in zip(pf["u_axis"], pf["v_axis"]))
        self.assertAlmostEqual(dot_uv, 0.0, places=9)

    def test_legacy_normal_to_trajectory_omits_pivot(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "legacy_hlx",
                    "radius": 5.0,
                    "pitch": 2.0,
                    "turns": 2.0,
                    "frame_mode": "normal_to_trajectory",
                    "profile": [
                        {"type": "circle", "name": "c", "center": [0.0, 0.0], "radius": 0.5}
                    ],
                }
            ]
        )
        self.assertEqual(len(ops), 2)
        self.assertNotIn("pivot_direction", ops[1])
        self.assertNotIn("profile_frame", ops[1])
        self.assertEqual(ops[1]["helical_sweep"]["frame_mode"], "normal_to_trajectory")

    def test_sweep_op_accepts_pivot_direction_and_profile_frame(self) -> None:
        op = SweepOp(
            op="sweep",
            label="sw1",
            trajectory="c1",
            profile=[{"type": "circle", "name": "c", "center": [0, 0], "radius": 1.0}],
            pivot_direction={"kind": "datum_plane", "axis": "y"},
            profile_frame={"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
        )
        self.assertEqual(op.pivot_direction, {"kind": "datum_plane", "axis": "y"})

    def test_helical_sweep_turns_limit_allows_360(self) -> None:
        op = HelicalSweepOp(
            op="helical_sweep",
            label="h360",
            radius=3.0,
            pitch=0.25,
            turns=360.0,
            profile=[{"type": "circle", "name": "c", "center": [0, 0], "radius": 0.1}],
        )
        self.assertEqual(op.turns, 360.0)


class TestCompactAndSummaryProjections(unittest.TestCase):
    def test_sweep_geometry_and_helical_sweep_protected_in_compact(self) -> None:
        self.assertIn("sweep_geometry", OPERATION_KEYS)
        self.assertIn("helical_sweep", OPERATION_KEYS)
        self.assertIn("sweep_geometry", OUTCOME_OPERATION_KEYS)
        self.assertIn("helical_sweep", OUTCOME_OPERATION_KEYS)

    def test_summary_job_exposes_center_of_gravity_mm(self) -> None:
        manifest = {
            "job_id": "a" * 32,
            "kind": "execute_plan",
            "model_id": "m1",
            "status": "succeeded",
            "revision": 1,
            "result": {
                "saved_file_reloaded_and_verified": True,
                "inspection_summary": {
                    "volume_mm3": 5320.816,
                    "total_surface_area_mm2": 4715.929,
                    "center_of_gravity": [0.0012, 95.1273, 0.0],
                    "bounding_box_mm": {"min": [-3, 0, -3], "max": [3, 195, 3]},
                    "counts": {"features": 10, "surfaces": 12, "edges": 20},
                },
            },
        }
        s = summary_job(manifest)
        self.assertEqual(s["result"]["center_of_gravity_mm"], [0.0012, 95.1273, 0.0])

    def test_summary_job_omits_center_of_gravity_mm_when_absent(self) -> None:
        manifest = {
            "job_id": "b" * 32,
            "kind": "execute_plan",
            "model_id": "m2",
            "status": "succeeded",
            "revision": 1,
            "result": {
                "saved_file_reloaded_and_verified": True,
                "inspection_summary": {
                    "volume_mm3": 100.0,
                    "counts": {"features": 2, "surfaces": 6, "edges": 12},
                },
            },
        }
        s = summary_job(manifest)
        self.assertNotIn("center_of_gravity_mm", s["result"])


if __name__ == "__main__":
    unittest.main()
