"""Offline unit tests for the lightweight flight recorder."""

from __future__ import annotations

import json
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import bridge
from creo_mechdog import flight_recorder, generic_bridge, model_registry, worker_daemon


class FlightRecorderCoreTests(unittest.TestCase):
    def setUp(self) -> None:
        flight_recorder.clear_events()
        self.addCleanup(flight_recorder.clear_events)

    def test_ring_buffer_capacity_and_fifo_eviction(self) -> None:
        rec = flight_recorder.FlightRecorder(capacity=5)
        for idx in range(12):
            rec.record(phase=f"p_{idx}", job_id="a" * 32, duration_ms=float(idx))
        snap = rec.snapshot()
        self.assertEqual(len(snap), 5)
        self.assertEqual([ev["phase"] for ev in snap], [f"p_{i}" for i in range(7, 12)])
        self.assertEqual([ev["seq"] for ev in snap], [8, 9, 10, 11, 12])

        default = flight_recorder.FlightRecorder()
        self.assertEqual(default.capacity, flight_recorder.DEFAULT_CAPACITY)
        for idx in range(250):
            default.record(phase=f"e_{idx}")
        self.assertEqual(len(default.snapshot()), 200)
        self.assertEqual(default.snapshot()[0]["phase"], "e_50")

    def test_thread_safety_concurrent_recording(self) -> None:
        rec = flight_recorder.FlightRecorder(capacity=200)
        errors: list[BaseException] = []

        def worker(tid: int) -> None:
            try:
                for idx in range(100):
                    rec.record(
                        phase="concurrent_tick",
                        job_id=f"{tid:032x}",
                        operation="execute_plan",
                        duration_ms=float(idx),
                    )
                    if idx % 10 == 0:
                        _ = rec.snapshot(limit=20)
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(errors, [])
        snap = rec.snapshot()
        self.assertEqual(len(snap), 200)
        seqs = [ev["seq"] for ev in snap]
        self.assertEqual(len(set(seqs)), 200)
        self.assertEqual(seqs, sorted(seqs))

    def test_sanitization_and_redaction(self) -> None:
        rec = flight_recorder.FlightRecorder(capacity=10)
        event = rec.record(
            phase="channel_error\ninjected",
            job_id="b" * 32,
            note="token=super_secret_123 license=C:\\ptc\\lic.dat\r\n" + ("x" * 300),
            duration_ms=12.34567,
            toolkit_code=-4,
        )
        self.assertNotIn("\n", event["phase"])
        self.assertIn("token=[REDACTED]", event["note"])
        self.assertIn("license=[REDACTED]", event["note"])
        self.assertNotIn("super_secret_123", event["note"])
        self.assertNotIn("lic.dat", event["note"])
        self.assertLessEqual(len(event["note"]), flight_recorder.MAX_NOTE_CHARS)
        self.assertEqual(event["duration_ms"], 12.346)
        self.assertEqual(event["toolkit_code"], -4)


class FlightRecorderIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        flight_recorder.clear_events()
        self.tmp = tempfile.TemporaryDirectory(prefix="flight_rec_")
        self.root = Path(self.tmp.name)
        self.jobs_dir = self.root / "jobs"
        self.models_dir = self.root / "models"
        self.jobs_dir.mkdir()
        self.models_dir.mkdir()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(flight_recorder.clear_events)
        for patcher in (
            patch.object(bridge, "ROOT", self.root),
            patch.object(bridge, "JOBS", self.jobs_dir),
            patch.object(generic_bridge, "MODELS", self.models_dir),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _prepare_job(
        self, job_id: str, model_id: str, *, readonly: bool = False
    ) -> tuple[Path, dict]:
        model_dir = self.models_dir / model_id
        (model_dir / "output").mkdir(parents=True, exist_ok=True)
        part = model_dir / "output" / "part.prt.1"
        part.write_bytes(b"prt-bytes")
        model = {
            "model_id": model_id,
            "model_name": "test_part",
            "model_type": "part",
            "status": "ready",
            "revision": 1,
            "part_file": str(part),
            "pending_job": job_id,
            "output_directory": str(model_dir / "output"),
            "aliases": {},
        }
        model_registry.write_model(model_dir, model)

        job_dir = self.jobs_dir / job_id
        (job_dir / "output").mkdir(parents=True)
        request = {
            "new": False,
            "model": {
                "model_id": model_id,
                "model_name": "test_part",
                "model_type": "part",
                "status": "ready",
                "revision": 1,
                "part_file": str(part),
                "output_directory": str(model_dir / "output"),
            },
            "operations": [{"op": "regenerate"}],
            "readonly": readonly,
            "verify_mode": "final_reload",
            "timeout_seconds": 30,
        }
        manifest = {
            "job_id": job_id,
            "kind": "generic",
            "model_id": model_id,
            "status": "queued",
            "readonly": readonly,
            "created_at": bridge.now(),
            "operations": request["operations"],
        }
        bridge.write_json(job_dir / "request.json", request)
        bridge.write_json(job_dir / "job.json", manifest)
        return job_dir, manifest

    def test_normal_succeeded_and_failed_jobs_do_not_dump_timeline(self) -> None:
        model_id = "1" * 32
        job_ok = "a" * 32
        dir_ok, man_ok = self._prepare_job(job_ok, model_id)
        part_file = self.models_dir / model_id / "output" / "part.prt.1"

        def fake_worker_ok(exe, directory, request, manifest, log):
            bridge.write_json(
                directory / "native_result.json",
                {
                    "success": True,
                    "toolkit_code": 0,
                    "saved_file_reloaded_and_verified": True,
                    "part_file": str(part_file),
                    "operations": [],
                },
            )
            return 0

        with (
            patch.object(bridge, "config", return_value={"generic_timeout_seconds": 60}),
            patch.object(bridge, "build_native", return_value=self.root / "creo_worker.exe"),
            patch.object(bridge, "note_native_outcome"),
            patch.object(bridge, "record_host_release"),
            patch.object(bridge, "record_surface_loft_runtime"),
            patch.object(generic_bridge, "_run_worker_with_watchdog", side_effect=fake_worker_ok),
        ):
            generic_bridge.run_generic_job(job_ok, man_ok)

        self.assertFalse((dir_ok / flight_recorder.TIMELINE_FILENAME).exists())
        view_ok = bridge.get_job(job_ok, detail="compact")
        self.assertEqual(view_ok["status"], "succeeded")
        self.assertNotIn("flight_timeline", view_ok)

        # Normal structured failure also must NOT dump flight_timeline.json
        job_fail = "b" * 32
        dir_fail, man_fail = self._prepare_job(job_fail, model_id)

        def fake_worker_fail(exe, directory, request, manifest, log):
            bridge.write_json(
                directory / "native_result.json",
                {
                    "success": False,
                    "toolkit_code": -1,
                    "message": "Sketch failed",
                    "operations": [],
                },
            )
            return 1

        with (
            patch.object(bridge, "config", return_value={"generic_timeout_seconds": 60}),
            patch.object(bridge, "build_native", return_value=self.root / "creo_worker.exe"),
            patch.object(bridge, "note_native_outcome"),
            patch.object(bridge, "record_host_release"),
            patch.object(bridge, "record_surface_loft_runtime"),
            patch.object(generic_bridge, "_run_worker_with_watchdog", side_effect=fake_worker_fail),
        ):
            generic_bridge.run_generic_job(job_fail, man_fail)

        self.assertFalse((dir_fail / flight_recorder.TIMELINE_FILENAME).exists())
        view_fail = bridge.get_job(job_fail, detail="compact")
        self.assertEqual(view_fail["status"], "failed")
        self.assertNotIn("flight_timeline", view_fail)

    def test_timeout_and_unknown_outcome_dump_timeline_and_trace_in_get_job(self) -> None:
        model_id = "2" * 32

        # Case 1: TimeoutExpired
        job_to = "c" * 32
        dir_to, man_to = self._prepare_job(job_to, model_id)

        def fake_timeout(exe, directory, request, manifest, log):
            flight_recorder.record_event(
                phase="worker_start", job_id=job_to, model_id=model_id, operation="execute_plan"
            )
            raise subprocess.TimeoutExpired(["creo_worker.exe"], 30)

        with (
            patch.object(bridge, "config", return_value={"generic_timeout_seconds": 60}),
            patch.object(bridge, "build_native", return_value=self.root / "creo_worker.exe"),
            patch.object(bridge, "note_native_outcome"),
            patch.object(bridge, "record_host_release"),
            patch.object(bridge, "record_surface_loft_runtime"),
            patch.object(generic_bridge, "_run_worker_with_watchdog", side_effect=fake_timeout),
        ):
            generic_bridge.run_generic_job(job_to, man_to)

        tl_file = dir_to / flight_recorder.TIMELINE_FILENAME
        self.assertTrue(tl_file.is_file())
        payload = json.loads(tl_file.read_text(encoding="utf-8"))
        self.assertEqual(payload["schema_version"], flight_recorder.SCHEMA_VERSION)
        self.assertEqual(payload["job_id"], job_to)
        self.assertEqual(payload["trigger_reason"], "worker_timeout")
        phases = [ev["phase"] for ev in payload["events"]]
        self.assertIn("channel_acquired", phases)
        self.assertIn("job_timeout", phases)
        self.assertIn("job_terminal", phases)

        compact_view = bridge.get_job(job_to, detail="compact")
        full_view = bridge.get_job(job_to, detail="full")
        self.assertEqual(compact_view["status"], "unknown_outcome")
        self.assertEqual(compact_view["flight_timeline"]["trigger_reason"], "worker_timeout")
        self.assertEqual(full_view["flight_timeline"]["event_count"], len(payload["events"]))

        # Case 2: Missing native_result.json -> unknown_outcome
        job_unk = "d" * 32
        dir_unk, man_unk = self._prepare_job(job_unk, model_id)
        with (
            patch.object(bridge, "config", return_value={"generic_timeout_seconds": 60}),
            patch.object(bridge, "build_native", return_value=self.root / "creo_worker.exe"),
            patch.object(bridge, "note_native_outcome"),
            patch.object(bridge, "record_host_release"),
            patch.object(bridge, "record_surface_loft_runtime"),
            patch.object(generic_bridge, "_run_worker_with_watchdog", return_value=-1),
        ):
            generic_bridge.run_generic_job(job_unk, man_unk)

        tl_unk = dir_unk / flight_recorder.TIMELINE_FILENAME
        self.assertTrue(tl_unk.is_file())
        payload_unk = json.loads(tl_unk.read_text(encoding="utf-8"))
        self.assertEqual(payload_unk["trigger_reason"], "missing_native_result")
        self.assertEqual(
            bridge.get_job(job_unk, detail="compact")["flight_timeline"]["trigger_reason"],
            "missing_native_result",
        )

    def test_worker_daemon_fallback_records_timeline_event(self) -> None:
        fake_exe = self.root / "creo_worker.exe"
        fake_exe.write_bytes(b"stub")
        job_id = "e" * 32
        with (
            patch.object(worker_daemon, "daemon_idle_seconds", return_value=90),
            patch.object(worker_daemon, "_ensure_daemon_ready", return_value=r"\\.\pipe\test"),
            patch.object(
                worker_daemon,
                "_pipe_exchange",
                return_value={"ok": False, "fallback_cold": True, "reason": "session_lost"},
            ),
            patch.object(worker_daemon.bridge, "native_environment", return_value={"stub": "1"}),
        ):
            rc = worker_daemon.run_generic_via_daemon(
                fake_exe, self.jobs_dir / job_id, {"model": {"model_type": "part"}}
            )
        self.assertIsNone(rc)
        events = flight_recorder.get_snapshot(job_id=job_id)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["phase"], "daemon_fallback")
        self.assertEqual(events[0]["daemon_state"], "fallback_cold")
        self.assertIn("session_lost", events[0]["note"])


if __name__ == "__main__":
    unittest.main()
