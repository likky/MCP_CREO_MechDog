"""Regression tests for BUG-294 and FEAT-170 (2026-12-15 v0.80.0 feedback fixes)."""

from __future__ import annotations

import unittest

from creo_mechdog import bridge, feature_state, operation_results, schema
from creo_mechdog.bridge_parts import job_compact


class TestSemicircleDirectionWarning(unittest.TestCase):
    def _validate_arc(self, arc_entity: dict) -> list[dict]:
        ops = schema.validate_operations(
            [
                {
                    "op": "sketch",
                    "label": "sk_semi",
                    "plane": "XY",
                    "entities": [
                        arc_entity,
                        {"type": "line", "name": "l1", "start": [2.5, 0.0], "end": [-2.5, 0.0]},
                    ],
                }
            ]
        )
        return list(ops[0].get("sketch_warnings") or [])

    def test_default_semicircle_warns_high(self) -> None:
        warnings = self._validate_arc(
            {
                "type": "arc",
                "name": "a_semi",
                "center": [0.0, 0.0],
                "radius": 2.5,
                "start": [-2.5, 0.0],
                "end": [2.5, 0.0],
            }
        )
        semi = [w for w in warnings if w.get("code") == "ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS"]
        self.assertEqual(len(semi), 1)
        self.assertEqual(semi[0]["severity"], "high")
        self.assertEqual(semi[0]["source"], "default")
        self.assertEqual(semi[0]["suggested_fix"], {"name": "a_semi", "dir": -1})

    def test_three_points_semicircle_does_not_warn(self) -> None:
        warnings = self._validate_arc(
            {
                "type": "arc",
                "name": "a_semi",
                "three_points": [[-2.5, 0.0], [0.0, 2.5], [2.5, 0.0]],
            }
        )
        semi = [w for w in warnings if w.get("code") == "ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS"]
        self.assertEqual(semi, [])

    def test_explicit_dir_semicircle_does_not_warn(self) -> None:
        warnings = self._validate_arc(
            {
                "type": "arc",
                "name": "a_semi",
                "center": [0.0, 0.0],
                "radius": 2.5,
                "start": [-2.5, 0.0],
                "end": [2.5, 0.0],
                "dir": -1,
            }
        )
        semi = [w for w in warnings if w.get("code") == "ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS"]
        self.assertEqual(semi, [])

    def test_quarter_arc_does_not_warn(self) -> None:
        warnings = self._validate_arc(
            {
                "type": "arc",
                "name": "a_qtr",
                "three_points": [[2.5, 0.0], [1.767767, 1.767767], [0.0, 2.5]],
            }
        )
        semi = [w for w in warnings if w.get("code") == "ARC_SEMICIRCLE_DIRECTION_AMBIGUOUS"]
        self.assertEqual(semi, [])


