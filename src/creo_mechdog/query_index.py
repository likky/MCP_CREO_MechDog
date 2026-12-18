"""FEAT-113: Incremental sidecar index for ``list_models`` and ``list_jobs``.

Maintains lightweight ``_query_index.json`` sidecars inside the ignored
``models/`` and ``jobs/`` directories so listing hundreds of entries does not
re-open and re-parse every historical ``model.json`` or ``job.json``.

Correctness invariants:
- Every entry is keyed by its directory name and validated against the target
  file's ``(st_mtime_ns, st_size)`` plus a racy-clean time window
  (``RACY_WINDOW_NS``) so same-tick external edits are never missed.
- Writes are atomic (temp file + ``os.replace`` with brief Windows retry) and
  best-effort; index errors never break read/write paths.
- Missing, corrupt, symlinked, or schema-mismatched index files silently
  degrade to a full scan and rebuild the index cleanly.
"""

from __future__ import annotations

import copy
import json
import os
import threading
import time
import uuid
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from creo_mechdog.job_projection import compact_job_list_item
from creo_mechdog.model_queries import model_summary

INDEX_FILENAME = "_query_index.json"
INDEX_SCHEMA_VERSION = 1

# 35 ms exceeds Windows NTFS timer tick (~15.6 ms), preventing same-tick,
# same-byte-size external edits from hitting a stale mtime/size pair.
RACY_WINDOW_NS = 35_000_000

_LOCK = threading.RLock()
# Keyed by (resolved_dir_str, kind) -> (index_mtime_ns, index_size, entries_dict)
_MEM_CACHE: dict[tuple[str, str], tuple[int, int, dict[str, dict[str, Any]]]] = {}


def clear_memory_cache() -> None:
    """Clear the process-local index cache (for isolated unit tests)."""
    with _LOCK:
        _MEM_CACHE.clear()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _cache_key(root: Path, kind: str) -> tuple[str, str]:
    try:
        resolved = str(root.resolve())
    except OSError:
        resolved = str(root)
    return (resolved.lower() if os.name == "nt" else resolved, kind)


