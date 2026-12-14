"""Regression unit tests for BUG-289 and FEAT-167 (2026-12-14 frigate feedback)."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from creo_mechdog import bridge
from creo_mechdog.bridge_parts.callback_status import _attach_last_verified_snapshot
from creo_mechdog.results.annotations import annotate_native_result
from creo_mechdog.status_projection import compact_status_response

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestBug289Feat167(unittest.TestCase):
    def test_callback_status_channel_busy_preserves_last_verified_snapshot(self) -> None:
        checked = (datetime.now(timezone.utc) - timedelta(seconds=15)).isoformat()
        fake_runtime = SimpleNamespace(
            module=SimpleNamespace(
                channel_health=lambda: {
                    "callback_runtime": {
                        "readiness": "ready",
                        "reason": "verified_live",
                        "checked_at": checked,
                    }
                }
            )
        )
        base = {"readiness": "unknown", "reason": "channel_busy"}
        enriched = _attach_last_verified_snapshot(fake_runtime, base)  # type: ignore[arg-type]
        self.assertEqual(enriched["last_verified_readiness"], "ready")
        self.assertEqual(enriched["last_verified_at"], checked)
        self.assertEqual(enriched["last_verified_reason"], "verified_live")
        self.assertIsInstance(enriched["last_verified_age_seconds"], float)
        self.assertGreaterEqual(enriched["last_verified_age_seconds"], 10.0)

        compact = compact_status_response(enriched, tool_name="creo_callback_status")
        self.assertEqual(compact["last_verified_readiness"], "ready")
        self.assertEqual(compact["last_verified_at"], checked)
        self.assertIn("last_verified_age_seconds", compact)

    def test_connect_phase_failure_attaches_retry_recommended(self) -> None:
        manifest = {
            "job_id": "job-connect-fail",
            "kind": "generic",
            "model_id": "m1",
            "status": "failed",
            "stage": "connect",
            "failure_phase": "connect",
            "message": "Cannot persist connected session ownership evidence",
            "operations": [{"op": "extrude"}],
            "result": {
                "success": False,
                "failed_stage": "connect",
                "model_unchanged": True,
                "message": "Cannot persist connected session ownership evidence",
            },
        }
        # Simulate jobs_view enrichment + compact/summary projection.
        manifest["retry_recommended"] = True
        manifest["retry_after_seconds"] = 2
        manifest["retry_reason"] = (
            "Transient failure during Toolkit connect or ownership evidence persistence "
            "before any model mutation; safe to resubmit the same plan."
        )
        compact = bridge.compact_job(manifest)
        self.assertTrue(compact.get("retry_recommended"))
        self.assertEqual(compact.get("retry_after_seconds"), 2)
        self.assertIn("resubmit", compact.get("retry_reason", ""))

        summary = bridge.summary_job(manifest)
        self.assertTrue(summary.get("retry_recommended"))
        self.assertEqual(summary.get("retry_after_seconds"), 2)

    def test_zero_material_add_extrude_emits_warning_and_summary_count(self) -> None:
        native_result = {
            "success": True,
            "operations": [
                {
                    "index": 0,
                    "op": "extrude",
                    "label": "base_blk",
                    "material_delta_mm3": 1000.0,
                },
                {
                    "index": 1,
                    "op": "extrude",
                    "label": "dc_conn_x",
                    "material_delta_mm3": 0.0,
                },
                {
                    "index": 2,
                    "op": "extrude",
                    "label": "noop_cut",
                    "mode": "cut",
                    "material_delta_mm3": 0.0,
                },
            ],
        }
        inputs = [
            {"op": "extrude", "label": "base_blk", "mode": "add"},
            {"op": "extrude", "label": "dc_conn_x", "mode": "add"},
            {"op": "extrude", "label": "noop_cut", "mode": "cut"},
        ]
        annotated = annotate_native_result(native_result, readonly=False, inputs=inputs)
        self.assertEqual(annotated.get("zero_material_delta_count"), 1)
        self.assertEqual(annotated.get("zero_material_delta_labels"), ["dc_conn_x"])
        ops = annotated["operations"]
        self.assertNotIn("warnings", ops[0])
        self.assertIn("zero_material_delta_note", ops[1])
        self.assertTrue(
            any(w.get("code") == "zero_material_delta" for w in ops[1].get("warnings", []))
        )
        # Cut mode is not flagged as zero-material add.
        self.assertNotIn("zero_material_delta_note", ops[2])

        manifest = {
            "job_id": "job-zero-add",
            "kind": "generic",
            "model_id": "m2",
            "status": "succeeded",
            "operations": inputs,
            "result": annotated,
        }
        compact = bridge.compact_job(manifest)
        self.assertEqual(compact["result"].get("zero_material_delta_count"), 1)
        self.assertEqual(compact["result"].get("zero_material_delta_labels"), ["dc_conn_x"])
        summary = bridge.summary_job(manifest)
        self.assertEqual(summary["result"].get("zero_material_delta_count"), 1)

    def test_loft_seed_residual_geometry_diagnostics_survive_compact_and_summary(self) -> None:
        manifest = {
            "job_id": "job-loft-residual",
            "kind": "generic",
            "model_id": "m3",
            "status": "failed",
            "operations": [],
            "result": {
                "success": False,
                "message": "Rebound seed Blend feature did not regenerate new sections",
                "loft_seed_feature": {
                    "op": "loft_seed",
                    "label": "bulwark",
                    "blend_rebuild_status": "unregenerated",
                    "seed_residual_geometry": True,
                    "measured_z_mm": [0.0, 30.0],
                    "requested_z_mm": [0.0, 1800.0],
                    "suggested_fix": "Split into two single-side closed bands.",
                    "affected_alternatives": [
                        "split_single_side_closed_band_loft",
                        "sweep",
                        "thin_extrude",
                    ],
                },
            },
        }
        compact = bridge.compact_job(manifest, sections=[])
        lsf = compact["result"].get("loft_seed_feature", {})
        self.assertEqual(lsf.get("blend_rebuild_status"), "unregenerated")
        self.assertTrue(lsf.get("seed_residual_geometry"))
        self.assertIn("suggested_fix", lsf)
        self.assertEqual(
            lsf.get("affected_alternatives"),
            ["split_single_side_closed_band_loft", "sweep", "thin_extrude"],
        )

        summary = bridge.summary_job(manifest)
        self.assertEqual(
            summary["result"].get("loft_seed_feature", {}).get("blend_rebuild_status"),
            "unregenerated",
        )

    def test_creo_modeling_skill_includes_sweep_and_edge_filter_updates(self) -> None:
        skill_dir = REPO_ROOT / ".agents" / "skills" / "creo-modeling"
        sweep_md = skill_dir / "references" / "sweep.md"
        self.assertTrue(sweep_md.is_file())
        sweep_text = sweep_md.read_text(encoding="utf-8")
        self.assertIn("u_axis", sweep_text)
        self.assertIn("v = n × u", sweep_text)
        self.assertIn("seed_residual_geometry", sweep_text)

        skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/sweep.md", skill_text)
        self.assertIn("zero_material_delta", skill_text)

        round_text = (skill_dir / "references" / "round.md").read_text(encoding="utf-8")
        self.assertIn("adjacent_surface_types", round_text)

    def test_edge_filter_adjacent_surface_types_validation(self) -> None:
        from creo_mechdog.geometry_selectors import validate_edge_filter

        ok = validate_edge_filter(
            {
                "kind": "edge_filter",
                "z_range_mm": [-6601.0, -6599.0],
                "adjacent_surface_types": ["Plane", "non_planar"],
                "expected_count": 2,
                "expected_count_mode": "at_least",
            }
        )
        self.assertEqual(ok["adjacent_surface_types"], ["plane", "non_planar"])
        with self.assertRaises(ValueError):
            validate_edge_filter(
                {
                    "kind": "edge_filter",
                    "adjacent_surface_types": ["bogus_surface_type"],
                }
            )


if __name__ == "__main__":
    unittest.main()
