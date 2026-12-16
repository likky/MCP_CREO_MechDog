"""Execution/effect status derivation and compaction budget enforcement.

Moved verbatim out of :mod:`creo_mechdog.operation_results` (DEV-118)."""

from __future__ import annotations

from typing import Any

from creo_mechdog.results.field_tiers import (
    TRUNCATION_MARKER_KEYS,
    derive_keys,
    effective_tier,
)
from creo_mechdog.results.limits import (
    EFFECT_STATUSES,
    EXECUTION_STATUSES,
    EXTERNAL_OUTPUT_OPS,
    SAMPLE_LIMIT,
    SURFACE_GROUP_OUTCOME_KEYS,
    compact_edge_filter_matches,
    compact_precheck,
)

_SKETCH_PROFILE_KEYS = derive_keys("sketch_profile", strip_prefix="profile.")
_SKETCH_NATIVE_SECTION_KEYS = derive_keys("sketch_native_section", strip_prefix="native_section.")
_SKETCH_GEOM_DEV_KEYS = derive_keys("sketch_geometry_deviation", strip_prefix="geometry_deviation.")
_TRUNCATION_WARNING = (
    "Compact view omitted large detail fields to stay within the 32 KiB budget; "
    "fetch full operation fields via creo_get_job(detail='full', section='operations_result') "
    "or section='operations_result[i]'."
)


def _execution_counts(operations: list) -> dict[str, int]:
    counts: dict[str, int] = {}
    for operation in operations:
        status = (
            str(operation.get("execution_status")) if isinstance(operation, dict) else "unknown"
        )
        counts[status] = counts.get(status, 0) + 1
    return counts


def _project_nested_blocks(out: dict[str, Any], *, op: str | None, failed: bool) -> list[str]:
    """Strip bulky nested fields in-place on ``out`` and return shrank block names."""
    shrank: list[str] = []
    if isinstance(out.get("precheck"), dict):
        compacted = compact_precheck(out["precheck"], op=op)
        if compacted != out["precheck"]:
            shrank.append("precheck")
        out["precheck"] = compacted
    if "edge_filter_matches" in out:
        compacted = compact_edge_filter_matches(out["edge_filter_matches"])
        if compacted != out["edge_filter_matches"]:
            shrank.append("edge_filter_matches")
        out["edge_filter_matches"] = compacted
    placement = out.get("constraint_placement")
    if isinstance(placement, dict):
        compacted = {
            key: value for key, value in placement.items() if key not in ("transform", "residuals")
        }
        if len(compacted) < len(placement):
            shrank.append("constraint_placement")
        out["constraint_placement"] = compacted
    group = out.get("group")
    if op == "surface_group_measure" and isinstance(group, dict):
        # FEAT-065 T1b: the measurement lives in the nested group block; keep
        # its scalars and drop faces/overlap/open_edge_records lists.
        compacted = {key: group[key] for key in SURFACE_GROUP_OUTCOME_KEYS if key in group}
        if len(compacted) < len(group):
            shrank.append("group")
        out["group"] = compacted
    if op == "sketch":
        for field, scalars in (
            ("profile", _SKETCH_PROFILE_KEYS),
            ("native_section", _SKETCH_NATIVE_SECTION_KEYS),
            ("geometry_deviation", _SKETCH_GEOM_DEV_KEYS),
        ):
            block = out.get(field)
            if not isinstance(block, dict):
                continue
            if field == "geometry_deviation" and failed:
                continue
            compacted = {key: block[key] for key in scalars if key in block}
            if field == "geometry_deviation":
                from creo_mechdog.geometry_deviation import COMPACT_STAGE_KEYS, displaced_sample

                stages = block.get("stages")
                if isinstance(stages, dict) and stages:
                    # BUG-241: the per-stage scalars are what makes a compact
                    # record say which stage moved the geometry.
                    compacted["stages"] = {
                        name: {key: stage[key] for key in COMPACT_STAGE_KEYS if key in stage}
                        for name, stage in stages.items()
                        if isinstance(stage, dict)
                    }
                if block.get("exceeds_warning") is True:
                    moved_items = displaced_sample(block.get("sample"), 5)
                    if moved_items:
                        compacted["displaced_sample"] = moved_items
            if compacted != block:
                shrank.append(field)
            out[field] = compacted
    if failed and isinstance(out.get("geometry_deviation"), dict):
        # BUG-241: a refused record keeps its measured deviation, including the
        # per-stage verdicts, so the compact failure result says which stage
        # refused the geometry and by how much.
        from creo_mechdog.geometry_deviation import compact_geometry_deviation

        compacted = compact_geometry_deviation(out["geometry_deviation"])
        if compacted != out["geometry_deviation"]:
            shrank.append("geometry_deviation")
        out["geometry_deviation"] = compacted
    return shrank