def _is_link(path: Path) -> bool:
    try:
        return path.is_symlink() or path.is_junction()
    except OSError:
        return True


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Best-effort atomic JSON write via temp file + ``os.replace``."""
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    content = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    owned = False
    try:
        with temp.open("x", encoding="utf-8") as stream:
            owned = True
            stream.write(content)
        delay = 0.01
        for attempt in range(5):
            try:
                os.replace(temp, path)
                return
            except OSError as exc:
                winerror = getattr(exc, "winerror", None)
                retryable = os.name == "nt" and winerror in (5, 32, 33)
                if not retryable or attempt == 4:
                    return
                time.sleep(delay)
                delay = min(delay * 2, 0.04)
    except OSError:
        return
    finally:
        if owned and temp.exists():
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass


def _valid_entry(entry: object, payload_key: str) -> bool:
    if not isinstance(entry, dict):
        return False
    mtime_ns = entry.get("mtime_ns")
    size = entry.get("size")
    mtime = entry.get("mtime")
    if isinstance(mtime_ns, bool) or not isinstance(mtime_ns, int):
        return False
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        return False
    if isinstance(mtime, bool) or not isinstance(mtime, (int, float)):
        return False
    return isinstance(entry.get(payload_key), dict)


def _load_index(root: Path, kind: str) -> tuple[dict[str, dict[str, Any]], bool]:
    """Load index entries for ``root``; return ``(entries, index_was_valid)``."""
    index_file = root / INDEX_FILENAME
    payload_key = "summary" if kind == "models" else "item"
    key = _cache_key(root, kind)
    with _LOCK:
        if _is_link(index_file):
            _MEM_CACHE.pop(key, None)
            return ({}, False)
        try:
            st = index_file.stat()
        except OSError:
            _MEM_CACHE.pop(key, None)
            return ({}, False)
        cached = _MEM_CACHE.get(key)
        if cached is not None and cached[0] == st.st_mtime_ns and cached[1] == st.st_size:
            return (dict(cached[2]), True)
        try:
            with index_file.open("r", encoding="utf-8-sig") as stream:
                data = json.load(stream)
        except (OSError, ValueError):
            _MEM_CACHE.pop(key, None)
            return ({}, False)
        if (
            not isinstance(data, dict)
            or data.get("schema_version") != INDEX_SCHEMA_VERSION
            or data.get("kind") != kind
            or not isinstance(data.get("entries"), dict)
        ):
            _MEM_CACHE.pop(key, None)
            return ({}, False)
        raw_entries = data["entries"]
        cleaned: dict[str, dict[str, Any]] = {}
        for entry_id, entry in raw_entries.items():
            if isinstance(entry_id, str) and _valid_entry(entry, payload_key):
                cleaned[entry_id] = entry
        _MEM_CACHE[key] = (st.st_mtime_ns, st.st_size, cleaned)
        return (dict(cleaned), len(cleaned) == len(raw_entries))


def _save_index(root: Path, kind: str, entries: dict[str, dict[str, Any]]) -> None:
    index_file = root / INDEX_FILENAME
    if _is_link(index_file):
        return
    payload = {
        "schema_version": INDEX_SCHEMA_VERSION,
        "kind": kind,
        "updated_at": _utc_now(),
        "entries": entries,
    }
    key = _cache_key(root, kind)
    with _LOCK:
        _atomic_write_json(index_file, payload)
        try:
            st = index_file.stat()
        except OSError:
            _MEM_CACHE.pop(key, None)
            return
        _MEM_CACHE[key] = (st.st_mtime_ns, st.st_size, dict(entries))


def _scan_target_files(root: Path, filename: str) -> list[tuple[str, str, os.stat_result]]:
    """Scan ``root/*/<filename>`` using ``os.scandir`` without full glob overhead."""
    try:
        if not root.is_dir():
            return []
        found: list[tuple[str, str, os.stat_result]] = []
        with os.scandir(root) as it:
            for entry in it:
                try:
                    if not entry.is_dir(follow_symlinks=True):
                        continue
                    target_str = os.path.join(entry.path, filename)
                    st = os.stat(target_str)
                except OSError:
                    continue
                found.append((entry.name, target_str, st))
        return found
    except OSError:
        return []


def _compute_model_summary(
    model_id: str,
    file_path: Path,
    file_size: int,
    reader: Callable[[Path], dict[str, Any]],
) -> dict[str, Any]:
    """Compute ``model_summary`` with the exact ``list_models`` error fallback."""
    from creo_mechdog import model_registry

    try:
        if file_size > model_registry.BUDGET_BYTES:
            raise model_registry.RegistryBudgetExceeded(file=file_path, failed_stage="list_models")
        model = reader(file_path)
        if not isinstance(model, dict):
            raise ValueError("not an object")
    except (ValueError, OSError) as error:
        model = {
            "model_id": model_id,
            "status": "registry_entry_unreadable",
            "registry_error": str(error),
        }
    return model_summary(model)


def load_model_summaries(
    models_dir: Path,
    reader: Callable[[Path], dict[str, Any]],
    *,
    use_index: bool = True,
) -> list[dict[str, Any]]:
    """Return ``model_summary`` dicts ordered by ``model.json`` mtime descending."""
    scanned = _scan_target_files(models_dir, "model.json")
    if not use_index:
        scanned.sort(key=lambda item: item[2].st_mtime, reverse=True)
        return [
            _compute_model_summary(model_id, Path(file_path), st.st_size, reader)
            for model_id, file_path, st in scanned
        ]
    if not scanned and not (models_dir / INDEX_FILENAME).exists():
        return []

    entries, index_valid = _load_index(models_dir, "models")
    now_ns = time.time_ns()
    live_ids: set[str] = set()
    dirty = not index_valid
    rows: list[tuple[float, dict[str, Any]]] = []

    for model_id, file_path, st in scanned:
        live_ids.add(model_id)
        cached = entries.get(model_id)
        is_hit = (
            cached is not None
            and cached["mtime_ns"] == st.st_mtime_ns
            and cached["size"] == st.st_size
            and abs(now_ns - st.st_mtime_ns) >= RACY_WINDOW_NS
        )
        if is_hit:
            summary = cached["summary"]
        else:
            summary = _compute_model_summary(model_id, Path(file_path), st.st_size, reader)
            entries[model_id] = {
                "mtime": st.st_mtime,
                "mtime_ns": st.st_mtime_ns,
                "size": st.st_size,
                "summary": summary,
            }
            dirty = True
        rows.append((st.st_mtime, summary))

    stale_ids = entries.keys() - live_ids
    if stale_ids:
        for stale_id in stale_ids:
            entries.pop(stale_id, None)
        dirty = True

    if dirty and models_dir.is_dir():
        _save_index(models_dir, "models", entries)

    rows.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in rows]


def upsert_model_entry(
    models_dir: Path,
    model_id: str,
    model_file: Path,
    model: dict[str, Any],
) -> None:
    """Incrementally refresh a single ``model.json`` entry in ``models/_query_index.json``."""
    try:
        if not (models_dir / INDEX_FILENAME).is_file():
            return
        from creo_mechdog import model_registry

        st = model_file.stat()
        if st.st_size > model_registry.BUDGET_BYTES:
            return
        summary = model_summary(model)
        with _LOCK:
            entries, _ = _load_index(models_dir, "models")
            entries[model_id] = {
                "mtime": st.st_mtime,
                "mtime_ns": st.st_mtime_ns,
                "size": st.st_size,
                "summary": summary,
            }
            _save_index(models_dir, "models", entries)
    except Exception:  # noqa: BLE001 - best-effort sidecar refresh must never fail writes
        return


def is_job_cacheable(manifest: dict[str, Any], *, terminal_statuses: tuple[str, ...]) -> bool:
    """Only immutable terminal job records (without pending commit) are cached."""
    if not isinstance(manifest, dict):
        return False
    if manifest.get("commit_pending"):
        return False
    return manifest.get("status") in terminal_statuses


def build_job_list_item(manifest: dict[str, Any]) -> dict[str, Any]:
    """Project a manifest into the exact compact list-item shape."""
    from creo_mechdog.bridge_parts.jobs_view import apply_terminal_stage

    view = dict(manifest)
    apply_terminal_stage(view)
    return compact_job_list_item(view)


def scan_sorted_job_ids(jobs_dir: Path, limit: int) -> list[str]:
    """Return top ``limit`` job IDs sorted by ``job.json`` mtime descending."""
    scanned = _scan_target_files(jobs_dir, "job.json")
    scanned.sort(key=lambda item: item[2].st_mtime, reverse=True)
    return [job_id for job_id, _, _ in scanned[:limit]]


def load_compact_jobs(
    jobs_dir: Path,
    *,
    limit: int,
    get_job_fn: Callable[[str], dict[str, Any]],
    terminal_statuses: tuple[str, ...],
    allow_cache_read: bool = True,
    use_index: bool = True,
) -> list[dict[str, Any]]:
    """Return top ``limit`` compact job list items using the incremental index."""
    scanned = _scan_target_files(jobs_dir, "job.json")
    scanned.sort(key=lambda item: item[2].st_mtime, reverse=True)
    top = scanned[:limit]
    if not use_index or not allow_cache_read:
        return [compact_job_list_item(get_job_fn(job_id)) for job_id, _, _ in top]
    if not scanned and not (jobs_dir / INDEX_FILENAME).exists():
        return []

    entries, index_valid = _load_index(jobs_dir, "jobs")
    live_ids = {job_id for job_id, _, _ in scanned}
    now_ns = time.time_ns()
    dirty = not index_valid
    items: list[dict[str, Any]] = []

    for job_id, _file_path, st in top:
        cached = entries.get(job_id)
        is_hit = (
            cached is not None
            and cached.get("cacheable") is True
            and cached["mtime_ns"] == st.st_mtime_ns
            and cached["size"] == st.st_size
            and abs(now_ns - st.st_mtime_ns) >= RACY_WINDOW_NS
        )
        if is_hit:
            items.append(copy.deepcopy(cached["item"]))
        else:
            compact = get_job_fn(job_id)
            item = compact_job_list_item(compact)
            cacheable = is_job_cacheable(compact, terminal_statuses=terminal_statuses)
            entries[job_id] = {
                "mtime": st.st_mtime,
                "mtime_ns": st.st_mtime_ns,
                "size": st.st_size,
                "cacheable": cacheable,
                "item": copy.deepcopy(item),
            }
            dirty = True
            items.append(item)

    stale_ids = entries.keys() - live_ids
    if stale_ids:
        for stale_id in stale_ids:
            entries.pop(stale_id, None)
        dirty = True

    if dirty and jobs_dir.is_dir():
        _save_index(jobs_dir, "jobs", entries)

    return items


def upsert_job_entry(
    jobs_dir: Path,
    job_id: str,
    job_file: Path,
    manifest: dict[str, Any],
    *,
    terminal_statuses: tuple[str, ...],
) -> None:
    """Incrementally refresh a single ``job.json`` entry in ``jobs/_query_index.json``."""
    try:
        if not (jobs_dir / INDEX_FILENAME).is_file():
            return
        st = job_file.stat()
        cacheable = is_job_cacheable(manifest, terminal_statuses=terminal_statuses)
        item = build_job_list_item(manifest)
        with _LOCK:
            entries, _ = _load_index(jobs_dir, "jobs")
            entries[job_id] = {
                "mtime": st.st_mtime,
                "mtime_ns": st.st_mtime_ns,
                "size": st.st_size,
                "cacheable": cacheable,
                "item": item,
            }
            _save_index(jobs_dir, "jobs", entries)
    except Exception:  # noqa: BLE001 - best-effort sidecar refresh must never fail writes
        return
