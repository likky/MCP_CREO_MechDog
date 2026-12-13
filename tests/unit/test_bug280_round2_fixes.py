"""Unit tests for BUG-280 (Nail Clipper v2.8 round-2 P1-4, P1-5, P2-5, P3-8, P3-9 fixes)."""

from __future__ import annotations

import asyncio
import math
import unittest
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError

from creo_mechdog import endpoint_welding, job_projection, plan_mirror, server
from creo_mechdog.schemas.feature_ops import SimpleOp

REPO_ROOT = Path(__file__).resolve().parents[2]


def _p02_disjoint_tangent_arc_loop() -> tuple[list[dict], dict]:
    """Closed 4-entity loop containing the exact P02.S3 external-disjoint arc pair.

    SEG4: R=1.126, C=(5.0118, 42.4167)
    SEG5: R=1.949, C=(2.5490, 44.2580)
    d = hypot(-2.4628, 1.8413) = 3.0750001328... > r1 + r2 = 3.075 (gap ~1.33e-7 mm).
    """
    c1 = (5.0118, 42.4167)
    r1 = 1.126
    c2 = (2.5490, 44.2580)
    r2 = 1.949
    # Angle from c1 toward c2 and from c2 toward c1
    a12 = math.degrees(math.atan2(c2[1] - c1[1], c2[0] - c1[0])) % 360.0
    a21 = (a12 + 180.0) % 360.0
    # Arc 1 ends at a12 (starts 40 deg earlier); Arc 2 starts at a21 (ends 40 deg later)
    a1_start = (a12 - 40.0) % 360.0
    a2_end = (a21 + 40.0) % 360.0

    p1_start = (
        c1[0] + r1 * math.cos(math.radians(a1_start)),
        c1[1] + r1 * math.sin(math.radians(a1_start)),
    )
    p1_end = (
        c1[0] + r1 * math.cos(math.radians(a12)),
        c1[1] + r1 * math.sin(math.radians(a12)),
    )
    p2_end = (
        c2[0] + r2 * math.cos(math.radians(a2_end)),
        c2[1] + r2 * math.sin(math.radians(a2_end)),
    )
    corner = (c2[0] - 2.0, c1[1] - 2.0)

    entities = [
        {
            "type": "arc",
            "name": "seg4",
            "center": list(c1),
            "radius": r1,
            "start_angle": a1_start,
            "end_angle": a12,
            "dir": 1,
        },
        {
            "type": "arc",
            "name": "seg5",
            "center": list(c2),
            "radius": r2,
            "start_angle": a21,
            "end_angle": a2_end,
            "dir": 1,
        },
        {"type": "line", "name": "l1", "start": list(p2_end), "end": list(corner)},
        {"type": "line", "name": "l2", "start": list(corner), "end": list(p1_start)},
    ]
    # Simulate arc endpoint normalization having moved seg5's requested start from p1_end onto c2
    overrides = {"seg5": {"start": p1_end}}
    return entities, overrides


