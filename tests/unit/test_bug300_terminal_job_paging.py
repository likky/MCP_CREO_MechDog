"""BUG-300: terminal job paging must survive per-read view decoration drift.

``bridge.get_job`` synthesizes ``native_progress`` (wall-clock ``log_age_seconds``
/ ``idle_seconds`` from ``native_stage.stall_report``), ``native_log_tail`` and
friends on every read. The cursor snapshot used to hash the whole decorated
manifest, so each read of a large failed job produced a different
``snapshot_hash`` and page 2+ was permanently unreachable ("Snapshot or query
changed"). The snapshot identity must cover only the persisted job record while
a real stored change still invalidates the cursor.
"""

from __future__ import annotations

import copy
import unittest

from creo_mechdog.job_pages import job_page, snapshot_fingerprint


def failed_manifest() -> dict:
    """A terminal failed generic job record with the read-time decorations."""
    return {
        "job_id": "0" * 32,
        "kind": "generic",
        "model_id": "m" * 32,
        "status": "failed",
        "revision": 1,
        "created_at": "2026-12-16T00:00:00+00:00",
        "finished_at": "2026-12-16T00:01:00+00:00",
        "operations": [{"op": "set_sketch_dimensions", "label": "edit"}],
        "result": {
            "saved_file_reloaded_and_verified": False,
            "rollback_succeeded": True,
            "aliases_ref": {"file": "a.json", "sha256": "00", "bytes": 1},
            "inspection_summary": {"volume_mm3": 1.0},
            "operations": [{"op": "set_sketch_dimensions", "execution_status": "failed"}],
        },
        "native_log_tail": "PHASE=verify_model\n",
        "native_progress": {
            "log_age_seconds": 10.0,
            "idle_seconds": 10.0,
            "stage": "verify_model",
        },
        "budgets": {"job_timeout_seconds": 600},
    }


def drift(manifest: dict, age: float) -> dict:
    """Simulate the next read's decoration values (wall clock advanced)."""
    served = copy.deepcopy(manifest)
    served["native_progress"] = {
        "log_age_seconds": age,
        "idle_seconds": age,
        "stage": "verify_model",
    }
    served["native_log_tail"] = f"PHASE=verify_model\n# read at {age}\n"
    return served


class TerminalJobPaging(unittest.TestCase):
    def test_snapshot_fingerprint_ignores_decorations_but_not_the_record(self):
        first, second = failed_manifest(), drift(failed_manifest(), 999.5)
        self.assertEqual(snapshot_fingerprint(first), snapshot_fingerprint(second))
        changed = drift(failed_manifest(), 999.5)
        changed["result"]["rollback_succeeded"] = False
        self.assertNotEqual(snapshot_fingerprint(first), snapshot_fingerprint(changed))

    def test_cursor_survives_read_decoration_drift(self):
        manifest = failed_manifest()
        first = job_page(manifest, section="result_entries", limit=1)
        self.assertFalse(first["complete"])
        self.assertIsNotNone(first["next_cursor"])
        second = job_page(
            drift(manifest, 12.345),
            section="result_entries",
            limit=1,
            cursor=first["next_cursor"],
        )
        self.assertEqual(second["offset"], 1)
        self.assertEqual(second["returned_count"], 1)

    def test_full_walk_collects_every_entry_across_drifting_reads(self):
        manifest = failed_manifest()
        collected: list[dict] = []
        cursor, age = None, 0.0
        while True:
            page = job_page(drift(manifest, age), section="result_entries", limit=2, cursor=cursor)
            collected.extend(page["data"]["result_entries"])
            cursor = page["next_cursor"]
            age += 0.001
            if not cursor:
                break
        paths = [record["path"] for record in collected]
        self.assertIn("result.rollback_succeeded", paths)
        self.assertIn("native_progress.log_age_seconds", paths)
        self.assertEqual(len(paths), len(set(paths)))

    def test_stored_change_still_invalidates_cursor(self):
        manifest = failed_manifest()
        first = job_page(manifest, section="result_entries", limit=1)
        changed = drift(manifest, 12.345)
        changed["result"]["rollback_succeeded"] = False
        with self.assertRaises(ValueError):
            job_page(changed, section="result_entries", limit=1, cursor=first["next_cursor"])


if __name__ == "__main__":
    unittest.main()