class TestMirrorExpansionAndPlaneReuseAnnotations(unittest.TestCase):
    def test_mirror_expansion_populates_ops_and_summary_and_survives_compact(self) -> None:
        result = {
            "success": True,
            "operations": [
                {"index": 0, "op": "sketch", "label": "p05_s2", "execution_status": "succeeded"},
                {"index": 1, "op": "extrude", "label": "p05_boss", "execution_status": "succeeded"},
                {"index": 2, "op": "round", "label": "p05_fil", "execution_status": "succeeded"},
                {
                    "index": 3,
                    "op": "sketch",
                    "label": "p05_s2_mir",
                    "execution_status": "succeeded",
                },
                {
                    "index": 4,
                    "op": "extrude",
                    "label": "p05_mir_1",
                    "execution_status": "succeeded",
                },
                {"index": 5, "op": "round", "label": "p05_mir_2", "execution_status": "succeeded"},
            ],
        }
        adaptation = [
            {
                "mirror_expanded": True,
                "mirror_label": "p05_mir",
                "mirror_plane": "XZ",
                "source_feature": "p05_boss",
                "source_sketch": "p05_s2",
                "mirrored_sketch": "p05_s2_mir",
                "mirrored_extrude": "p05_mir_1",
            },
            {
                "mirror_expanded": True,
                "mirror_label": "p05_mir",
                "mirror_plane": "XZ",
                "source_feature": "p05_fil",
                "source_op": "round",
                "mirrored_feature": "p05_mir_2",
            },
        ]
        operation_results.annotate_mirror_expansion(result, adaptation)
        self.assertEqual(result["mirror_expanded_count"], 3)
        self.assertFalse(result["feature_level_mirror"])
        self.assertIn("no native Creo Mirror feature", result["mirror_expansion_note"])

        by_label = {op["label"]: op for op in result["operations"]}
        self.assertNotIn("mirror_expanded", by_label["p05_boss"])
        self.assertTrue(by_label["p05_s2_mir"]["mirror_expanded"])
        self.assertEqual(by_label["p05_s2_mir"]["mirror_source_label"], "p05_s2")
        self.assertEqual(by_label["p05_mir_1"]["mirror_source_label"], "p05_boss")
        self.assertEqual(by_label["p05_mir_2"]["mirror_source_label"], "p05_fil")
        self.assertFalse(by_label["p05_mir_2"]["feature_level_mirror"])

        compact = bridge.compact_job({"job_id": "j1", "status": "succeeded", "result": result})
        c_res = compact["result"]
        self.assertEqual(c_res["mirror_expanded_count"], 3)
        self.assertFalse(c_res["feature_level_mirror"])
        c_by_label = {op["label"]: op for op in c_res["operations"]}
        self.assertTrue(c_by_label["p05_mir_1"]["mirror_expanded"])
        self.assertEqual(c_by_label["p05_mir_1"]["mirror_source_label"], "p05_boss")

    def test_plane_reuse_warning_promoted_and_preserved_in_compact(self) -> None:
        result = {
            "success": True,
            "operations": [
                {
                    "index": 0,
                    "op": "sketch",
                    "label": "p05_s2",
                    "execution_status": "succeeded",
                    "plane_reused": True,
                    "reused_principal_plane": "XZ",
                    "origin_normal_offset_mm": 0.0,
                    "plane_reuse_warning": {
                        "code": "ANALYTIC_PLANE_REUSED_PRINCIPAL",
                        "reused_principal_plane": "XZ",
                        "origin_normal_offset_mm": 0.0,
                        "message": "reused XZ",
                    },
                }
            ],
        }
        operation_results.annotate_plane_reuse_warnings(result)
        self.assertEqual(len(result["warnings"]), 1)
        self.assertEqual(result["warnings"][0]["code"], "ANALYTIC_PLANE_REUSED_PRINCIPAL")
        self.assertEqual(result["warnings"][0]["label"], "p05_s2")

        compact = bridge.compact_job({"job_id": "j2", "status": "succeeded", "result": result})
        op = compact["result"]["operations"][0]
        self.assertTrue(op["plane_reused"])
        self.assertEqual(op["reused_principal_plane"], "XZ")
        self.assertEqual(op["origin_normal_offset_mm"], 0.0)
        self.assertEqual(op["plane_reuse_warning"]["code"], "ANALYTIC_PLANE_REUSED_PRINCIPAL")


class TestNameConflictAndTombstoneSuggestion(unittest.TestCase):
    def test_name_conflict_registry_enrichment_and_summary(self) -> None:
        result = {
            "success": False,
            "name_conflict": {"source": "session_model", "model_name": "nail_v28_p02"},
        }
        operation_results.annotate_name_conflict_registry(
            result,
            registry_matches=[{"model_id": "m_old", "status": "ready", "last_job": "j_old"}],
        )
        self.assertTrue(result["name_conflict"]["registry_record_exists"])
        self.assertEqual(result["name_conflict"]["registry_matches"][0]["model_id"], "m_old")

        summary = job_compact.summary_job({"job_id": "j3", "status": "failed", "result": result})
        self.assertEqual(summary["result"]["name_conflict"]["source"], "session_model")
        self.assertTrue(summary["result"]["name_conflict"]["registry_record_exists"])

    def test_tombstone_rejection_suggests_next_available_label(self) -> None:
        model = {
            "feature_tombstones": {"p02_pit": {"feature_id": 866, "label": "p02_pit"}},
            "aliases": {"p02_pit_2": {"feature_id": 900}},
        }
        with self.assertRaises(ValueError) as ctx:
            feature_state.reject_tombstoned_labels(
                model,
                [{"op": "extrude", "label": "p02_pit"}],
            )
        msg = str(ctx.exception)
        self.assertIn("label_blocked_reason='tombstone_of_feature_866'", msg)
        self.assertIn("suggested_label='p02_pit_3'", msg)

    def test_tombstone_suggestion_respects_28_char_limit(self) -> None:
        long_label = "a" * 28
        model = {"feature_tombstones": {long_label: {"feature_id": 12, "label": long_label}}}
        with self.assertRaises(ValueError) as ctx:
            feature_state.reject_tombstoned_labels(model, [{"op": "extrude", "label": long_label}])
        msg = str(ctx.exception)
        self.assertIn(f"suggested_label='{'a' * 26}_2'", msg)


