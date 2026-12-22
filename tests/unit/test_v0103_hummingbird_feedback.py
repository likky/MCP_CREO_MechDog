"""Unit tests for v0.103.0 hummingbird feedback fixes (BUG-339/340, FEAT-224/225/226)."""

from __future__ import annotations

import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import creo_mechdog.server  # noqa: F401
from creo_mechdog.geometry_deviation import (
    COMPACT_GEOMETRY_DEVIATION_KEYS,
    normalize_solver_receipt,
)
from creo_mechdog.model_queries import inspect_page
from creo_mechdog.results.annotations import annotate_disconnected_lumps, annotate_profiles
from creo_mechdog.results.model_summary import body_counts
from creo_mechdog.rollback_status import ensure_native_outcome, ensure_rollback_status
from creo_mechdog.schemas.assembly import AssemblyConstraint, ComponentConstraintsOp
from creo_mechdog.server_parts import tools_model_io


class TestBug339SketchRigidAndAreaDrift(unittest.TestCase):
    def test_normalize_solver_receipt_preserves_rigid_solve(self) -> None:
        raw = {
            "requested": "auto",
            "used": "coordinates",
            "selection_reason": "unconstrained_coordinate_profile",
            "stages": {"section_regenerate": 0},
            "completed": True,
            "recovered": False,
            "rigid_solve": {
                "attempted": True,
                "succeeded": True,
                "code": 0,
                "pinned_origin_retry": True,
                "error_messages": [],
            },
        }
        norm = normalize_solver_receipt(raw)
        assert norm is not None
        self.assertEqual(norm["rigid_solve"]["succeeded"], True)
        self.assertEqual(norm["rigid_solve"]["pinned_origin_retry"], True)
        self.assertIn("worst_entity", COMPACT_GEOMETRY_DEVIATION_KEYS)

    def test_section_area_agreement_warns_above_005_pct(self) -> None:
        inputs = [
            {
                "op": "sketch",
                "label": "b7_n7",
                "plane": "XY",
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [0, 0], "max": [100, 100]},
                ],
            }
        ]
        # Analytic area = 10000 mm2; kernel area = 9990 mm2 -> -0.10% (>0.05%, <=0.5%)
        result = {
            "operations": [
                {
                    "op": "sketch",
                    "label": "b7_n7",
                    "native_section": {
                        "available": True,
                        "solved_section_area_mm2": 9990.0,
                    },
                }
            ]
        }
        annotate_profiles(result, inputs)
        agreement = result["operations"][0]["section_area_agreement"]
        self.assertEqual(agreement["status"], "ok")
        self.assertEqual(agreement["severity"], "warning")
        self.assertIn("warning", agreement)
        codes = [w["code"] for w in result.get("warnings", [])]
        self.assertIn("SKETCH_AREA_DRIFT_WARNING", codes)


class TestBug340ReadonlyRecoveryGuidance(unittest.TestCase):
    def test_dry_run_readonly_failure_does_not_claim_protected(self) -> None:
        manifest = {
            "status": "failed",
            "result": {
                "success": False,
                "readonly": True,
                "model_unchanged": True,
                "rollback_succeeded": False,
                "failed_stage": "execute_chamfer",
                "terminal_effect": {
                    "managed_model": {"effect": "no_effect", "reason": "readonly_job"}
                },
            },
        }
        ensure_rollback_status(manifest)
        ensure_native_outcome(manifest)
        guidance = manifest.get("recovery_guidance", "")
        self.assertIn("NOT protected", guidance)
        self.assertNotIn("the model is still protected", guidance)
        self.assertNotIn('creo_reconcile_model(mode="apply"', guidance)

    def test_write_failure_without_rollback_still_warns_protected(self) -> None:
        manifest = {
            "status": "failed",
            "result": {
                "success": False,
                "readonly": False,
                "rollback_succeeded": False,
                "rollback_code": -1,
                "failed_stage": "execute_extrude",
            },
        }
        ensure_rollback_status(manifest)
        ensure_native_outcome(manifest)
        guidance = manifest.get("recovery_guidance", "")
        self.assertIn("still protected", guidance)
        self.assertIn('creo_reconcile_model(mode="inspect"', guidance)


