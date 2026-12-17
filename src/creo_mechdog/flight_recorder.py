"""Lightweight process-local flight recorder for Creo/worker diagnostics.

Maintains a bounded in-memory ring buffer (default 200 events) of structured
execution milestones (timestamps, phases, job/model IDs, operation names,
durations, Toolkit/process codes, and daemon/channel states).

Security & disk hygiene:
- Strictly allowlists scalar metadata fields; never records model geometry,
  raw operation plans, environment blocks, or license/credential values.
- Never writes extra files during normal ``succeeded`` or routine ``failed``
  modeling jobs; dumps ``flight_timeline.json`` into the job directory ONLY when
  a job hits timeout, stall, ``unknown_outcome``, or abnormal termination.
"""

from __future__ import annotations

import json
import math
import os
import re
import threading
import uuid
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_CAPACITY = 200
TIMELINE_FILENAME = "flight_timeline.json"
SCHEMA_VERSION = 1
MAX_NOTE_CHARS = 240
MAX_TIMELINE_READ_BYTES = 512 * 1024

_SENSITIVE_RE = re.compile(
    r"(?i)\b(license|lic_path|lm_license_file|ptc_d_license_file|secret|token|"
    r"password|passwd|api_key|apikey|credential)\b\s*[:=]\s*[^\s,;]+"
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sanitize_text(value: object, *, limit: int = 120) -> str | None:
    if not isinstance(value, str):
        return None
    cleaned = value.replace("\r", " ").replace("\n", " ").strip()
    if not cleaned:
        return None
    cleaned = _SENSITIVE_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", cleaned)
    if len(cleaned) > limit:
        return cleaned[: limit - 1] + "\u2026"
    return cleaned


def _coerce_int(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _coerce_duration_ms(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    num = float(value)
    if not math.isfinite(num) or num < 0:
        return None
    return round(num, 3)


def _safe_extra(extra: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(extra, dict):
        return {}
    out: dict[str, Any] = {}
    for key, val in extra.items():
        if not isinstance(key, str) or not key or len(out) >= 16:
            continue
        if isinstance(val, str):
            sanitized = _sanitize_text(val, limit=MAX_NOTE_CHARS)
            if sanitized is not None:
                out[key] = sanitized
        elif isinstance(val, (bool, int)) or val is None:
            out[key] = val
        elif isinstance(val, float) and math.isfinite(val):
            out[key] = round(val, 3)
    return out


class FlightRecorder:
    """Thread-safe bounded ring buffer of execution timeline events."""

    def __init__(self, capacity: int = DEFAULT_CAPACITY) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self._capacity = capacity
        self._events: deque[dict[str, Any]] = deque(maxlen=capacity)
        self._lock = threading.Lock()
        self._seq = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    def record(
        self,
        *,
        phase: str,
        job_id: str | None = None,
        model_id: str | None = None,
        operation: str | None = None,
        duration_ms: float | None = None,
        toolkit_code: int | None = None,
        returncode: int | None = None,
        daemon_state: str | None = None,
        process_state: str | None = None,
        note: str | None = None,
    ) -> dict[str, Any]:
        """Append one sanitized event to the ring buffer and return a copy."""
        phase_text = _sanitize_text(phase, limit=64) or "unknown"
        with self._lock:
            self._seq += 1
            event: dict[str, Any] = {
                "seq": self._seq,
                "ts": _utc_now(),
                "pid": os.getpid(),
                "phase": phase_text,
            }
            if (v := _sanitize_text(job_id, limit=64)) is not None:
                event["job_id"] = v
            if (v := _sanitize_text(model_id, limit=64)) is not None:
                event["model_id"] = v
            if (v := _sanitize_text(operation, limit=64)) is not None:
                event["operation"] = v
            if (d := _coerce_duration_ms(duration_ms)) is not None:
                event["duration_ms"] = d
            if (tc := _coerce_int(toolkit_code)) is not None:
                event["toolkit_code"] = tc
            if (rc := _coerce_int(returncode)) is not None:
                event["returncode"] = rc
            if (v := _sanitize_text(daemon_state, limit=64)) is not None:
                event["daemon_state"] = v
            if (v := _sanitize_text(process_state, limit=64)) is not None:
                event["process_state"] = v
            if (v := _sanitize_text(note, limit=MAX_NOTE_CHARS)) is not None:
                event["note"] = v
            self._events.append(event)
            return dict(event)

    def snapshot(
        self, *, limit: int | None = None, job_id: str | None = None
    ) -> list[dict[str, Any]]:
        """Return a chronological copy of buffered events (optionally filtered)."""
        with self._lock:
            items = list(self._events)
        if job_id is not None:
            items = [item for item in items if item.get("job_id") == job_id]
        if limit is not None:
            if limit <= 0:
                return []
            items = items[-limit:]
        return [dict(item) for item in items]

    def clear(self) -> None:
        with self._lock:
            self._events.clear()

    def dump_for_job(
        self,
        job_dir: Path,
        *,
        job_id: str,
        reason: str,
        model_id: str | None = None,
        status: str | None = None,
        extra: dict[str, Any] | None = None,
    ) -> Path | None:
        """Atomically persist the recent timeline snapshot to ``job_dir/flight_timeline.json``."""
        try:
            if not job_dir.is_dir():
                return None
            target = job_dir / TIMELINE_FILENAME
            if target.is_symlink() or target.is_junction():
                return None
            events = self.snapshot(limit=self._capacity)
            payload: dict[str, Any] = {
                "schema_version": SCHEMA_VERSION,
                "dumped_at": _utc_now(),
                "job_id": _sanitize_text(job_id, limit=64) or str(job_id),
                "model_id": _sanitize_text(model_id, limit=64),
                "status": _sanitize_text(status, limit=32),
                "trigger_reason": _sanitize_text(reason, limit=96) or "abnormal_termination",
                "pid": os.getpid(),
                "buffer_capacity": self._capacity,
                "event_count": len(events),
                "events": events,
            }
            safe = _safe_extra(extra)
            if safe:
                payload["extra"] = safe
            temp = target.with_name(f".{TIMELINE_FILENAME}.{uuid.uuid4().hex}.tmp")
            content = json.dumps(payload, ensure_ascii=False, indent=2)
            with temp.open("x", encoding="utf-8") as stream:
                stream.write(content)
            os.replace(temp, target)
            return target
        except OSError:
            return None


_DEFAULT_RECORDER = FlightRecorder()


def default_recorder() -> FlightRecorder:
    return _DEFAULT_RECORDER


def record_event(**kwargs: Any) -> dict[str, Any]:
    return _DEFAULT_RECORDER.record(**kwargs)


def get_snapshot(*, limit: int | None = None, job_id: str | None = None) -> list[dict[str, Any]]:
    return _DEFAULT_RECORDER.snapshot(limit=limit, job_id=job_id)


def clear_events() -> None:
    _DEFAULT_RECORDER.clear()


def dump_job_timeline(
    job_dir: Path,
    *,
    job_id: str,
    reason: str,
    model_id: str | None = None,
    status: str | None = None,
    extra: dict[str, Any] | None = None,
) -> Path | None:
    return _DEFAULT_RECORDER.dump_for_job(
        job_dir,
        job_id=job_id,
        reason=reason,
        model_id=model_id,
        status=status,
        extra=extra,
    )


def read_job_timeline(job_dir: Path) -> dict[str, Any] | None:
    """Read and validate ``job_dir/flight_timeline.json`` safely for diagnostics."""
    target = job_dir / TIMELINE_FILENAME
    try:
        if target.is_symlink() or target.is_junction() or not target.is_file():
            return None
        if target.stat().st_size > MAX_TIMELINE_READ_BYTES:
            return None
        data = json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    if (
        not isinstance(data, dict)
        or data.get("schema_version") != SCHEMA_VERSION
        or not isinstance(data.get("events"), list)
    ):
        return None
    return data


def job_timeline_summary(job_dir: Path) -> dict[str, Any] | None:
    """Compact read-only summary for ``creo_get_job`` when a timeline snapshot exists."""
    data = read_job_timeline(job_dir)
    if data is None:
        return None
    events = data.get("events") or []
    recent_phases = [
        str(ev["phase"])
        for ev in events[-8:]
        if isinstance(ev, dict) and isinstance(ev.get("phase"), str)
    ]
    return {
        "path": str(job_dir / TIMELINE_FILENAME),
        "trigger_reason": data.get("trigger_reason"),
        "dumped_at": data.get("dumped_at"),
        "event_count": len(events),
        "recent_phases": recent_phases,
    }