class TestBug295AndFeat171Fixes(unittest.TestCase):
    def test_note_native_outcome_refreshes_channel_health_on_clean_success(self) -> None:
        from unittest import mock

        from creo_mechdog.bridge_parts import observations

        recorded: list[tuple[tuple, dict]] = []
        fake_module = mock.Mock()
        fake_module.now.return_value = "2026-12-15T09:00:00+00:00"
        fake_module.record_channel_health.side_effect = lambda *a, **kw: recorded.append((a, kw))
        runtime = mock.Mock(module=fake_module)

        observations.note_native_outcome(
            runtime,
            {
                "job_id": "j_ok",
                "status": "succeeded",
                "finished_at": "2026-12-15T09:00:05+00:00",
                "result": {"connected": True, "toolkit_code": 0, "disconnect_code": None},
            },
        )
        self.assertEqual(len(recorded), 1)
        self.assertEqual(recorded[0][0], (True,))
        self.assertEqual(recorded[0][1]["observed_at"], "2026-12-15T09:00:05+00:00")

    def test_inline_wait_preserves_requested_response_detail_on_merge(self) -> None:
        from creo_mechdog import inline_wait

        merged = inline_wait._merge_terminal_receipt(
            {"job_id": "j1", "response_detail": "compact"},
            {
                "job_id": "j1",
                "status": "succeeded",
                "result": {"saved_file_reloaded_and_verified": True},
            },
            120,
            detail="summary",
        )
        self.assertEqual(merged["response_detail"], "summary")
        self.assertTrue(merged["inline_completed"])

    def test_toolkit_busy_guidance_mentions_shared_session_client(self) -> None:
        import os

        err = bridge.ToolkitBusy(
            holder={
                "job_id": "j_other",
                "model_id": "m_other",
                "operation": "execute_plan",
                "pid": os.getpid() + 99999,
            }
        )
        self.assertEqual(err.payload["retry_after_seconds"], 5)
        self.assertFalse(err.payload["same_client_process"])
        self.assertIn("another client/model", err.payload["retry_guidance"])

        same_err = bridge.ToolkitBusy(
            holder={
                "job_id": "j_self",
                "model_id": "m_self",
                "operation": "submit",
                "pid": os.getpid(),
            }
        )
        self.assertTrue(same_err.payload["same_client_process"])
        self.assertEqual(same_err.payload["blocking_job_id"], "j_self")
        self.assertIn("parallel", same_err.payload["retry_guidance"])

    def test_feature_extents_filters_non_surfaces_and_reports_basis(self) -> None:
        from creo_mechdog import model_queries

        state = {
            "surfaces": [
                {"id": 10, "bbox": [[0.0, -50.0, 0.0], [100.0, 0.0, 10.0]]},
                {"id": 20, "bbox": [[0.0, 0.0, 0.0], [100.0, 50.0, 10.0]]},
            ],
            "features": [
                {
                    "id": 100,
                    "geometry_items": [
                        {"id": 10, "type": 5},  # PRO_SURFACE
                        {"id": 20, "type": 2},  # PRO_EDGE with colliding id=20 must be ignored
                    ],
                }
            ],
        }
        extents = model_queries._feature_extents_mm(state)
        self.assertEqual(extents[100]["max"][1], 0.0)
        self.assertEqual(extents[100]["surface_count"], 1)
        self.assertEqual(extents[100]["extent_basis"], "current_owned_surfaces")


if __name__ == "__main__":
    unittest.main()
