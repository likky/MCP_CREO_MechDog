"""BUG-305: a failed job receipt must not claim "rollback failed" while also
claiming the failed model is cleaned up.

The 2026-12-16 Creo 10 feedback (360-circle tangent-profile helical sweep job,
``sweep:thread_360_c0``, feature_status=6) delivered ``rollback_succeeded=false``
next to ``failed_model_cleanup.status=erased``. The boolean is native's report
default meaning "the saved checkpoint was not restored and verified" — for a
new model there is no checkpoint, so the restore never ran — while the cleanup
had already erased the job-created orphan and verified its absence. A caller
reading only the boolean concluded "the rollback failed", i.e. residue or a
damaged model.

The projection under test never rewrites ``rollback_succeeded`` or the cleanup
receipt (BUG-012/BUG-096 stay closed): it adds ``cleanup_compensated`` and a
``cleanup_compensation_note`` so the two statements read consistently, and the
compact/summary views keep the failure reason and location
(``message`` / ``failed_stage`` / ``failed_operation``).

All Creo behaviour is simulated with plain dicts; nothing here touches a real
session or model.
"""

from __future__ import annotations

import copy
import unittest

import bridge
from creo_mechdog import failed_model_cleanup, rollback_status


def erased_receipt(**overrides) -> dict:
    """The proven shape: this job's own orphan was erased and absence-verified."""
    value = {
        "attempted": True,
        "status": "erased",
        "reason": "cleaned",
        "erase_code": 0,
        "absence_verified": True,
    }
    value.update(overrides)
    return value


def kept_receipt() -> dict:
    """The safety veto shape: the same-name object is kept, residue is possible."""
    return {
        "attempted": True,
        "status": "skipped",
        "reason": "user_modified",
        "erase_code": None,
        "absence_verified": False,
    }


def no_orphan_receipt() -> dict:
    """The none-needed shape: nothing was left behind and the queries proved it."""
    return {
        "attempted": True,
        "status": "skipped",
        "reason": "no_orphan_created",
        "erase_code": None,
        "absence_verified": True,
    }


def sweep_failure_manifest(receipt: dict | None = None, **result_overrides) -> dict:
    """The reported BUG-305 shape: failed 360-circle sweep on a new model.

    ``failed_stage``/``failure_phase``/``failed_operation_index`` are the
    manifest-level failure coordinates ``jobs_view`` stamps at readout.
    """
    result = {
        "success": False,
        "toolkit_code": -1,
        "message": "Helical sweep regeneration failed (feature_status=6)",
        "failed_stage": "regenerate",
        "failed_operation_index": 0,
        "failed_operation": {
            "index": 0,
            "op": "helical_sweep",
            "label": "sweep:thread_360_c0",
            "stage": "regenerate",
            "code": 6,
            "message": "Regeneration failed for feature sweep:thread_360_c0",
        },
        "rollback_succeeded": False,
        "failed_model_cleanup": erased_receipt() if receipt is None else receipt,
    }
    result.update(result_overrides)
    return {
        "job_id": "c" * 32,
        "kind": "generic",
        "model_id": "d" * 32,
        "status": "failed",
        "stage": "regenerate",
        "message": "Helical sweep regeneration failed (feature_status=6)",
        "failure_phase": "regenerate",
        "failed_stage": "regenerate",
        "failed_operation_index": 0,
        "operations": [{"op": "helical_sweep", "label": "sweep:thread_360_c0"}],
        "result": result,
    }


def normalize(manifest: dict) -> dict:
    """The exact terminal-readout order used by ``jobs_view`` (bridge.get_job)."""
    failed_model_cleanup.ensure_terminal_receipt(manifest)
    rollback_status.ensure_rollback_status(manifest)
    rollback_status.ensure_native_outcome(manifest)
    failed_model_cleanup.ensure_cleanup_compensation(manifest)
    return manifest