def _apply_truncation_markers(
    target: dict[str, Any],
    dropped_fields: list[str],
    tiers: list[str],
) -> None:
    unique_dropped = sorted(dict.fromkeys(dropped_fields))
    target["detail_truncated"] = True
    target["truncated_tiers"] = list(tiers)
    if unique_dropped:
        target["truncated_fields"] = unique_dropped[:20]
    target["truncation_warning"] = _TRUNCATION_WARNING


def _drop_verbose(record: dict[str, Any], *, failed: bool) -> tuple[dict[str, Any], list[str]]:
    """Stage 2a: drop ``verbose`` top-level keys and compact nested bulky sub-blocks."""
    op = record.get("op")
    kept: dict[str, Any] = {}
    dropped: list[str] = []
    for key, value in record.items():
        if key in TRUNCATION_MARKER_KEYS:
            continue
        if effective_tier(key, op=op, failed=failed) == "verbose":
            dropped.append(key)
        else:
            kept[key] = value
    shrank = _project_nested_blocks(kept, op=op, failed=failed)
    dropped.extend(shrank)
    if not dropped:
        return record, []
    _apply_truncation_markers(kept, dropped, ["verbose"])
    return kept, sorted(dict.fromkeys(dropped))


def _status_core(
    record: dict[str, Any],
    *,
    failed: bool,
    prior_dropped: list[str] | None = None,
    tiers: list[str] | None = None,
) -> dict[str, Any]:
    """Stage 2b: keep ``essential`` fields only (including failed-only evidence)."""
    op = record.get("op")
    core: dict[str, Any] = {}
    dropped: list[str] = list(prior_dropped or ())
    for key, value in record.items():
        if key in TRUNCATION_MARKER_KEYS:
            continue
        if effective_tier(key, op=op, failed=failed) == "essential":
            core[key] = value
        else:
            dropped.append(key)
    shrank = _project_nested_blocks(core, op=op, failed=failed)
    dropped.extend(shrank)
    active_tiers = (
        list(tiers)
        if tiers is not None
        else (["verbose", "diagnostic"] if prior_dropped is None else ["diagnostic"])
    )
    _apply_truncation_markers(core, dropped, active_tiers)
    return core


