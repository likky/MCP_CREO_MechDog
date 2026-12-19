"""Regression tests for v0.92.0 Rover & Gear-Pump feedback fixes.

Covers BUG-317, BUG-318 (schema/diagnostics), BUG-319, BUG-320, FEAT-190,
FEAT-191, and FEAT-192.
"""

from __future__ import annotations

import math
import unittest
from unittest import mock

from creo_mechdog import capability_pages, creo_startup
from creo_mechdog.profile_diagnostics import _arc_seat_advice
from creo_mechdog.schema import validate_operations


class TestV092ArcAndRectangleSchemas(unittest.TestCase):
    """BUG-317 & FEAT-191: Arc re-validation fix and Rectangle center/width/height."""

    def test_arc_center_start_end_dir_in_helical_and_sweep(self) -> None:
        arc = {
            "type": "arc",
            "name": "ta1",
            "center": [-16.490018, 19.271622],
            "start": [-16.63144, 19.413043],
            "end": [-16.331429, 19.39348],
            "dir": -1,
        }
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "n11",
                    "origin": [0, 0, 12.5],
                    "axis": [0, 0, -1],
                    "radius": 24.0,
                    "pitch": 100.0,
                    "turns": 0.125,
                    "start_angle_deg": 135.0,
                    "handedness": "left",
                    "frame_mode": "constant_normal",
                    "profile": [arc],
                }
            ]
        )
        sweep_op = ops[-1]
        self.assertEqual(sweep_op["op"], "sweep")
        self.assertEqual(
            sweep_op["constant_normal_direction"], {"kind": "datum_plane", "axis": "z"}
        )
        self.assertEqual(sweep_op["profile"][0]["dir"], -1)
        self.assertNotIn("start", sweep_op["profile"][0])
        self.assertNotIn("end", sweep_op["profile"][0])

    def test_arc_three_points_in_helical_and_sweep(self) -> None:
        arc = {
            "type": "arc",
            "name": "ta1",
            "three_points": [
                [-16.63144, 19.413043],
                [-16.477004, 19.471198],
                [-16.331429, 19.39348],
            ],
        }
        ops = validate_operations(
            [
                {
                    "op": "sweep",
                    "label": "sw1",
                    "trajectory": "c1",
                    "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
                    "profile": [arc],
                }
            ]
        )
        self.assertEqual(ops[0]["op"], "sweep")
        self.assertEqual(ops[0]["profile"][0]["type"], "arc")
        self.assertEqual(ops[0]["profile"][0]["dir"], -1)

    def test_rectangle_center_width_height(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "sketch",
                    "label": "s1",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "rectangle",
                            "name": "rect",
                            "center": [10.0, -5.0],
                            "width": 100.0,
                            "height": 25.0,
                        }
                    ],
                }
            ]
        )
        rect = ops[0]["entities"][0]
        self.assertEqual(rect["min"], [-40.0, -17.5])
        self.assertEqual(rect["max"], [60.0, 7.5])

    def test_rectangle_rejects_both_min_max_and_center(self) -> None:
        with self.assertRaisesRegex(ValueError, "either min/max or center/width/height"):
            validate_operations(
                [
                    {
                        "op": "sketch",
                        "label": "s1",
                        "plane": "XY",
                        "entities": [
                            {
                                "type": "rectangle",
                                "name": "rect",
                                "min": [0, 0],
                                "max": [10, 10],
                                "center": [5, 5],
                                "width": 10,
                                "height": 10,
                            }
                        ],
                    }
                ]
            )


