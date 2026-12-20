"""FEAT-203: Extract and replay recorded operation plans from an existing model.

When upgrading MCP_CREO_MechDog, existing models remain at their previously
saved revision. This module walks a model's recorded ``last_job`` chain
(``request.json`` -> ``job.json``) deterministically to reconstruct the ordered
list of modeling operations so callers can rebuild a fresh model under the
new server/worker version without overwriting the original model.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from creo_mechdog import bridge

_MAX_CHAIN_STEPS = 64

#: Internal/derived keys attached during normalization or execution that must
#: be stripped before replaying an operation through validation again.
_INTERNAL_OP_KEYS = frozenset(
    {
        "sketch_warnings",
        "degenerate_segment_repair",
        "arc_endpoint_normalization",
        "arc_reseat_receipt",
        "defaulted_fields",
        "bspline_fit",
        "bspline_fairness",
        "endpoint_weld_receipt",
    }
)


def _read_json_obj(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _clean_operation_for_replay(op: dict[str, Any]) -> dict[str, Any]:
    cleaned = copy.deepcopy(op)
    for key in _INTERNAL_OP_KEYS:
        cleaned.pop(key, None)
    return cleaned


def _extract_source_metrics(model: dict[str, Any]) -> dict[str, Any]:
    summary = model.get("inspection_summary") or model.get("inspection") or {}
    if not isinstance(summary, dict):
        summary = {}
    return {
        "volume_mm3": summary.get("volume_mm3"),
        "total_surface_area_mm2": summary.get("total_surface_area_mm2"),
        "bounding_box_mm": summary.get("bounding_box_mm"),
        "counts": summary.get("counts"),
    }


def extract_model_replay_plan(
    model_id: str,
    *,
    models_root: Path | None = None,
    jobs_root: Path | None = None,
) -> dict[str, Any]:
    """Reconstruct the ordered modeling operations recorded for ``model_id``.

    Walks ``model.json`` -> ``last_job`` -> ``request.json['model']['last_job']``
    without scanning the whole jobs directory. Never mutates files or touches Creo.
    """
    if not isinstance(model_id, str) or not model_id.strip():
        raise ValueError("replay_from_model_id must be a non-empty model_id string")
    model_id = model_id.strip()
    from creo_mechdog import generic_bridge

    if models_root is None:
        models_root = generic_bridge.MODELS
    inspection_only = set(generic_bridge.INSPECTION_ONLY_OPERATIONS) | {"save"}
    if jobs_root is None:
        jobs_root = bridge.JOBS

    model_file = models_root / model_id / "model.json"
    model = _read_json_obj(model_file)
    if model is None:
        return {
            "replayable": False,
            "source_model_id": model_id,
            "reason": "model_not_found",
            "operations": [],
            "operation_count": 0,
        }

    model_type = str(model.get("model_type") or "part")
    source_metrics = _extract_source_metrics(model)
    base_info: dict[str, Any] = {
        "source_model_id": model_id,
        "source_model_name": model.get("model_name"),
        "source_model_type": model_type,
        "source_revision": model.get("revision"),
        "source_status": model.get("status"),
        "source_metrics": source_metrics,
    }

    if model.get("adopted_from_file") or model.get("adopted_from_session"):
        return {
            **base_info,
            "replayable": False,
            "reason": "adopted_model_has_no_full_creation_plan",
            "operations": [],
            "operation_count": 0,
            "source_job_ids": [],
            "source_job_count": 0,
        }

    chain_jobs: list[tuple[str, list[dict[str, Any]]]] = []
    seen: set[str] = set()
    current: dict[str, Any] = model
    missing_job_id: str | None = None

    for _ in range(_MAX_CHAIN_STEPS):
        job_id = current.get("last_job")
        if not isinstance(job_id, str) or not job_id or job_id in seen:
            break
        seen.add(job_id)
        job_dir = jobs_root / job_id
        manifest = _read_json_obj(job_dir / "job.json")
        request = _read_json_obj(job_dir / "request.json")
        if manifest is None:
            missing_job_id = job_id
            break
        if manifest.get("status") == "succeeded" and not manifest.get("readonly"):
            raw_ops = manifest.get("operations")
            if isinstance(raw_ops, list):
                modeling_ops = [
                    _clean_operation_for_replay(op)
                    for op in raw_ops
                    if isinstance(op, dict)
                    and isinstance(op.get("op"), str)
                    and op.get("op") not in inspection_only
                ]
                if modeling_ops:
                    chain_jobs.append((job_id, modeling_ops))
        if isinstance(request, dict) and isinstance(request.get("model"), dict):
            current = request["model"]
        else:
            break

    if missing_job_id is not None:
        return {
            **base_info,
            "replayable": False,
            "reason": f"missing_job_manifest:{missing_job_id}",
            "operations": [],
            "operation_count": 0,
            "source_job_ids": [jid for jid, _ in reversed(chain_jobs)],
            "source_job_count": len(chain_jobs),
        }

    chain_jobs.reverse()
    all_ops: list[dict[str, Any]] = []
    job_ids: list[str] = []
    for jid, ops in chain_jobs:
        job_ids.append(jid)
        all_ops.extend(ops)

    if not all_ops:
        return {
            **base_info,
            "replayable": False,
            "reason": "no_recorded_modeling_operations",
            "operations": [],
            "operation_count": 0,
            "source_job_ids": job_ids,
            "source_job_count": len(job_ids),
        }

    return {
        **base_info,
        "replayable": True,
        "reason": None,
        "source_job_ids": job_ids,
        "source_job_count": len(job_ids),
        "operation_count": len(all_ops),
        "operations": all_ops,
    }