def _trim_order(
    keep: list[Any], operations: list[Any], failed_index: int | None
) -> list[tuple[int, bool]]:
    """Return ``(position, is_failed)`` with non-failed reversed first, failed reversed last."""
    non_failed: list[tuple[int, bool]] = []
    failed_positions: list[tuple[int, bool]] = []
    for position in range(len(keep) - 1, -1, -1):
        record = keep[position]
        if not isinstance(record, dict):
            continue
        is_failed = (failed_index is not None and operations[failed_index] is record) or record.get(
            "execution_status"
        ) == "failed"
        if is_failed:
            failed_positions.append((position, True))
        else:
            non_failed.append((position, False))
    return non_failed + failed_positions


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
    from creo_mechdog.model_queries import RESPONSE_BUDGET, serialized_size

    limit = RESPONSE_BUDGET if budget is None else budget
    if serialized_size(summary) <= limit:
        return summary
    result = summary.get("result")
    # DEV-122: if explicitly selected per-component audit blocks push a large
    # assembly over the compact byte budget, trim their items to the largest
    # prefix that fits instead of cutting them at the 20-item SAMPLE_LIMIT.
    if isinstance(result, dict):
        for block_key in ("component_cylindrical_axes", "component_bounds"):
            if serialized_size(summary) <= limit:
                return summary
            block = result.get(block_key)
            if not isinstance(block, dict) or not isinstance(block.get("items"), list):
                continue
            items = block["items"]
            total_items = len(items)
            lo, hi = 0, total_items
            block["truncated"] = True
            block["total_count"] = total_items
            while lo < hi:
                mid = (lo + hi + 1) // 2
                block["items"] = items[:mid]
                block["returned_count"] = mid
                if serialized_size(summary) <= limit:
                    lo = mid
                else:
                    hi = mid - 1
            block["items"] = items[:lo]
            block["returned_count"] = lo
        if serialized_size(summary) <= limit:
            return summary
    operations = result.get("operations") if isinstance(result, dict) else None
    if not isinstance(operations, list) or not operations:
        # Everything list-shaped is already sample-bounded; whatever is left
        # is protected evidence or a single oversized block. Report honestly.
        if isinstance(result, dict):
            result["result_budget"] = {
                "budget_bytes": limit,
                "serialized_bytes": serialized_size(summary),
                "exceeded": True,
                "note": (
                    "protected failure/rollback/save evidence or one oversized block "
                    "kept in full; use detail=full sections for the rest"
                ),
            }
        return summary
    failed_index = result.get("failed_operation_index")
    failed_index = failed_index if isinstance(failed_index, int) else None
    if failed_index is not None and not 0 <= failed_index < len(operations):
        failed_index = None
    # Stage 1: cap the detailed records at SAMPLE_LIMIT plus one failed record.
    keep = list(operations[:SAMPLE_LIMIT])
    failed_outside = None
    for position in range(SAMPLE_LIMIT, len(operations)):
        record = operations[position]
        if isinstance(record, dict) and record.get("execution_status") == "failed":
            failed_outside = position
            break
    if failed_index is not None and failed_index >= SAMPLE_LIMIT:
        failed_outside = failed_index
    if failed_outside is not None:
        keep.append(operations[failed_outside])
    result["operations_total"] = len(operations)
    result["operations_truncated"] = len(keep) < len(operations)
    result["operations_status_counts"] = _execution_counts(operations)
    result["operations"] = keep
    if serialized_size(summary) <= limit:
        return summary

    order = _trim_order(keep, operations, failed_index)
    prior_dropped_by_pos: dict[int, list[str]] = {}

    # Stage 2a: drop verbose fields first, non-failed records first, failed last.
    for position, is_failed in order:
        record = keep[position]
        trimmed, dropped = _drop_verbose(record, failed=is_failed)
        if dropped:
            keep[position] = trimmed
            prior_dropped_by_pos[position] = dropped
            if serialized_size(summary) <= limit:
                return summary

    # Stage 2b: drop diagnostic fields if still over budget; essential stays intact.
    for position, is_failed in order:
        record = keep[position]
        op = record.get("op")
        if not any(
            key not in TRUNCATION_MARKER_KEYS
            and effective_tier(key, op=op, failed=is_failed) != "essential"
            for key in record
        ):
            continue
        prior = prior_dropped_by_pos.get(position)
        tiers = ["verbose", "diagnostic"] if prior else ["diagnostic"]
        keep[position] = _status_core(
            record,
            failed=is_failed,
            prior_dropped=prior or [],
            tiers=tiers,
        )
        if serialized_size(summary) <= limit:
            return summary

    # Stage 3: essential evidence alone exceeds the budget. Keep it whole.
    result["result_budget"] = {
        "budget_bytes": limit,
        "serialized_bytes": serialized_size(summary),
        "exceeded": True,
        "note": (
            "protected failure/rollback/save evidence kept in full; "
            "use detail=full sections for the rest"
        ),
    }
    return summary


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