class TestFeat224DisconnectedLumps(unittest.TestCase):
    def test_body_counts_preserves_lump_fields_and_legacy_omits(self) -> None:
        legacy = {
            "objects": 1,
            "records": 1,
            "active": 1,
            "with_material": 1,
            "without_material": 0,
        }
        out_legacy = body_counts(legacy)
        assert out_legacy is not None
        self.assertNotIn("connected_lumps", out_legacy)

        modern = {
            **legacy,
            "connected_lumps": 2,
            "connected_shells": 2,
            "disconnected_lump_detected": True,
        }
        out_modern = body_counts(modern)
        assert out_modern is not None
        self.assertEqual(out_modern["connected_lumps"], 2)
        self.assertEqual(out_modern["connected_shells"], 2)
        self.assertTrue(out_modern["disconnected_lump_detected"])

    def test_annotate_disconnected_lumps_emits_warning(self) -> None:
        result = {
            "operations": [
                {
                    "op": "extrude",
                    "label": "wing_boss",
                    "connectivity": {
                        "lumps_before": 1,
                        "lumps_after": 2,
                        "disconnected_lump_detected": True,
                        "new_disconnected_lump": True,
                    },
                }
            ]
        }
        annotate_disconnected_lumps(result)
        codes = [w["code"] for w in result.get("warnings", [])]
        self.assertIn("DISCONNECTED_LUMP_DETECTED", codes)


class TestFeat225LockConstraintAlias(unittest.TestCase):
    def test_lock_and_fixed_allowed_without_references(self) -> None:
        c_lock = AssemblyConstraint.model_validate({"type": "lock"})
        self.assertEqual(c_lock.type, "lock")
        self.assertIsNone(c_lock.assembly_reference)

        op = ComponentConstraintsOp.model_validate(
            {
                "op": "component_constraints",
                "component": "body2_1",
                "constraints": [{"type": "lock"}],
            }
        )
        self.assertEqual(len(op.constraints), 1)
        self.assertEqual(op.constraints[0].type, "lock")

    def test_lock_rejects_nonzero_offset(self) -> None:
        with self.assertRaises(ValueError):
            AssemblyConstraint.model_validate({"type": "lock", "offset": 5.0})

    def test_mate_still_requires_references(self) -> None:
        with self.assertRaises(ValueError):
            AssemblyConstraint.model_validate({"type": "mate"})


class TestFeat226CompactExportAndInspect(unittest.TestCase):
    def test_creo_export_model_summary_projection(self) -> None:
        fake_payload = {
            "job_id": "abc123",
            "status": "succeeded",
            "model_id": "m1",
            "result": {
                "success": True,
                "preview": {"status": "written", "path": "jobs/abc123/output/part.jpg"},
                "operations": [
                    {
                        "op": "export",
                        "format": "jpeg",
                        "path": "jobs/abc123/output/part.jpg",
                        "bytes": 42000,
                        "effective_zoom": 1.8,
                        "aspect_crop_applied": False,
                    }
                ],
                "inspection": {"surfaces": [{"id": i} for i in range(200)]},
            },
        }
        with patch.object(
            tools_model_io._facade, "invoke", new=AsyncMock(return_value=fake_payload)
        ):
            summary = asyncio.run(
                tools_model_io.creo_export_model(
                    model_id="m1", format="jpeg", response_detail="summary"
                )
            )
        self.assertEqual(summary["preview"]["path"], "jobs/abc123/output/part.jpg")
        self.assertEqual(summary["export"]["bytes"], 42000)
        self.assertNotIn("inspection", summary)
        self.assertNotIn("result", summary)

    def test_inspect_page_include_summary_false_and_fields_decoupled_cursor(self) -> None:
        model = {
            "model_id": "a" * 32,
            "model_name": "test_part",
            "revision": 1,
            "status": "ready",
            "model_type": "part",
            "inspection": {
                "model_type": "part",
                "has_solid": True,
                "volume_mm3": 1000.0,
                "edges": [
                    {"id": i, "type_name": "line", "length_mm": float(i), "midpoint_mm": [0, 0, 0]}
                    for i in range(1, 7)
                ],
                "surfaces": [],
                "features": [],
                "bodies": [],
            },
        }
        page1 = inspect_page(
            model,
            detail="full",
            section="edges",
            limit=2,
            fields=["id", "length_mm"],
            include_summary=False,
        )
        self.assertNotIn("inspection", page1)
        self.assertNotIn("sections_available", page1)
        self.assertEqual(page1["returned_count"], 2)
        self.assertIsNotNone(page1["next_cursor"])

        # Changing `fields` on page 2 MUST NOT invalidate cursor (FEAT-226)
        page2 = inspect_page(
            model,
            detail="full",
            section="edges",
            limit=2,
            cursor=page1["next_cursor"],
            fields=["id", "type_name", "midpoint_mm"],
            include_summary=False,
        )
        self.assertEqual(page2["returned_count"], 2)
        self.assertEqual(page2["data"]["edges"][0]["id"], 3)
        self.assertIn("type_name", page2["data"]["edges"][0])
        self.assertNotIn("length_mm", page2["data"]["edges"][0])


if __name__ == "__main__":
    unittest.main()
