"""Offline unit tests and 500-entry benchmarks for FEAT-113 query_index."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import bridge
from creo_mechdog import generic_bridge, model_registry, query_index


def _should_enforce_wall_clock_bench() -> bool:
    if os.environ.get("CREO_MCP_SKIP_PERF_BENCH", "").strip().lower() in ("1", "true", "yes"):
        return False
    return os.environ.get("CREO_MCP_ENFORCE_PERF_BENCH", "").strip().lower() in (
        "1",
        "true",
        "yes",
    )


def _make_model_record(
    model_id: str, index: int, *, status: str = "ready", archived: bool = False
) -> dict:
    record = {
        "model_id": model_id,
        "model_name": f"part_{index:04d}",
        "model_type": "part",
        "status": status,
        "revision": index + 1,
        "created_at": "2026-12-01T00:00:00+00:00",
        "updated_at": f"2026-12-01T00:{index % 60:02d}:00+00:00",
        "part_file": f"models/{model_id}/output/part_{index:04d}.prt.1",
        "part_sha256": f"{index:064x}",
        "inspection_summary": {
            "healthy": True,
            "has_solid": True,
            "model_type": "part",
            "volume_mm3": 1000.0 + index,
            "total_surface_area_mm2": 600.0 + index,
            "bounding_box_mm": [[0.0, 0.0, 0.0], [10.0, 10.0, 10.0]],
            "counts": {"features": 3, "surfaces": 6, "edges": 12, "bodies": 1},
            "inspection_available": True,
            "surface_areas_available": True,
            "surface_areas_state": "complete",
        },
        "aliases_ref": {
            "file": f"models/{model_id}/details/aliases.json",
            "sha256": "a" * 64,
            "bytes": 64,
        },
        "inspection_ref": {
            "file": f"models/{model_id}/details/inspection.json",
            "sha256": "b" * 64,
            "bytes": 128,
        },
    }
    if archived:
        record["archived"] = True
        record["archived_at"] = "2026-12-02T00:00:00+00:00"
    return record


def _make_job_record(job_id: str, index: int, *, status: str = "succeeded") -> dict:
    return {
        "job_id": job_id,
        "kind": "generic",
        "model_id": f"{index + 1:032x}",
        "status": status,
        "stage": "verified" if status == "succeeded" else "execute",
        "revision": index + 1,
        "created_at": "2026-12-01T00:00:00+00:00",
        "started_at": "2026-12-01T00:00:01+00:00",
        "finished_at": "2026-12-01T00:00:05+00:00",
        "message": f"Job {index:04d} finished with status={status}",
        "operations": [{"op": "sketch", "label": f"sk_{i}"} for i in range(4)],
        "result": {
            "success": status == "succeeded",
            "toolkit_code": 0 if status == "succeeded" else -1,
            "saved_file_reloaded_and_verified": status == "succeeded",
            "operations": [{"op": "sketch", "index": 0, "succeeded": status == "succeeded"}],
        },
    }


class QueryIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        query_index.clear_memory_cache()
        self.tmp = tempfile.TemporaryDirectory(prefix="feat113_index_")
        self.root = Path(self.tmp.name)
        self.models_dir = self.root / "models"
        self.jobs_dir = self.root / "jobs"
        self.models_dir.mkdir()
        self.jobs_dir.mkdir()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(query_index.clear_memory_cache)
        for patcher in (
            patch.object(bridge, "ROOT", self.root),
            patch.object(bridge, "JOBS", self.jobs_dir),
            patch.object(generic_bridge, "MODELS", self.models_dir),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _write_raw_model(self, model_id: str, payload: str | dict, mtime: float) -> Path:
        folder = self.models_dir / model_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "model.json"
        text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
        path.write_text(text, encoding="utf-8")
        os.utime(path, (mtime, mtime))
        return path

    def _write_raw_job(self, job_id: str, payload: str | dict, mtime: float) -> Path:
        folder = self.jobs_dir / job_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "job.json"
        text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
        path.write_text(text, encoding="utf-8")
        os.utime(path, (mtime, mtime))
        return path

    def test_models_index_hit_avoids_rereading_and_matches_full_scan(self) -> None:
        base_mtime = time.time() - 100.0
        for idx in range(18):
            mid = f"{idx + 1:032x}"
            if idx == 5:
                self._write_raw_model(mid, "{broken json", base_mtime + idx)
            else:
                status = "failed" if idx % 4 == 0 else "ready"
                archived = idx % 6 == 0
                self._write_raw_model(
                    mid,
                    _make_model_record(mid, idx, status=status, archived=archived),
                    base_mtime + idx,
                )

        baseline = query_index.load_model_summaries(
            self.models_dir, bridge.read_json, use_index=False
        )
        # First indexed call populates _query_index.json
        indexed_first = query_index.load_model_summaries(
            self.models_dir, bridge.read_json, use_index=True
        )
        self.assertEqual(indexed_first, baseline)
        self.assertTrue((self.models_dir / query_index.INDEX_FILENAME).is_file())

        # Warm disk index hit (memory cache cleared) must read 0 model.json files
        query_index.clear_memory_cache()
        read_calls = 0
        orig_read_json = bridge.read_json

        def counting_reader(path: Path) -> dict:
            nonlocal read_calls
            read_calls += 1
            return orig_read_json(path)

        with patch.object(bridge, "read_json", side_effect=counting_reader):
            page1 = generic_bridge.list_models(limit=5)
            page2 = generic_bridge.list_models(limit=5, cursor=page1["next_cursor"])
            archived_only = generic_bridge.list_models(limit=20, status="archived")
            include_archived_items: list[dict] = []
            cur = None
            while True:
                pg = generic_bridge.list_models(limit=20, include_archived=True, cursor=cur)
                include_archived_items.extend(pg["models"])
                cur = pg["next_cursor"]
                if cur is None:
                    break
            status_view = generic_bridge.list_models(limit=20, detail="status")

        self.assertEqual(read_calls, 0)
        self.assertEqual(len(page1["models"]), 5)
        self.assertTrue(len(page2["models"]) > 0)
        self.assertTrue(all(m.get("archived") is True for m in archived_only["models"]))
        self.assertEqual(len(include_archived_items), len(baseline))
        self.assertEqual(
            [m["model_id"] for m in status_view["models"]],
            [m["model_id"] for m in baseline if not m.get("archived")],
        )

    def test_models_incremental_refresh_external_edit_add_delete_and_corrupt_rebuild(self) -> None:
        base_mtime = time.time() - 50.0
        mid1 = "1" * 32
        self._write_raw_model(mid1, _make_model_record(mid1, 1), base_mtime)
        first = generic_bridge.list_models(limit=10)
        self.assertEqual(first["models"][0]["revision"], 2)

        # 1. Incremental hook via model_registry.write_model
        mid2 = "2" * 32
        dir2 = self.models_dir / mid2
        dir2.mkdir()
        rec2 = _make_model_record(mid2, 2)
        rec2.pop("inspection_ref", None)
        rec2.pop("aliases_ref", None)
        model_registry.write_model(dir2, rec2)
        index_data = json.loads(
            (self.models_dir / query_index.INDEX_FILENAME).read_text(encoding="utf-8")
        )
        self.assertIn(mid2, index_data["entries"])
        self.assertEqual(index_data["entries"][mid2]["summary"]["revision"], 3)

        # 2. External manual add + external same-size edit within racy window
        mid3 = "3" * 32
        rec3 = _make_model_record(mid3, 3)
        path3 = self._write_raw_model(mid3, rec3, time.time())
        listed = generic_bridge.list_models(limit=10)
        self.assertIn(mid3, [m["model_id"] for m in listed["models"]])

        rec3_edited = dict(rec3, revision=9)
        path3.write_text(json.dumps(rec3_edited, ensure_ascii=False), encoding="utf-8")
        listed_after_edit = generic_bridge.list_models(limit=10)
        by_id = {m["model_id"]: m for m in listed_after_edit["models"]}
        self.assertEqual(by_id[mid3]["revision"], 9)

        # 3. External deletion self-heals and prunes stale entry
        shutil.rmtree(self.models_dir / mid2)
        listed_after_del = generic_bridge.list_models(limit=10)
        self.assertNotIn(mid2, [m["model_id"] for m in listed_after_del["models"]])
        index_data = json.loads(
            (self.models_dir / query_index.INDEX_FILENAME).read_text(encoding="utf-8")
        )
        self.assertNotIn(mid2, index_data["entries"])

        # 4. Corrupt index and schema mismatch fall back & rebuild cleanly
        index_path = self.models_dir / query_index.INDEX_FILENAME
        for bad_content in (
            "{not json",
            "[]",
            json.dumps({"schema_version": 999, "kind": "models", "entries": {}}),
        ):
            query_index.clear_memory_cache()
            index_path.write_text(bad_content, encoding="utf-8")
            rebuilt = generic_bridge.list_models(limit=10)
            self.assertEqual({m["model_id"] for m in rebuilt["models"]}, {mid1, mid3})
            repaired = json.loads(index_path.read_text(encoding="utf-8"))
            self.assertEqual(repaired["schema_version"], query_index.INDEX_SCHEMA_VERSION)
            self.assertIn(mid1, repaired["entries"])
            self.assertIn(mid3, repaired["entries"])

    def test_jobs_index_hit_active_live_external_edit_delete_and_corrupt_rebuild(self) -> None:
        base_mtime = time.time() - 100.0
        for idx in range(10):
            jid = f"{idx + 1:032x}"
            status = "failed" if idx % 3 == 0 else "succeeded"
            self._write_raw_job(jid, _make_job_record(jid, idx, status=status), base_mtime + idx)

        active_id = "f" * 32
        active_record = _make_job_record(active_id, 99, status="running")
        active_record["created_at"] = bridge.now()
        active_path = self._write_raw_job(active_id, active_record, base_mtime + 50.0)
        (active_path.parent / "native.log").write_text("PHASE=sketch_init\n", encoding="utf-8")

        with patch.object(bridge, "config", return_value={"generic_timeout_seconds": 600}):
            initial = bridge.list_jobs(limit=20, detail="compact")
            self.assertEqual(initial[0]["job_id"], active_id)
            self.assertEqual(initial[0]["stage"], "sketch_init")

            # Update native.log on the running job; clear memory cache to exercise disk index
            (active_path.parent / "native.log").write_text(
                "PHASE=extrude_regen\n", encoding="utf-8"
            )
            query_index.clear_memory_cache()

            orig_read_json = bridge.read_json
            read_paths: list[str] = []

            def tracking_read_json(path: Path) -> dict:
                read_paths.append(path.parent.name)
                return orig_read_json(path)

            with patch.object(bridge, "read_json", side_effect=tracking_read_json):
                warm = bridge.list_jobs(limit=20, detail="compact")

            # Terminal jobs were served from disk index (0 reads); active job stayed live
            self.assertEqual(read_paths, [active_id])
            self.assertEqual(warm[0]["stage"], "extrude_regen")
            self.assertEqual(warm[1:], initial[1:])

        # Transition active job via bridge.write_json -> incremental hook marks it cacheable
        done_manifest = _make_job_record(active_id, 99, status="succeeded")
        bridge.write_json(active_path, done_manifest)
        time.sleep(0.05)
        query_index.clear_memory_cache()

        read_paths.clear()
        with patch.object(bridge, "read_json", side_effect=tracking_read_json):
            all_warm = bridge.list_jobs(limit=20, detail="compact")
        self.assertEqual(read_paths, [])
        self.assertEqual(all_warm[0]["status"], "succeeded")

        # External deletion + corrupt index rebuild
        deleted_id = f"{1:032x}"
        shutil.rmtree(self.jobs_dir / deleted_id)
        index_path = self.jobs_dir / query_index.INDEX_FILENAME
        index_path.write_text("{corrupt", encoding="utf-8")
        query_index.clear_memory_cache()
        rebuilt = bridge.list_jobs(limit=20, detail="compact")
        self.assertEqual(len(rebuilt), 10)
        self.assertNotIn(deleted_id, [j["job_id"] for j in rebuilt])
        repaired = json.loads(index_path.read_text(encoding="utf-8"))
        self.assertEqual(repaired["schema_version"], query_index.INDEX_SCHEMA_VERSION)
        self.assertNotIn(deleted_id, repaired["entries"])

        # detail="full" preserves full job contract
        full_jobs = bridge.list_jobs(limit=2, detail="full")
        self.assertEqual(len(full_jobs), 2)
        self.assertIn("operations", full_jobs[0])

    def _measure_reads_and_index_loads(self, fn):
        orig_read_json = bridge.read_json
        orig_json_load = json.load
        target_reads = 0
        index_loads = 0

        def counting_read_json(path: Path) -> dict:
            nonlocal target_reads
            target_reads += 1
            return orig_read_json(path)

        def counting_json_load(stream, *args, **kwargs):
            nonlocal index_loads
            if Path(str(getattr(stream, "name", ""))).name == query_index.INDEX_FILENAME:
                index_loads += 1
            return orig_json_load(stream, *args, **kwargs)

        with (
            patch.object(bridge, "read_json", side_effect=counting_read_json),
            patch.object(query_index.json, "load", side_effect=counting_json_load),
        ):
            result = fn()
        return result, target_reads, index_loads

    def test_500_entries_benchmark_models_and_jobs(self) -> None:
        count = 500
        base_mtime = time.time() - 600.0
        for idx in range(count):
            mid = f"{idx + 1:032x}"
            self._write_raw_model(mid, _make_model_record(mid, idx), base_mtime + idx * 0.5)
            jid = f"{idx + 1001:032x}"
            status = "failed" if idx % 10 == 0 else "succeeded"
            self._write_raw_job(
                jid, _make_job_record(jid, idx, status=status), base_mtime + idx * 0.5
            )

        # --- Models 500-entry benchmark ---
        t0 = time.perf_counter()
        unindexed_models, models_full_reads, _ = self._measure_reads_and_index_loads(
            lambda: query_index.load_model_summaries(
                self.models_dir, bridge.read_json, use_index=False
            )
        )
        t_models_full_scan = time.perf_counter() - t0

        # Cold index build
        query_index.load_model_summaries(self.models_dir, bridge.read_json, use_index=True)
        # Warm disk index hit
        query_index.clear_memory_cache()
        t0 = time.perf_counter()
        disk_indexed_models, models_disk_reads, models_disk_index_loads = (
            self._measure_reads_and_index_loads(
                lambda: query_index.load_model_summaries(
                    self.models_dir, bridge.read_json, use_index=True
                )
            )
        )
        t_models_disk_hit = time.perf_counter() - t0

        # Warm memory index hit
        t0 = time.perf_counter()
        mem_indexed_models, models_mem_reads, models_mem_index_loads = (
            self._measure_reads_and_index_loads(
                lambda: query_index.load_model_summaries(
                    self.models_dir, bridge.read_json, use_index=True
                )
            )
        )
        t_models_mem_hit = time.perf_counter() - t0

        self.assertEqual(len(unindexed_models), count)
        self.assertEqual(disk_indexed_models, unindexed_models)
        self.assertEqual(mem_indexed_models, unindexed_models)
        self.assertEqual(models_full_reads, count)
        self.assertEqual(models_disk_reads, 0)
        self.assertEqual(models_disk_index_loads, 1)
        self.assertEqual(models_mem_reads, 0)
        self.assertEqual(models_mem_index_loads, 0)

        # --- Jobs 500-entry benchmark (top 50 compact items) ---
        t0 = time.perf_counter()
        unindexed_jobs, jobs_full_reads, _ = self._measure_reads_and_index_loads(
            lambda: query_index.load_compact_jobs(
                self.jobs_dir,
                limit=50,
                get_job_fn=lambda jid: bridge.get_job(jid, detail="compact"),
                terminal_statuses=bridge.TERMINAL_JOB_STATUSES,
                use_index=False,
            )
        )
        t_jobs_full_scan = time.perf_counter() - t0

        # Populate index
        bridge.list_jobs(limit=50, detail="compact")
        query_index.clear_memory_cache()
        t0 = time.perf_counter()
        disk_indexed_jobs, jobs_disk_reads, jobs_disk_index_loads = (
            self._measure_reads_and_index_loads(
                lambda: bridge.list_jobs(limit=50, detail="compact")
            )
        )
        t_jobs_disk_hit = time.perf_counter() - t0

        t0 = time.perf_counter()
        mem_indexed_jobs, jobs_mem_reads, jobs_mem_index_loads = (
            self._measure_reads_and_index_loads(
                lambda: bridge.list_jobs(limit=50, detail="compact")
            )
        )
        t_jobs_mem_hit = time.perf_counter() - t0

        self.assertEqual(len(unindexed_jobs), 50)
        self.assertEqual(disk_indexed_jobs, unindexed_jobs)
        self.assertEqual(mem_indexed_jobs, unindexed_jobs)
        self.assertEqual(jobs_full_reads, 50)
        self.assertEqual(jobs_disk_reads, 0)
        self.assertEqual(jobs_disk_index_loads, 1)
        self.assertEqual(jobs_mem_reads, 0)
        self.assertEqual(jobs_mem_index_loads, 0)

        if _should_enforce_wall_clock_bench():
            self.assertLess(t_models_disk_hit, t_models_full_scan * 0.5)
            self.assertLess(t_models_mem_hit, t_models_full_scan * 0.5)
            self.assertLess(t_jobs_disk_hit, t_jobs_full_scan * 0.9)
            self.assertLess(t_jobs_mem_hit, t_jobs_full_scan * 0.9)

        print(
            f"\n[FEAT-113 benchmark 500 entries] "
            f"models: full={t_models_full_scan * 1000:.2f}ms (reads={models_full_reads}) "
            f"disk_hit={t_models_disk_hit * 1000:.2f}ms "
            f"(reads={models_disk_reads}, idx_loads={models_disk_index_loads}, "
            f"{t_models_full_scan / max(t_models_disk_hit, 1e-9):.1f}x), "
            f"mem_hit={t_models_mem_hit * 1000:.2f}ms "
            f"(reads={models_mem_reads}, idx_loads={models_mem_index_loads}, "
            f"{t_models_full_scan / max(t_models_mem_hit, 1e-9):.1f}x) | "
            f"jobs(limit=50): full={t_jobs_full_scan * 1000:.2f}ms (reads={jobs_full_reads}) "
            f"disk_hit={t_jobs_disk_hit * 1000:.2f}ms "
            f"(reads={jobs_disk_reads}, idx_loads={jobs_disk_index_loads}, "
            f"{t_jobs_full_scan / max(t_jobs_disk_hit, 1e-9):.1f}x), "
            f"mem_hit={t_jobs_mem_hit * 1000:.2f}ms "
            f"(reads={jobs_mem_reads}, idx_loads={jobs_mem_index_loads}, "
            f"{t_jobs_full_scan / max(t_jobs_mem_hit, 1e-9):.1f}x)"
        )

    def test_benchmark_env_toggle_and_slow_stat_determinism(self) -> None:
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CREO_MCP_ENFORCE_PERF_BENCH", None)
            os.environ.pop("CREO_MCP_SKIP_PERF_BENCH", None)
            self.assertFalse(_should_enforce_wall_clock_bench())

        with patch.dict(
            os.environ,
            {"CREO_MCP_ENFORCE_PERF_BENCH": "1"},
            clear=False,
        ):
            os.environ.pop("CREO_MCP_SKIP_PERF_BENCH", None)
            self.assertTrue(_should_enforce_wall_clock_bench())

        with patch.dict(
            os.environ,
            {
                "CREO_MCP_ENFORCE_PERF_BENCH": "1",
                "CREO_MCP_SKIP_PERF_BENCH": "1",
            },
            clear=False,
        ):
            self.assertFalse(_should_enforce_wall_clock_bench())

        base_mtime = time.time() - 100.0
        for idx in range(20):
            jid = f"{idx + 2001:032x}"
            self._write_raw_job(jid, _make_job_record(jid, idx), base_mtime + idx)

        baseline = query_index.load_compact_jobs(
            self.jobs_dir,
            limit=5,
            get_job_fn=lambda jid: bridge.get_job(jid, detail="compact"),
            terminal_statuses=bridge.TERMINAL_JOB_STATUSES,
            use_index=False,
        )
        # Populate index
        bridge.list_jobs(limit=5, detail="compact")
        query_index.clear_memory_cache()

        orig_stat = os.stat

        def slow_stat(path, *args, **kwargs):
            time.sleep(0.001)
            return orig_stat(path, *args, **kwargs)

        with patch.object(query_index.os, "stat", side_effect=slow_stat):
            disk_items, disk_reads, disk_loads = self._measure_reads_and_index_loads(
                lambda: bridge.list_jobs(limit=5, detail="compact")
            )
            mem_items, mem_reads, mem_loads = self._measure_reads_and_index_loads(
                lambda: bridge.list_jobs(limit=5, detail="compact")
            )

        self.assertEqual(disk_items, baseline)
        self.assertEqual(mem_items, baseline)
        self.assertEqual(disk_reads, 0)
        self.assertEqual(disk_loads, 1)
        self.assertEqual(mem_reads, 0)
        self.assertEqual(mem_loads, 0)


if __name__ == "__main__":
    unittest.main()