class TestBug280Round2Fixes(unittest.TestCase):
    # --- P1-4: endpoint_welding diagnostics and intra-chain arc snap ---

    def test_p1_4_disjoint_tangent_arcs_report_circle_relation(self) -> None:
        entities, overrides = _p02_disjoint_tangent_arc_loop()
        receipt = endpoint_welding.prepare_endpoint_weld(
            entities,
            policy="report",
            max_move_mm=0.001,
            snap=False,
            cluster_tolerance_mm=0.001,
            overrides=overrides,
        )
        self.assertEqual(receipt["refused_pairs"], 1)
        refused = receipt["refused"][0]
        self.assertEqual(refused["reason"], "arc_inconsistent")
        self.assertEqual({refused["entity_a"], refused["entity_b"]}, {"seg4", "seg5"})
        self.assertIn("non-intersecting circles", refused["reason_detail"])
        rel = refused["circle_relation"]
        self.assertEqual(rel["tangency_kind"], "external_disjoint")
        self.assertGreater(rel["circle_gap_mm"], 1e-7)
        self.assertAlmostEqual(rel["radius_sum_mm"], 3.075, places=9)

    def test_p1_4_snap_endpoints_closes_intra_chain_disjoint_tangent_arcs(self) -> None:
        entities, overrides = _p02_disjoint_tangent_arc_loop()
        receipt = endpoint_welding.prepare_endpoint_weld(
            entities,
            policy="report",
            max_move_mm=0.001,
            snap=True,
            cluster_tolerance_mm=0.001,
            overrides=overrides,
        )
        self.assertTrue(receipt["applied"])
        self.assertTrue(receipt["snap"]["applied"])
        self.assertIsNone(receipt["snap"]["failure_reason"])
        self.assertEqual(receipt["snap"]["residual_max_mm"], 0.0)
        self.assertLess(receipt["snap"]["max_shift_mm"], 1e-4)

    def test_p1_4_snap_endpoints_sets_failure_reason_when_all_refused(self) -> None:
        entities, overrides = _p02_disjoint_tangent_arc_loop()
        receipt = endpoint_welding.prepare_endpoint_weld(
            entities,
            policy="report",
            max_move_mm=1e-12,
            snap=True,
            cluster_tolerance_mm=0.001,
            overrides=overrides,
        )
        self.assertFalse(receipt["applied"])
        self.assertIsNotNone(receipt["failure_reason"])
        self.assertIn("all_candidate_pairs_refused", receipt["failure_reason"])

    def test_p1_4_compact_projection_preserves_refused_details(self) -> None:
        projected = job_projection.compact_operation(
            {
                "op": "sketch",
                "label": "sk_pit",
                "succeeded": True,
                "endpoint_weld": {
                    "policy": "report",
                    "applied": False,
                    "candidate_pairs": 1,
                    "accepted_pairs": 0,
                    "refused_pairs": 1,
                    "failure_reason": "all_candidate_pairs_refused:arc_inconsistent",
                    "refused": [
                        {
                            "entity_a": "seg4",
                            "entity_b": "seg5",
                            "reason": "arc_inconsistent",
                            "reason_detail": "arcs 'seg4' and 'seg5' lie on non-intersecting circles",
                        }
                    ],
                },
            }
        )
        self.assertEqual(len(projected["endpoint_weld"]["refused"]), 1)
        self.assertEqual(projected["endpoint_weld"]["refused"][0]["entity_a"], "seg4")

    # --- P1-5: native round twin-edge diagnostics & guidance tokens ---

    def test_p1_5_round_degenerate_guidance_and_all_pairs_tokens(self) -> None:
        per_edge_h = (REPO_ROOT / "native" / "round_per_edge.h").read_text(encoding="utf-8")
        round_cpp = (REPO_ROOT / "native" / "generic_round.cpp").read_text(encoding="utf-8")
        for token in (
            "find_all_degenerate_full_round_pairs",
            "degenerate_full_round_json",
            "mutually_exclusive",
            "twin_pair_count",
            "split opposing edges by adjacent face into separate creo_round",
            "surface_type='full_round'",
        ):
            self.assertIn(token, per_edge_h)
        self.assertIn("degenerate_full_round_pairs", round_cpp)

    # --- P2-5: mirror_plane & mirror op for non-principal dict sketch planes ---

    def test_p2_5_mirror_plane_on_face_frame_sketch(self) -> None:
        ops = [
            {
                "op": "sketch",
                "label": "sk_pit",
                "plane": {
                    "reference": {"kind": "plane", "normal": [0, 1, 0], "offset": 0.5},
                    "origin": [0, 0.5, 0],
                    "u_axis": [1, 0, 0],
                    "v_axis": [0, 0, -1],
                },
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [2.0, 10.0], "max": [6.0, 20.0]}
                ],
            },
            {
                "op": "extrude",
                "label": "cut_pit",
                "sketch": "sk_pit",
                "mode": "cut",
                "direction": "negative",
                "depth": 0.1,
                "mirror_plane": "XZ",
            },
        ]
        expanded, adaptations = plan_mirror.adapt_mirrored_extrudes(ops)
        self.assertEqual(len(adaptations), 1)
        self.assertEqual(len(expanded), 4)
        mir_sk = expanded[2]
        mir_ext = expanded[3]
        self.assertEqual(
            mir_sk["plane"]["reference"],
            {"kind": "plane", "normal": [0.0, -1.0, 0.0], "offset": 0.5},
        )
        self.assertEqual(mir_sk["plane"]["origin"], [0.0, -0.5, 0.0])
        self.assertEqual(mir_sk["plane"]["u_axis"], [1.0, 0.0, 0.0])
        self.assertEqual(mir_sk["plane"]["v_axis"], [0.0, 0.0, 1.0])
        # (u, v) = (2, 10) -> reflected 2D (2, -10) -> 3D (2, -0.5, -10)
        rect = mir_sk["entities"][0]
        self.assertEqual(rect["min"], [2.0, -20.0])
        self.assertEqual(rect["max"], [6.0, -10.0])
        # Outward normal already flipped with the face, so direction stays "negative" (inward)
        self.assertEqual(mir_ext["direction"], "negative")

    def test_p2_5_same_plan_mirror_op_on_analytic_plane_sketch(self) -> None:
        ops = [
            {
                "op": "sketch",
                "label": "sk_a",
                "plane": {
                    "origin": [10.0, 0.0, 0.0],
                    "normal": [1.0, 0.0, 0.0],
                    "u_axis": [0.0, 1.0, 0.0],
                },
                "entities": [{"type": "circle", "name": "c1", "center": [1.0, 2.0], "radius": 3.0}],
            },
            {
                "op": "extrude",
                "label": "ext_a",
                "sketch": "sk_a",
                "mode": "add",
                "direction": "positive",
                "depth": 5.0,
            },
            {
                "op": "mirror",
                "label": "mir_a",
                "plane": "YZ",
                "references": [{"kind": "feature", "label": "ext_a"}],
            },
        ]
        expanded, adaptations = plan_mirror.adapt_feature_mirrors(ops)
        self.assertEqual(len(adaptations), 1)
        mir_sk = expanded[2]
        self.assertEqual(mir_sk["plane"]["origin"], [-10.0, 0.0, 0.0])
        self.assertEqual(mir_sk["plane"]["normal"], [-1.0, 0.0, 0.0])
        self.assertEqual(mir_sk["plane"]["u_axis"], [0.0, 1.0, 0.0])
        self.assertEqual(mir_sk["entities"][0]["center"], [1.0, -2.0])

    def test_p2_5_dict_plane_without_explicit_axes_rejected(self) -> None:
        ops = [
            {
                "op": "sketch",
                "label": "sk_bad",
                "plane": {"reference": {"kind": "plane", "normal": [0, 1, 0], "offset": 0.5}},
                "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "radius": 1.0}],
            },
            {
                "op": "extrude",
                "label": "ext_bad",
                "sketch": "sk_bad",
                "depth": 1.0,
                "mirror_plane": "XZ",
            },
        ]
        with self.assertRaisesRegex(ValueError, "explicit reflectable frame"):
            plan_mirror.adapt_mirrored_extrudes(ops)

    # --- P3-8: creo_get_job response_detail alias ---

    def test_p3_8_creo_get_job_accepts_response_detail_alias(self) -> None:
        captured: list[tuple] = []

        async def fake_invoke(fn, *args):
            captured.append(args)
            return {"ok": True}

        with patch("creo_mechdog.server.invoke", side_effect=fake_invoke):
            asyncio.run(server.creo_get_job("job-1", response_detail="compact"))
            asyncio.run(server.creo_get_job("job-2"))
            with self.assertRaisesRegex(ValueError, "Conflicting values"):
                asyncio.run(server.creo_get_job("job-3", detail="compact", response_detail="full"))

        self.assertEqual(captured[0][1], "compact")
        self.assertEqual(captured[1][1], "full")

    # --- P3-9: creo_regenerate reload_components ---

    def test_p3_9_simple_op_and_creo_regenerate_reload_components(self) -> None:
        self.assertTrue(SimpleOp(op="regenerate", reload_components=True).reload_components)
        with self.assertRaises(ValidationError):
            SimpleOp(op="save", reload_components=True)

        captured: list[tuple] = []

        async def fake_invoke(fn, *args):
            captured.append(args)
            return {"ok": True}

        with patch("creo_mechdog.server.invoke", side_effect=fake_invoke):
            asyncio.run(server.creo_regenerate("asm-1", 2, reload_components=True))
            asyncio.run(server.creo_regenerate("asm-1", 2))

        self.assertEqual(captured[0][0], [{"op": "regenerate", "reload_components": True}])
        self.assertEqual(captured[1][0], [{"op": "regenerate"}])

    def test_p3_9_compact_projection_preserves_regenerate_reload_keys(self) -> None:
        projected = job_projection.compact_operation(
            {
                "op": "regenerate",
                "succeeded": True,
                "components_reloaded": True,
                "reloaded_component_count": 1,
                "reloaded_components": [
                    {"label": "c02", "old_source_revision": 1, "new_source_revision": 2}
                ],
            }
        )
        self.assertTrue(projected["components_reloaded"])
        self.assertEqual(projected["reloaded_component_count"], 1)


if __name__ == "__main__":
    unittest.main()