class TestV092SweepAndHelicalSweep(unittest.TestCase):
    """FEAT-190: constant_normal_direction and external trajectory on helical_sweep."""

    def test_sweep_rejects_pivot_and_constant_normal_together(self) -> None:
        with self.assertRaisesRegex(
            ValueError, "either pivot_direction or constant_normal_direction"
        ):
            validate_operations(
                [
                    {
                        "op": "sweep",
                        "label": "sw1",
                        "trajectory": "c1",
                        "pivot_direction": {"kind": "datum_plane", "axis": "z"},
                        "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
                        "profile": [{"type": "circle", "name": "c", "center": [0, 0], "radius": 2}],
                    }
                ]
            )

    def test_helical_sweep_external_trajectory_constant_normal(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "helical_sweep",
                    "label": "h_ext",
                    "trajectory": "my_helix_curve",
                    "axis": [0, 0, 1],
                    "frame_mode": "constant_normal",
                    "profile": [{"type": "circle", "name": "c", "center": [0, 0], "radius": 2}],
                }
            ]
        )
        self.assertEqual(len(ops), 1)
        self.assertEqual(ops[0]["op"], "sweep")
        self.assertEqual(ops[0]["trajectory"], "my_helix_curve")
        self.assertEqual(ops[0]["constant_normal_direction"], {"kind": "datum_plane", "axis": "z"})
        self.assertEqual(
            ops[0]["profile_frame"], {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]}
        )
        self.assertTrue(ops[0]["helical_sweep"]["external_trajectory"])


class TestV092ArcReseatThreePointsSuggestion(unittest.TestCase):
    """FEAT-191: _arc_reseat_guidance includes copy-pasteable three_points midpoint."""

    def test_arc_reseat_guidance_suggests_three_points(self) -> None:
        audit = {
            "arcs": [
                {
                    "entity": "a0",
                    "center_uv": [0.0, 0.0],
                    "requested_start_uv": [10.0, 0.0],
                    "requested_end_uv": [0.0, 10.002],
                    "start_radius_mm": 10.0,
                    "end_radius_mm": 10.002,
                    "radius_mismatch_mm": 0.002,
                    "declared_radius_mm": 10.0,
                    "start_projected_mm": 0.0,
                    "end_projected_mm": 0.002,
                    "dir": 1,
                }
            ],
            "joins": [],
        }
        msg = _arc_seat_advice(audit)
        self.assertIn("suggested three_points=", msg)
        expected_mid = 10.001 * math.cos(math.pi / 4.0)
        self.assertIn(f"{expected_mid:.6f}", msg)


class TestV092CapabilitiesAndStartupStatus(unittest.TestCase):
    """BUG-319 & BUG-320: session-verified promotion and startup checking clarity."""

    def test_verified_in_session_promotes_family_to_callable(self) -> None:
        snapshot = {
            "created": 0.0,
            "snapshot_id": "s1",
            "fingerprint": "fp1",
            "payload": {
                "families": {
                    "extrude": {"enabled": True, "tool": "creo_extrude"},
                    "sweep": {"enabled": True, "tool": "creo_sweep"},
                    "loft": {"enabled": True, "runtime_ready": False, "tool": "creo_loft"},
                }
            },
        }
        with mock.patch.object(capability_pages, "session_verified_ops", return_value=["extrude"]):
            compact = capability_pages._compact(snapshot)
        summary = compact["runtime_callable_summary"]
        self.assertEqual(compact["families"]["extrude"]["runtime_status"], "unverified")
        self.assertEqual(summary["callable_family_count"], 0)
        self.assertEqual(summary["effective_callable_family_count"], 1)
        self.assertEqual(summary["submittable_family_count"], 2)
        self.assertEqual(summary["verified_in_session_families"], ["extrude"])
        self.assertEqual(summary["blocked_families"], ["loft"])

    def test_startup_status_checking_with_connected_probe_reports_admission_open(self) -> None:
        coord = creo_startup.CreoStartup()
        with mock.patch.object(
            coord,
            "_recent_connected_probe",
            return_value={
                "available": True,
                "checked_at": "2026-12-19T12:00:00Z",
                "age_seconds": 1.0,
            },
        ):
            st = coord.status()
        self.assertEqual(st["state"], "checking")
        self.assertTrue(st["admission_open"])
        self.assertEqual(st["recommended_action"], "proceed_or_wait")
        self.assertIn("admission_open=true", st["retry_next_step"])


if __name__ == "__main__":
    unittest.main()