class ConsistencyProjectionTests(unittest.TestCase):
    def test_erased_cleanup_names_compensation_without_rewriting_rollback(self):
        result = normalize(sweep_failure_manifest())["result"]
        # BUG-012/BUG-096: the legacy rollback statement keeps its delivered
        # meaning and value; the residue statement is a separate new field.
        self.assertIs(result["rollback_succeeded"], False)
        self.assertEqual(result["rollback_status"], rollback_status.ROLLBACK_NOT_ATTEMPTED)
        self.assertIs(result["cleanup_compensated"], True)
        note = result["cleanup_compensation_note"]
        self.assertIn("cleanup_compensated=true", note)
        self.assertIn("not a residue statement", note)
        self.assertIn("never rewritten", note)
        self.assertIn("not_attempted", note)
        self.assertIn("absence_verified=true", note)
        self.assertIn("failed_model_cleanup", note)

    def test_the_failure_reason_and_location_are_untouched(self):
        result = normalize(sweep_failure_manifest())["result"]
        self.assertEqual(result["failed_stage"], "regenerate")
        self.assertEqual(result["message"], "Helical sweep regeneration failed (feature_status=6)")
        self.assertEqual(result["failed_operation"]["label"], "sweep:thread_360_c0")
        self.assertEqual(result["failed_operation_index"], 0)
        # A compensated cleanup is a known end state, so the receipt must not
        # also ask for reconciliation of an "unverified" model state.
        self.assertNotIn("recovery_guidance", result)

    def test_compact_keeps_the_consistent_tail_and_the_failure_reason(self):
        compact = bridge.compact_job(copy.deepcopy(normalize(sweep_failure_manifest())))
        result = compact["result"]
        self.assertIs(result["rollback_succeeded"], False)
        self.assertIs(result["cleanup_compensated"], True)
        self.assertIn("cleanup_compensation_note", result)
        self.assertEqual(result["failed_stage"], "regenerate")
        self.assertEqual(result["message"], "Helical sweep regeneration failed (feature_status=6)")
        self.assertEqual(result["failed_operation"]["label"], "sweep:thread_360_c0")
        self.assertEqual(compact["failed_stage"], "regenerate")

    def test_summary_keeps_the_consistent_tail_and_the_failure_reason(self):
        summary = bridge.summary_job(copy.deepcopy(normalize(sweep_failure_manifest())))
        result = summary["result"]
        self.assertIs(result["rollback_succeeded"], False)
        self.assertIs(result["cleanup_compensated"], True)
        self.assertIn("cleanup_compensation_note", result)
        self.assertEqual(result["message"], "Helical sweep regeneration failed (feature_status=6)")
        self.assertEqual(summary["message"], "Helical sweep regeneration failed (feature_status=6)")
        self.assertEqual(summary["failed_stage"], "regenerate")

    def test_sections_projection_never_drops_the_consistency_fields(self):
        projected = bridge.compact_job(
            copy.deepcopy(normalize(sweep_failure_manifest())), sections=[]
        )
        result = projected["result"]
        for key in (
            "rollback_succeeded",
            "cleanup_compensated",
            "cleanup_compensation_note",
            "failed_stage",
            "message",
        ):
            with self.subTest(key=key):
                self.assertIn(key, result)


class NoOverclaimTests(unittest.TestCase):
    def test_vetoed_cleanup_claims_no_compensation(self):
        result = normalize(sweep_failure_manifest(kept_receipt()))["result"]
        self.assertNotIn("cleanup_compensated", result)
        self.assertNotIn("cleanup_compensation_note", result)
        self.assertIs(result["rollback_succeeded"], False)
        self.assertEqual(result["failed_model_cleanup"]["reason"], "user_modified")

    def test_absence_unverified_erase_never_claims_compensation(self):
        # A bare erase code without the absence queries proves nothing; the
        # contract breaks down to invalid_receipt and no claim is made.
        broken = erased_receipt(absence_verified=False)
        result = normalize(sweep_failure_manifest(broken))["result"]
        self.assertEqual(result["failed_model_cleanup"]["reason"], "invalid_receipt")
        self.assertNotIn("cleanup_compensated", result)

    def test_none_needed_cleanup_is_compensated(self):
        result = normalize(sweep_failure_manifest(no_orphan_receipt()))["result"]
        self.assertIs(result["cleanup_compensated"], True)
        self.assertIn("cleanup_compensation_note", result)

    def test_verified_restore_needs_no_note(self):
        result = normalize(sweep_failure_manifest(erased_receipt(), rollback_succeeded=True))[
            "result"
        ]
        self.assertIs(result["cleanup_compensated"], True)
        self.assertNotIn("cleanup_compensation_note", result)

    def test_unknown_outcome_jobs_keep_their_unknown_verdicts(self):
        manifest = sweep_failure_manifest()
        manifest["status"] = "unknown_outcome"
        normalize(manifest)
        # BUG-114: an unreadable outcome is never rewritten by a read
        # projection, so no residue claim is made here either.
        self.assertNotIn("cleanup_compensated", manifest["result"])

    def test_non_terminal_jobs_are_untouched(self):
        for status in ("succeeded", "running", "queued"):
            manifest = sweep_failure_manifest()
            manifest["status"] = status
            failed_model_cleanup.ensure_cleanup_compensation(manifest)
            with self.subTest(status=status):
                self.assertNotIn("cleanup_compensated", manifest["result"])

    def test_missing_result_is_untouched(self):
        manifest = {"status": "failed", "kind": "generic"}
        failed_model_cleanup.ensure_cleanup_compensation(manifest)
        self.assertNotIn("result", manifest)


if __name__ == "__main__":
    unittest.main()
