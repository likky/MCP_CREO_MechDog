"""Execution/effect status derivation and compaction budget enforcement.

Moved verbatim out of :mod:`creo_mechdog.operation_results` (DEV-118). The
compact projection pipeline itself lives in
:mod:`creo_mechdog.results.projector`; these wrappers keep every existing
import path and function name working unchanged.
"""

from __future__ import annotations

from typing import Any

from creo_mechdog.results.limits import EFFECT_STATUSES, EXECUTION_STATUSES, EXTERNAL_OUTPUT_OPS
from creo_mechdog.results.projector import (
    DEFAULT_PROJECTOR,
    TRUNCATION_WARNING,
    _execution_counts,  # noqa: F401 - re-exported for operation_results
    _trim_order,  # noqa: F401 - compatibility re-export
)

_TRUNCATION_WARNING = TRUNCATION_WARNING


def _project_nested_blocks(out: dict[str, Any], *, op: str | None, failed: bool) -> list[str]:
    """Strip bulky nested fields in-place on ``out`` and return shrank block names."""
    return DEFAULT_PROJECTOR.project_nested_blocks(out, op=op, failed=failed)


def _apply_truncation_markers(
    target: dict[str, Any],
    dropped_fields: list[str],
    tiers: list[str],
) -> None:
    DEFAULT_PROJECTOR.apply_markers(target, dropped_fields, tiers)


def _drop_verbose(record: dict[str, Any], *, failed: bool) -> tuple[dict[str, Any], list[str]]:
    """Stage 2a: drop ``verbose`` top-level keys and compact nested bulky sub-blocks."""
    return DEFAULT_PROJECTOR.drop_verbose(record, failed=failed)


def _status_core(
    record: dict[str, Any],
    *,
    failed: bool,
    prior_dropped: list[str] | None = None,
    tiers: list[str] | None = None,
) -> dict[str, Any]:
    """Stage 2b: keep ``essential`` fields only (including failed-only evidence)."""
    return DEFAULT_PROJECTOR.status_core(
        record, failed=failed, prior_dropped=prior_dropped, tiers=tiers
    )


def enforce_compact_budget(summary: dict[str, Any], *, budget: int | None = None) -> dict[str, Any]:
    """Bound one compact job summary to the shared response budget.

    A summary that already fits is returned untouched. Over budget the
    optional detail is removed in declared tier order (``verbose`` ->
    ``diagnostic``) and every cut carries its markers:

    1. the operation records are capped at ``SAMPLE_LIMIT`` plus one failed
       record outside that window (``operations_total`` /
       ``operations_truncated`` / ``operations_status_counts`` record the
       population), so a failure at the end of a long plan keeps its evidence;
    2. Stage 2a drops ``verbose`` fields (and bulky nested blocks) across kept
       records, non-failed reversed first and failed records last;
    3. Stage 2b drops ``diagnostic`` fields if still over budget, keeping
       all ``essential`` fields intact (and failed evidence promoted to
       ``essential`` on failed records).

    If ``essential`` evidence alone still exceeds the budget the summary
    keeps it whole and reports real sizes in ``result_budget``.
    """
    return DEFAULT_PROJECTOR.enforce_budget(summary, budget=budget)


def _execution_status(op: dict[str, Any], job_status: str, failed_index: int | None) -> str:
    if op.get("execution_status") in EXECUTION_STATUSES:
        return str(op["execution_status"])
    # Legacy record: derive only what the retained evidence states. A failed
    # operation index marks exactly that input; everything else stays unknown
    # unless the whole job succeeded.
    index = op.get("index")
    if op.get("succeeded") is True:
        return "succeeded"
    if isinstance(index, int) and failed_index is not None and index == failed_index:
        return "failed"
    if job_status == "succeeded":
        return "succeeded"
    return "unknown"


def _effect_status(
    op: dict[str, Any],
    execution: str,
    job_status: str,
    rollback_confirmed: bool,
    readonly: bool,
    cleanup_confirmed: bool = False,
) -> str:
    if op.get("effect_status") in EFFECT_STATUSES:
        return str(op["effect_status"])
    if execution == "not_executed":
        return "no_effect"
    if job_status == "succeeded" and execution == "succeeded":
        # A successful writable plan saved, reloaded and advanced one revision;
        # a read-only plan confirms that the model itself was not written.
        return "no_effect" if readonly else "committed"
    if rollback_confirmed and execution in ("succeeded", "failed"):
        return "rolled_back"
    # BUG-114: only the managed-model scope is released by a trusted cleanup;
    # external outputs already written are not deleted with the model.
    if (
        cleanup_confirmed
        and execution in ("succeeded", "failed")
        and op.get("op") not in EXTERNAL_OUTPUT_OPS
    ):
        return "no_effect"
    return "unknown"


def normalize_operations(
    operations: Any,
    *,
    job_status: str,
    rollback_confirmed: bool = False,
    readonly: bool = False,
    failed_index: int | None = None,
    cleanup_confirmed: bool = False,
) -> list[dict[str, Any]]:
    """Fill index and the two status fields without fabricating outcomes.

    ``operations`` must already be the native record list. The function never
    adds or drops records, so a job that never produced operation results keeps
    an empty list rather than a synthetic success trail.
    """
    if not isinstance(operations, list):
        return []
    normalized: list[dict[str, Any]] = []
    for position, raw in enumerate(operations):
        op = dict(raw) if isinstance(raw, dict) else {}
        if not isinstance(op.get("index"), int):
            op["index"] = position
        execution = _execution_status(op, job_status, failed_index)
        op["execution_status"] = execution
        op["effect_status"] = _effect_status(
            op, execution, job_status, rollback_confirmed, readonly, cleanup_confirmed
        )
        normalized.append(op)
    return normalized
