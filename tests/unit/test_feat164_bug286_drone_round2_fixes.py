"""Unit tests for FEAT-164 and BUG-286 (2026-12-14 drone round-2 feedback)."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from creo_mechdog import compact_sections, generic_bridge, server
from creo_mechdog.capabilities_parts.families_modeling import modeling_families
from creo_mechdog.generic_parts.preflight import _check_revolve_axis_collinear_split
from creo_mechdog.profile_diagnostics import analyze_profile, validate_solid_profile
from creo_mechdog.results import limits as result_limits
from creo_mechdog.schemas.solid import ChamferOp, RoundOp
from creo_mechdog.server_parts.tools_server import _category_capabilities_response


class Feat164Bug286Tests(unittest.TestCase):
    def test_chamfer_accepts_reference_mode_and_deduplicate_flag(self):
        ref = [{"edge": {"kind": "edge", "id": 10}}, {"edge": {"kind": "edge", "id": 11}}]
        op_single = ChamferOp.model_validate(
            {
                "op": "chamfer",
                "label": "ch_single",
                "size": 2.54,
                "references": ref,
                "reference_mode": "single_feature",
            }
        )
        self.assertEqual(op_single.reference_mode, "single_feature")

        op_batch = ChamferOp.model_validate(
            {
                "op": "chamfer",
                "label": "ch_batch",
                "distance": 1.5,
                "references": ref,
                "reference_mode": "batch",
                "deduplicate_same_circle": False,
            }
        )
        self.assertEqual(op_batch.reference_mode, "single_feature")
        self.assertIs(op_batch.deduplicate_same_circle, False)

        op_seq = ChamferOp.model_validate(
            {
                "op": "chamfer",
                "label": "ch_seq",
                "size": 1.0,
                "references": ref,
                "reference_mode": "sequential",
            }
        )
        self.assertEqual(op_seq.reference_mode, "sequential")

    def test_round_accepts_deduplicate_same_circle(self):
        op = RoundOp.model_validate(
            {
                "op": "round",
                "label": "r_dedup",
                "radius": 2.0,
                "references": [{"edge": {"kind": "edge", "id": 1}}],
                "deduplicate_same_circle": True,
            }
        )
        self.assertIs(op.deduplicate_same_circle, True)

    def test_capabilities_category_solid_includes_loft_and_sweep(self):
        payload = server._capabilities_payload([])
        resp = _category_capabilities_response("solid", payload)
        self.assertIn("loft", resp["matching_operations"])
        self.assertIn("sections", resp["matching_operations"]["loft"]["fields"])
        self.assertIn("sweep", resp["matching_operations"])
        self.assertIn("loft", resp["matching_families"])

    def test_branched_diagnostic_distinguishes_duplicate_vertex_and_duplicate_edge(self):
        # Repeated vertex creating a zero-length segment at (0, 19.05).
        dup_vertex_entities = [
            {"type": "line", "name": "l1", "start": [0, 0], "end": [10, 0]},
            {"type": "line", "name": "l2", "start": [10, 0], "end": [0, 19.05]},
            {"type": "line", "name": "l_zero", "start": [0, 19.05], "end": [0, 19.05]},
            {"type": "line", "name": "l3", "start": [0, 19.05], "end": [0, 0]},
        ]
        report = analyze_profile(dup_vertex_entities)
        branched = report["categories"]["branched"]["items"]
        self.assertEqual(len(branched), 1)
        self.assertEqual(branched[0]["cause"], "duplicate_vertex")
        self.assertIn("l_zero", branched[0]["duplicate_vertex_entities"])
        with self.assertRaises(ValueError) as ctx:
            validate_solid_profile(dup_vertex_entities)
        self.assertIn("duplicate_vertex", str(ctx.exception))
        self.assertIn("l_zero", str(ctx.exception))

        # Duplicate overlapping segment sharing endpoints (0, 0) <-> (10, 0).
        dup_edge_entities = [
            {"type": "line", "name": "l1", "start": [0, 0], "end": [10, 0]},
            {"type": "line", "name": "l1_dup", "start": [0, 0], "end": [10, 0]},
            {"type": "line", "name": "l2", "start": [10, 0], "end": [0, 10]},
            {"type": "line", "name": "l3", "start": [0, 10], "end": [0, 0]},
        ]
        report2 = analyze_profile(dup_edge_entities)
        branched2 = report2["categories"]["branched"]["items"]
        self.assertEqual(len(branched2), 1)
        self.assertEqual(branched2[0]["cause"], "duplicate_edge")
        with self.assertRaises(ValueError) as ctx2:
            validate_solid_profile(dup_edge_entities)
        self.assertIn("duplicate_edge", str(ctx2.exception))

    def test_revolve_axis_collinear_split_preflight(self):
        # P04 propeller cap: two collinear segments on u=0 centerline sharing (0, 7.62).
        bad_ops = [
            {
                "op": "sketch",
                "label": "sk_cap",
                "plane": "XY",
                "entities": [
                    {"type": "centerline", "name": "cl", "start": [0, 0], "end": [0, 20]},
                    {"type": "line", "name": "ax1", "start": [0, 17.272], "end": [0, 7.62]},
                    {"type": "line", "name": "ax2", "start": [0, 7.62], "end": [0, 0]},
                    {"type": "line", "name": "bot", "start": [0, 0], "end": [10, 0]},
                    {"type": "line", "name": "side", "start": [10, 0], "end": [0, 17.272]},
                ],
            },
            {"op": "revolve", "label": "fin_cap", "sketch": "sk_cap", "angle_deg": 360},
        ]
        with self.assertRaises(ValueError) as ctx:
            _check_revolve_axis_collinear_split(bad_ops, None)
        msg = str(ctx.exception)
        self.assertIn("REVOLVE_AXIS_COLLINEAR_SPLIT", msg)
        self.assertIn("ax1", msg)
        self.assertIn("ax2", msg)
        self.assertIn("7.62", msg)

        # Single merged segment on axis passes.
        good_ops = [
            {
                "op": "sketch",
                "label": "sk_cap_ok",
                "plane": "XY",
                "entities": [
                    {"type": "centerline", "name": "cl", "start": [0, 0], "end": [0, 20]},
                    {"type": "line", "name": "ax", "start": [0, 17.272], "end": [0, 0]},
                    {"type": "line", "name": "bot", "start": [0, 0], "end": [10, 0]},
                    {"type": "line", "name": "side", "start": [10, 0], "end": [0, 17.272]},
                ],
            },
            {"op": "revolve", "label": "fin_cap", "sketch": "sk_cap_ok", "angle_deg": 360},
        ]
        _check_revolve_axis_collinear_split(good_ops, None)

        # Disjoint segments on axis (not sharing an interior vertex) pass.
        disjoint_ops = [
            {
                "op": "sketch",
                "label": "sk_disjoint",
                "plane": "XY",
                "entities": [
                    {"type": "centerline", "name": "cl", "start": [0, 0], "end": [0, 30]},
                    {"type": "line", "name": "ax_low", "start": [0, 0], "end": [0, 5]},
                    {"type": "line", "name": "ax_high", "start": [0, 15], "end": [0, 20]},
                ],
            },
            {"op": "revolve", "label": "rev_disjoint", "sketch": "sk_disjoint", "angle_deg": 360},
        ]
        _check_revolve_axis_collinear_split(disjoint_ops, None)

    def test_loft_preflight_mentions_source_changed_when_stale(self):
        fake_cb = {
            "artifact_status": "prepared",
            "readiness": "unknown",
            "reason": "callback_observation_required",
            "next_action": "query creo_callback_status",
            "registry_file": "D:/fake/blend_callback_protk.dat",
        }
        ops = [
            {
                "op": "loft",
                "label": "l1",
                "sections": ["s1", "s2"],
            }
        ]
        with (
            patch.object(generic_bridge.bridge, "callback_admission_status", return_value=fake_cb),
            patch.object(generic_bridge, "require_available"),
            patch.object(generic_bridge, "require_worker_availability", return_value={}),
            patch.object(server, "_source_fingerprints", return_value={"changed": "now"}),
        ):
            with self.assertRaises(ValueError) as ctx:
                generic_bridge.submit(ops, None, "stale_loft_test")
        msg = str(ctx.exception)
        self.assertIn("BLEND_CALLBACK_SETUP_REQUIRED", msg)
        self.assertIn("SERVICE_SOURCE_CHANGED_SINCE_STARTUP", msg)
        self.assertIn("restart the MCP service", msg)

    def test_compact_and_limits_preserve_new_round_fields_and_axis_pattern_doc(self):
        for key in (
            "deduplicated_same_circle_refs",
            "max_feasible_size_mm",
            "limiting_geometry_mm",
        ):
            self.assertIn(key, compact_sections.OPERATION_KEYS)
            self.assertIn(key, result_limits.OUTCOME_OPERATION_KEYS)
        limits_text = modeling_families()["placement"]["limits"]
        self.assertIn("AXIS_PATTERN_UNSUPPORTED_LEADER", limits_text)


if __name__ == "__main__":
    unittest.main()
