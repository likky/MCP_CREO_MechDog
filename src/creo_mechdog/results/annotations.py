"""Native, sketch and surface result annotations.

Moved verbatim out of :mod:`creo_mechdog.operation_results` (DEV-118).
These annotators reference each other (a profile annotation reuses the
surface group readout), so they stay together in one module."""

from __future__ import annotations

import math
from typing import Any

from creo_mechdog.cut_geometry_context import annotate_cut_geometry_context
from creo_mechdog.results.errors import (
    normalize_feature_errors,
    normalize_guard_receipt,
    normalize_rollback_difference,
    normalize_save_failure,
)
from creo_mechdog.results.limits import _finite_number
from creo_mechdog.results.status import normalize_operations


def annotate_feature_errors(result: dict[str, Any]) -> dict[str, Any]:
    """Project the bounded CompleteFeature error receipt on a failed result.

    Both the report-level block and each operation record's block share the
    same normalization; records without a block are left untouched so legacy
    results never gain synthetic error entries.
    """
    if "feature_errors" in result:
        result["feature_errors"] = normalize_feature_errors(result.get("feature_errors"))
    operations = result.get("operations")
    if isinstance(operations, list):
        for operation in operations:
            if isinstance(operation, dict) and "feature_errors" in operation:
                operation["feature_errors"] = normalize_feature_errors(
                    operation.get("feature_errors")
                )
    return result


def annotate_save_recovery(result: dict[str, Any]) -> dict[str, Any]:
    """Normalize the save/rollback diagnostics without fabricating missing blocks."""
    if "save_failure" in result:
        result["save_failure"] = normalize_save_failure(result.get("save_failure"))
    if "rollback_difference" in result:
        result["rollback_difference"] = normalize_rollback_difference(
            result.get("rollback_difference")
        )
    return result


ALIAS_RECEIPT_KEYS = {
    "sheetmetal_flange": ("miter_cuts", "adjacent_bend_ends_allowed"),
}


def alias_receipts_needed(result: dict[str, Any]) -> bool:
    """Whether executed operations lack a receipt that may exist in aliases."""
    return (
        any(
            isinstance(op, dict)
            and isinstance(op.get("op"), str)
            and (
                op.get("execution_status") == "succeeded"
                or ("execution_status" not in op and op.get("succeeded") is True)
            )
            and isinstance(op.get("label"), str)
            and any(key not in op for key in ALIAS_RECEIPT_KEYS.get(op.get("op"), ()))
            for op in result.get("operations", [])
        )
        if isinstance(result.get("operations"), list)
        else False
    )


def annotate_alias_receipts(result: dict[str, Any], aliases: Any = None) -> None:
    """Copy actual per-feature evidence to its successful operation record.

    Old executors put some receipts only in aliases. Do not infer them from
    requests, borrow an alias for a failed step, or overwrite a native record.
    The query path may supply verified sidecar aliases; this helper does no IO.
    """
    aliases = result.get("aliases") if aliases is None else aliases
    if not isinstance(aliases, dict) or not isinstance(result.get("operations"), list):
        return
    for op in result["operations"]:
        if not isinstance(op, dict):
            continue
        execution = op.get("execution_status")
        if execution != "succeeded" and not (execution is None and op.get("succeeded") is True):
            continue
        label = op.get("label")
        alias = aliases.get(label) if isinstance(label, str) else None
        if not isinstance(alias, dict):
            continue
        kind = op.get("op")
        for key in ALIAS_RECEIPT_KEYS.get(kind, ()) if isinstance(kind, str) else ():
            if key not in op and isinstance(alias.get(key), dict):
                op[key] = alias[key]


def _quilt_id(value: Any) -> int | None:
    return value if type(value) is int and value >= 0 else None


def annotate_quilt_result_ids(result: dict[str, Any]) -> None:
    """Publish only quilt ids tied to the operation by native evidence (BUG-143).

    Merge aliases and operation details are recorded by the native implementation
    after visiting or opening the result quilt. Fill/mirror can instead be
    identified from the final native inspection's exact feature ownership. Zero
    or several matching quilts stay unidentified; geometry similarity, face
    counts, bounding boxes and record order are not evidence.
    """
    operations = result.get("operations")
    if not isinstance(operations, list):
        return
    aliases = result.get("aliases")
    inspection = result.get("inspection")
    quilts = inspection.get("quilts") if isinstance(inspection, dict) else None
    for record in operations:
        if not isinstance(record, dict):
            continue
        kind = record.get("op")
        if not isinstance(kind, str) or kind not in {"mirror", "surface_fill", "quilt_merge"}:
            continue
        if (
            record.get("execution_status") != "succeeded"
            or record.get("effect_status") != "committed"
        ):
            continue
        label = record.get("label")
        alias = aliases.get(label) if isinstance(aliases, dict) and isinstance(label, str) else None
        if not isinstance(alias, dict) or alias.get("op") != kind:
            alias = None
        feature_id = _quilt_id(record.get("feature_id"))
        alias_feature_id = _quilt_id(alias.get("feature_id")) if alias is not None else None
        if feature_id is None:
            feature_id = alias_feature_id

        quilt_id = None
        if kind == "quilt_merge":
            native_id = _quilt_id(record.get("result_quilt_id"))
            alias_id = _quilt_id(alias.get("quilt_id")) if alias is not None else None
            if native_id is not None and alias_id is not None and native_id != alias_id:
                continue
            quilt_id = native_id if native_id is not None else alias_id
        else:
            quilt_id = _quilt_id(record.get("quilt_id"))
            alias_id = _quilt_id(alias.get("quilt_id")) if alias is not None else None
            if quilt_id is not None and alias_id is not None and quilt_id != alias_id:
                continue
            if quilt_id is None and feature_id is not None and isinstance(quilts, list):
                matches = set()
                for quilt in quilts:
                    if not isinstance(quilt, dict):
                        continue
                    candidate = _quilt_id(quilt.get("quilt_id"))
                    owners = quilt.get("feature_ids")
                    if (
                        candidate is not None
                        and isinstance(owners, list)
                        and any(type(owner) is int and owner == feature_id for owner in owners)
                    ):
                        matches.add(candidate)
                if len(matches) == 1:
                    quilt_id = matches.pop()
        if quilt_id is None:
            continue
        record["quilt_id"] = quilt_id
        if alias is not None and (alias_feature_id is None or alias_feature_id == feature_id):
            alias["quilt_id"] = quilt_id


MATERIAL_EFFECT_TOLERANCE_MM3 = 1e-9
ZERO_MATERIAL_ADD_WARNING_THRESHOLD_MM3 = 1e-6
_ADD_MATERIAL_OPS = frozenset({"extrude", "revolve", "sweep", "rib", "thicken"})


def annotate_disconnected_lumps(result: dict[str, Any]) -> None:
    """FEAT-224: surface top-level warnings when a single body holds disconnected solid lumps."""
    warnings = result.get("warnings")
    if not isinstance(warnings, list):
        warnings = []
        created_list = True
    else:
        created_list = False
    added = False
    for operation in result.get("operations") or []:
        if not isinstance(operation, dict):
            continue
        conn = operation.get("connectivity")
        if isinstance(conn, dict) and conn.get("new_disconnected_lump") is True:
            msg = (
                f"Operation '{operation.get('label', '')}' ({operation.get('op', '')}) created a "
                f"disconnected solid lump inside an existing body "
                f"(connected_lumps {conn.get('lumps_before')} -> {conn.get('lumps_after')}). "
                "Verify extrude direction / face-sketch outward normal chirality and total surface area."
            )
            entry = {
                "code": "DISCONNECTED_LUMP_DETECTED",
                "severity": "warning",
                "label": operation.get("label"),
                "lumps_before": conn.get("lumps_before"),
                "lumps_after": conn.get("lumps_after"),
                "message": msg,
            }
            op_warnings = operation.get("warnings")
            if not isinstance(op_warnings, list):
                op_warnings = []
                operation["warnings"] = op_warnings
            op_warnings.append(entry)
            warnings.append(entry)
            added = True
    insp = result.get("inspection")
    bc = insp.get("body_counts") if isinstance(insp, dict) else None
    if not added and isinstance(bc, dict) and bc.get("disconnected_lump_detected") is True:
        msg = (
            f"Model has {bc.get('connected_lumps')} disconnected solid lumps across "
            f"{bc.get('with_material')} material body object(s). Verify extrude directions and "
            "surface contact/area."
        )
        warnings.append(
            {
                "code": "DISCONNECTED_LUMP_DETECTED",
                "severity": "warning",
                "connected_lumps": bc.get("connected_lumps"),
                "with_material": bc.get("with_material"),
                "message": msg,
            }
        )
        added = True
    if added and created_list:
        result["warnings"] = warnings


def annotate_zero_material_add_warnings(
    result: dict[str, Any], inputs: list[dict[str, Any]] | None = None
) -> None:
    """BUG-289 (N5): flag succeeded/committed add-material ops whose delta is ~0 mm3."""
    operations = result.get("operations")
    if not isinstance(operations, list):
        return
    zero_labels: list[str] = []
    for idx, record in enumerate(operations):
        if not isinstance(record, dict):
            continue
        op_name = record.get("op")
        if not isinstance(op_name, str) or op_name not in _ADD_MATERIAL_OPS:
            continue
        if (
            record.get("execution_status") != "succeeded"
            or record.get("effect_status") != "committed"
        ):
            continue
        req = (
            inputs[idx]
            if isinstance(inputs, list) and idx < len(inputs) and isinstance(inputs[idx], dict)
            else {}
        )
        mode = record.get("mode") or req.get("mode") or "add"
        if mode != "add":
            continue
        delta = record.get("material_delta_mm3")
        if isinstance(delta, bool) or not isinstance(delta, (int, float)):
            continue
        if (
            not math.isfinite(float(delta))
            or abs(float(delta)) >= ZERO_MATERIAL_ADD_WARNING_THRESHOLD_MM3
        ):
            continue
        label = str(record.get("label") or req.get("label") or f"op_{idx}")
        zero_labels.append(label)
        note = (
            f"Add operation '{label}' succeeded with ~0 mm3 volume change "
            f"(material_delta_mm3={float(delta):.6g}); the new solid may lie completely inside "
            "an existing body or the sketch plane/depth may be mispositioned."
        )
        record["zero_material_delta_note"] = note
        warn_entry = {
            "code": "zero_material_delta",
            "label": label,
            "op": record.get("op"),
            "material_delta_mm3": float(delta),
            "message": note,
        }
        op_warnings = record.get("warnings")
        if not isinstance(op_warnings, list):
            op_warnings = []
            record["warnings"] = op_warnings
        if not any(
            (isinstance(w, dict) and w.get("code") == "zero_material_delta")
            or w == "zero_material_delta"
            for w in op_warnings
        ):
            op_warnings.append(warn_entry)
        res_warnings = result.get("warnings")
        if not isinstance(res_warnings, list):
            res_warnings = []
            result["warnings"] = res_warnings
        res_warnings.append(warn_entry)
    if zero_labels:
        result["zero_material_delta_count"] = len(zero_labels)
        result["zero_material_delta_labels"] = zero_labels


def material_effect_from_delta(delta: Any) -> str | None:
    """BUG-192: derive 'added' / 'removed' / 'unchanged' from measured material_delta_mm3."""
    if isinstance(delta, bool) or not isinstance(delta, (int, float)):
        return None
    value = float(delta)
    if not math.isfinite(value):
        return None
    if value > MATERIAL_EFFECT_TOLERANCE_MM3:
        return "added"
    if value < -MATERIAL_EFFECT_TOLERANCE_MM3:
        return "removed"
    return "unchanged"


def annotate_material_effect(result: dict[str, Any]) -> None:
    """Attach material_effect alongside material_delta_mm3 on measured operations."""
    operations = result.get("operations")
    if not isinstance(operations, list):
        return
    for record in operations:
        if not isinstance(record, dict):
            continue
        if "material_delta_mm3" not in record and record.get("op") != "draft":
            continue
        record["material_effect"] = material_effect_from_delta(record.get("material_delta_mm3"))


def annotate_guard_result(result: dict[str, Any]) -> dict[str, Any]:
    """Normalize C++ operation_guard fields and propagate pre-flight unchanged evidence."""
    if "guard" in result:
        normalized = normalize_guard_receipt(result.get("guard"))
        if normalized is not None:
            result["guard"] = normalized
            if normalized["error_code"] and not result.get("error_code"):
                result["error_code"] = normalized["error_code"]
            if normalized["pre_flight_rejection"] and not normalized["mutation_started"]:
                result["model_unchanged"] = True
    return result


def annotate_native_result(
    result: dict[str, Any],
    *,
    readonly: bool,
    inputs: list[dict[str, Any]] | None = None,
    is_new_model: bool = False,
) -> dict[str, Any]:
    """Normalize an accepted native result before it is persisted on the job."""
    # BUG-097 L2: the error receipt is projected even when no operation list
    # exists (a worker-level failure may still carry the structured block).
    annotate_feature_errors(result)
    annotate_guard_result(result)
    # BUG-113: the save/rollback diagnostics keep their raw codes and bounded
    # difference visible on the persisted terminal state.
    annotate_save_recovery(result)
    # FEAT-012/FEAT-008: the bounded failure context rides every failed result,
    # including a failure that never reached an operation (index stays null).
    from creo_mechdog.failure_context import annotate_failed_operation

    annotate_failed_operation(result, inputs)
    operations = result.get("operations")
    if not isinstance(operations, list):
        # No operation record exists (for example the worker never delivered a
        # result). Do not synthesize executed outcomes; leave the field absent.
        return result
    failed_index = result.get("failed_operation_index")
    from creo_mechdog.terminal_effect import cleanup_is_trusted

    result["operations"] = normalize_operations(
        operations,
        job_status="succeeded" if result.get("success") else "failed",
        rollback_confirmed=result.get("rollback_succeeded") is True,
        readonly=readonly,
        failed_index=failed_index if isinstance(failed_index, int) else None,
        cleanup_confirmed=cleanup_is_trusted(result, is_new_model=is_new_model),
    )
    annotate_alias_receipts(result)
    annotate_quilt_result_ids(result)
    from creo_mechdog.geometry_deviation import normalize_solver_receipt

    for operation in result["operations"]:
        if "solver" in operation:
            operation["solver"] = normalize_solver_receipt(operation["solver"])
    annotate_revolve_axis(result)
    annotate_extrude_depth(result, inputs)
    annotate_source_area_status(result)
    annotate_offset_distance_status(result)
    annotate_kept_side_basis(result)
    annotate_surface_group(result)
    annotate_surface_curvature(result)
    annotate_surface_quality(result)
    annotate_sketch_origin_diagnostics(result)
    annotate_sketch_shifted(result)
    annotate_cut_geometry_context(result)
    # BUG-241: the parse and analytic profile-check stages reach the result next
    # to the native ones, so a refused sketch can be told apart from a profile
    # that was already open before the solver ran.
    if inputs is not None:
        from creo_mechdog.geometry_deviation import attach_python_stage_evidence

        attach_python_stage_evidence(result, inputs)
    # BUG-240: keep one line of the cut receipt on the bounded failure block so
    # a zero-material cut is diagnosable from the compact summary.
    from creo_mechdog.cut_geometry_context import attach_failed_operation_summary

    attach_failed_operation_summary(result)
    # BUG-241: the same for the measured geometry deviation of the failing record.
    from creo_mechdog.geometry_deviation import attach_failed_operation_geometry_deviation

    attach_failed_operation_geometry_deviation(result)
    annotate_material_effect(result)
    annotate_zero_material_add_warnings(result, inputs)
    annotate_disconnected_lumps(result)
    if inputs is not None:
        annotate_profiles(result, inputs)
        annotate_cut_volume_check(result, inputs)
        annotate_arc_geometry(result, inputs)
        annotate_feature_state(result, inputs)
        annotate_standard_hole(result, inputs)
    if result.get("panel_execution_unconfirmed") is True:
        # The panel exit did not confirm the requested operation. Native
        # success and rollback claims cannot establish its final effect, even
        # when they were supplied explicitly on an operation record. Apply
        # this before any job detail is split or persisted.
        for operation in result["operations"]:
            if operation.get("effect_status") in ("committed", "rolled_back"):
                operation["effect_status"] = "unknown"
    return result


def annotate_cut_volume_check(
    result: dict[str, Any], inputs: list[dict[str, Any]]
) -> dict[str, Any]:
    """BUG-174/BUG-183: compare finite cut removal against analytic or solved prism volume.

    Advisory diagnostic only (never fails or rolls back a partial-overlap cut).
    Flags ``low_removal_warning=true`` when a blind or symmetric cut removes less
    than 5% of ``section_area_mm2 * effective_depth_mm`` (using analytic
    ``profile.material_area_mm2`` or native ``solved_section_area_mm2`` fallback
    for B-spline sections). Also annotates closed B-spline sketches with an
    advisory ``b_spline_cut_risk`` receipt.

    A ``through_all`` (or other non-prism) cut has no analytic depth, so the
    expected volume and ratio stay null instead of the receipt vanishing: the
    measured ``material_removed_mm3`` (and, when the native probe published it,
    the ``material_delta_mm3`` cross-check) must stay visible in the compact
    view — a cut whose fields all disappeared was exactly the BUG-153 blind spot.
    """
    operations = result.get("operations")
    if not isinstance(operations, list) or not isinstance(inputs, list):
        return result
    from creo_mechdog import profile_checks

    sketch_areas: dict[str, float] = {}
    sketch_solved_areas: dict[str, float] = {}
    sketch_bsplines: dict[str, int] = {}
    for record in operations:
        if not isinstance(record, dict) or record.get("op") != "sketch":
            continue
        label = record.get("label")
        profile = record.get("profile")
        area = profile.get("material_area_mm2") if isinstance(profile, dict) else None
        if isinstance(label, str) and label and type(area) in (int, float) and area > 0:
            sketch_areas[label] = float(area)
        native_sec = record.get("native_section")
        if isinstance(native_sec, dict):
            solved_area = _finite_number(native_sec.get("solved_section_area_mm2"))
            if isinstance(label, str) and label and solved_area is not None and solved_area > 0:
                sketch_solved_areas[label] = solved_area
            bspline_count = native_sec.get("b_spline_entities")
            closed_count = native_sec.get("closed_contours")
            if isinstance(bspline_count, int) and bspline_count > 0:
                if isinstance(label, str) and label:
                    sketch_bsplines[label] = bspline_count
                if isinstance(closed_count, int) and closed_count > 0:
                    record.setdefault(
                        "b_spline_cut_risk",
                        {
                            "risk": "creo_bspline_cut_zero_or_undercut",
                            "b_spline_entities": bspline_count,
                            "closed_contours": closed_count,
                            "advisory": True,
                            "advice": (
                                "Closed sketch contains B-spline entities. Creo can report zero "
                                "removal or silent under-cut when extrude mode='cut' consumes a "
                                "closed B-spline section; verify cut_volume_check and "
                                "solved_section_area_mm2 after cutting, or create the B-spline "
                                "with approximation_segments if an approximation is acceptable."
                            ),
                        },
                    )
    aliases = result.get("aliases")
    if isinstance(aliases, dict):
        for label, entry in aliases.items():
            if label in sketch_areas or not isinstance(entry, dict):
                continue
            geom = entry.get("geometry")
            if isinstance(geom, list) and geom:
                try:
                    summary = profile_checks.inspect_profile({"entities": geom})
                except Exception:
                    continue
                area = summary.get("material_area_mm2") if isinstance(summary, dict) else None
                if type(area) in (int, float) and area > 0:
                    sketch_areas[label] = float(area)

    for position, record in enumerate(operations):
        if not isinstance(record, dict) or record.get("op") != "extrude":
            continue
        source = inputs[position] if position < len(inputs) else None
        if not isinstance(source, dict) or source.get("mode") != "cut":
            continue
        removed = _finite_number(record.get("material_removed_mm3"))
        if removed is None or removed <= 0:
            # Fallback: a cut whose removal only reached the before/after probe.
            delta = _finite_number(record.get("material_delta_mm3"))
            if delta is not None and delta < 0:
                removed = -delta
        if removed is None or removed <= 0:
            continue
        depth_block = record.get("extrude_depth")
        depth_type = (
            depth_block.get("effective_depth_type")
            if isinstance(depth_block, dict)
            else source.get("depth_type", "blind")
        )
        depth = (
            _finite_number(depth_block.get("effective_depth_mm"))
            if isinstance(depth_block, dict)
            else _finite_number(source.get("depth"))
        )
        depth2 = (
            _finite_number(depth_block.get("effective_depth2_mm"))
            if isinstance(depth_block, dict)
            else _finite_number(source.get("depth2"))
        )
        if depth_type == "blind" and depth is not None and depth2 is not None and depth2 > 0:
            depth = depth + depth2
        sketch_ref = source.get("sketch")
        analytic_area = sketch_areas.get(sketch_ref) if isinstance(sketch_ref, str) else None
        rec_native_sec = record.get("native_section")
        solved_area = _finite_number(record.get("solved_section_area_mm2"))
        if solved_area is None and isinstance(rec_native_sec, dict):
            solved_area = _finite_number(rec_native_sec.get("solved_section_area_mm2"))
        if solved_area is None and isinstance(sketch_ref, str):
            solved_area = sketch_solved_areas.get(sketch_ref)
        if analytic_area is not None and analytic_area > 0:
            area = analytic_area
            area_source = "analytic_profile"
        elif solved_area is not None and solved_area > 0:
            area = solved_area
            area_source = "native_solved_section"
        else:
            continue
        bsplines = 0
        if isinstance(rec_native_sec, dict) and isinstance(
            rec_native_sec.get("b_spline_entities"), int
        ):
            bsplines = rec_native_sec["b_spline_entities"]
        elif isinstance(sketch_ref, str):
            bsplines = sketch_bsplines.get(sketch_ref, 0)
        depth2_type = (
            depth_block.get("effective_depth2_type")
            if isinstance(depth_block, dict)
            else source.get("depth2_type")
        )
        prism_expected = (
            depth_type in ("blind", "symmetric")
            and depth2_type not in ("to_next", "to_surface")
            and depth is not None
            and depth > 0
        )
        if prism_expected:
            expected = area * depth
            if expected <= 0 or not math.isfinite(expected):
                continue
            ratio: float | None = removed / expected
            low: bool | None = ratio < 0.05
            note = (
                "Cut removed less than 5% of the expected prism volume "
                "(profile_area_mm2 * effective_depth_mm); verify cut direction and "
                "whether the sketch profile overlaps the solid body"
                if low
                else "Cut removal ratio is within normal partial/full intersection range"
            )
        else:
            expected = None
            ratio = None
            low = None
            note = (
                f"depth_type={depth_type} has no analytic prism depth; expected volume and "
                "removal ratio are not evaluated. Compare material_removed_mm3 against "
                "solved_section_area_mm2 times the real penetrated thickness"
            )
        if bsplines > 0:
            note += (
                "; section contains B-spline entities (Creo can silently under-cut closed "
                "B-spline profiles — compare solved_section_area_mm2 against actual_removed_mm3 / "
                "effective_depth_mm or use approximation_segments)"
            )
        check_block: dict[str, Any] = {
            "profile_area_mm2": area,
            "area_source": area_source,
            "solved_section_area_mm2": solved_area,
            "effective_depth_mm": depth,
            "depth_type": depth_type,
            "expected_prism_volume_mm3": expected,
            "actual_removed_mm3": removed,
            "removal_ratio": ratio,
            "low_removal_warning": low,
            "warning_threshold_ratio": 0.05 if prism_expected else None,
            "note": note,
        }
        delta = _finite_number(record.get("material_delta_mm3"))
        if delta is not None:
            check_block["material_delta_mm3"] = delta
            consistent = math.isclose(-delta, removed, rel_tol=1e-6, abs_tol=1e-6)
            check_block["delta_matches_removed"] = consistent
        if bsplines > 0:
            check_block["b_spline_entities"] = bsplines
            check_block["b_spline_cut_risk"] = True
        record["cut_volume_check"] = check_block
    return result


def annotate_standard_hole(result: dict[str, Any], inputs: list[dict[str, Any]]) -> dict[str, Any]:
    """FEAT-035: compose the frozen standard-hole receipt from table plus readback.

    ``thread_metadata`` names the applied table row (series, size, thread depth,
    table identity). ``thread_metadata_verified`` is decided only by the native
    readback of the created feature: a missing or mismatched readback stays
    ``false`` and is never inferred from the request.
    """
    operations = result.get("operations")
    if not isinstance(operations, list) or not isinstance(inputs, list):
        return result
    from creo_mechdog.hole_standards import resolve_standard_hole

    for position, record in enumerate(operations):
        if not isinstance(record, dict) or record.get("op") != "hole":
            continue
        source = inputs[position] if position < len(inputs) else None
        standard = source.get("standard") if isinstance(source, dict) else None
        if not isinstance(standard, dict):
            continue
        try:
            row = resolve_standard_hole(str(standard.get("series")), str(standard.get("size")))
        except ValueError:
            continue
        readback = record.get("thread_readback")
        record["thread_metadata"] = {
            "series": row["series"],
            "size": row["size"],
            "thread_depth_mm": standard.get("thread_depth"),
            "table_id": row["table_id"],
            "table_sha256": row["table_sha256"],
        }
        record["thread_metadata_verified"] = bool(
            isinstance(readback, dict) and readback.get("verified") is True
        )
        if isinstance(readback, dict):
            record["thread_readback"] = readback
    return result


def annotate_feature_state(result: dict[str, Any], inputs: list[dict[str, Any]]) -> dict[str, Any]:
    """Project each feature_state input's target detail onto its own record.

    T02 keeps one terminal record per input; the per-target before/after list
    is a specialized field of that single record. The native executor owns the
    detail, so a missing list stays missing and is never fabricated here.
    """
    from creo_mechdog import feature_state

    operations = result.get("operations")
    if not isinstance(operations, list) or not isinstance(inputs, list):
        return result
    for position, operation in enumerate(operations):
        if not isinstance(operation, dict) or operation.get("op") != "feature_state":
            continue
        source = inputs[position] if position < len(inputs) else None
        if not (isinstance(source, dict) and source.get("op") == "feature_state"):
            continue
        targets = source.get("targets")
        if isinstance(targets, list):
            feature_state.project_operation(operation, targets)
    return result


def _profile_summary(entities: list[dict[str, Any]], tolerance: float | None) -> dict[str, Any]:
    from creo_mechdog.profile_diagnostics import CLOSURE_TOLERANCE_MM, analyze_profile
    from creo_mechdog.weldability import weldability_from_report

    report = analyze_profile(entities, tolerance or CLOSURE_TOLERANCE_MM)
    near = report["categories"]["near_tolerance"]
    # BUG-049/N03: keep bounded endpoint-gap observability in the public
    # projection. The items list is already capped and truncated by the
    # analyzer; the total count and the truncation flag survive the projection
    # so a bounded sample never hides the population size.
    has_spline = any(isinstance(e, dict) and e.get("type") == "spline" for e in (entities or ()))
    summary: dict[str, Any] = {
        "source": "input",
        # P-A (2026-11-08 Creo 10 feedback): this area comes from the supplied
        # sketch entities, not from the kernel's removed section. The method
        # label keeps a downstream volume check from treating it as native.
        "method": report.get("method", "analytic-input"),
        "analysis": report["analysis"],
        "arc_geometry": report.get("arc_geometry", []),
        "entity_count": report["entity_count"],
        "input_entity_count": len(entities) if isinstance(entities, list) else 0,
        "sampled_segment_count": report["entity_count"],
        "contour_count": report["contour_count"],
        "closed_contour_count": report["closed_contour_count"],
        "open_contour_count": report["open_contour_count"],
        "material_area_mm2": report["material_area_mm2"],
        "material_area_basis": report.get("material_area_basis"),
        "area_status": report.get(
            "area_status", "complete" if report.get("analysis") == "complete" else "partial"
        ),
        "area_unavailable_reason": report.get("area_unavailable_reason"),
        "unsupported_entities": report.get("unsupported_entities", []),
        "categories": {name: entry["count"] for name, entry in report["categories"].items()},
        "closure_tolerance_mm": report["closure_tolerance_mm"],
        "max_endpoint_gap_mm": max(
            (contour["max_join_gap_mm"] for contour in report["contours"]), default=0.0
        ),
        "near_tolerance_pairs": {
            "total": near["count"],
            "truncated": near["truncated"],
            "sample": [
                {"entities": item["entities"], "gap_mm": item["gap_mm"]} for item in near["items"]
            ],
        },
        # BUG-101: closure at 1e-4 mm is not weldability. Report the measured
        # endpoint-welding verdict (and the bounded pairs behind it) at sketch
        # time so a caller is not surprised by a later extrude -1.
        "weldability": weldability_from_report(report),
    }
    if has_spline:
        summary["contains_interpolating_spline"] = True
        summary["area_fidelity_note"] = (
            "analytic-input-only: interpolating spline mid-segments may diverge from "
            "Creo PRO_2D_SPLINE; verify section_area_agreement or use b_spline.through_points"
        )
    return summary


def _source_for(
    operation: dict[str, Any], inputs: list[dict[str, Any]], position: int
) -> dict[str, Any] | None:
    """Locate the input record behind one operation result, if it is unambiguous."""

    def same_label(item: dict[str, Any]) -> bool:
        # Geometry updates carry no label on either side while the native
        # record reports the empty string (FEAT-034/T02).
        return str(item.get("label") or "") == str(operation.get("label") or "")

    source = inputs[position] if position < len(inputs) else None
    if not (
        isinstance(source, dict) and source.get("op") == operation.get("op") and same_label(source)
    ):
        matches = [
            item
            for item in inputs
            if isinstance(item, dict) and item.get("op") == operation.get("op") and same_label(item)
        ]
        source = matches[0] if len(matches) == 1 else None
    return source if isinstance(source, dict) else None


def annotate_profiles(result: dict[str, Any], inputs: list[dict[str, Any]]) -> dict[str, Any]:
    """Attach the analytic input contour report to every sketch result (T06).

    The native section summary is a separate field supplied by the executor;
    this report describes the supplied coordinates and never replaces it.
    """
    operations = result.get("operations")
    if not isinstance(operations, list) or not isinstance(inputs, list):
        return result
    for position, operation in enumerate(operations):
        if not isinstance(operation, dict) or operation.get("op") != "sketch":
            continue
        source = _source_for(operation, inputs, position)
        if isinstance(source, dict):
            if isinstance(source.get("bspline_fit"), list) and source["bspline_fit"]:
                operation["bspline_fit"] = source["bspline_fit"]
            if isinstance(source.get("bspline_fairness"), list) and source["bspline_fairness"]:
                operation["bspline_fairness"] = source["bspline_fairness"]
        entities = source.get("entities") if isinstance(source, dict) else None
        if not isinstance(entities, list) or not entities:
            continue
        try:
            operation["profile"] = _profile_summary(
                entities, source.get("closure_tolerance_mm") if source else None
            )
            # FEAT-160 (N1): cross-check analytic input area against Creo kernel solved area.
            analytic_area = _finite_number(operation["profile"].get("material_area_mm2"))
            native_sec = operation.get("native_section")
            kernel_area = (
                _finite_number(native_sec.get("solved_section_area_mm2"))
                if isinstance(native_sec, dict)
                else None
            )
            if analytic_area is not None and analytic_area > 0.0 and kernel_area is not None:
                delta_mm2 = kernel_area - analytic_area
                delta_pct = (delta_mm2 / analytic_area) * 100.0
                status = "ok" if abs(delta_pct) <= 0.5 else "mismatch"
                agreement: dict[str, Any] = {
                    "analytic_mm2": round(analytic_area, 6),
                    "kernel_mm2": round(kernel_area, 6),
                    "delta_mm2": round(delta_mm2, 6),
                    "delta_pct": round(delta_pct, 4),
                    "threshold_pct": 0.5,
                    "status": status,
                }
                if status == "mismatch":
                    agreement["severity"] = "error"
                    msg = (
                        f"Sketch '{operation.get('label', '')}' analytic area ({analytic_area:.4f} mm2) "
                        f"diverges from Creo kernel solved area ({kernel_area:.4f} mm2) by "
                        f"{delta_pct:+.2f}% (>0.5% threshold). Interpolating spline mid-segments "
                        "are not covered by control-point geometry_deviation; prefer b_spline "
                        "with through_points (omit degree for <4 points or supply "
                        "start_tangent/end_tangent for cubic, and keep dimensioning='auto' or "
                        "'coordinates' rather than 'autodim') or denser interpolation points."
                    )
                    agreement["warning"] = msg
                    warn_entry = {
                        "code": "SKETCH_AREA_MISMATCH",
                        "severity": "error",
                        "label": operation.get("label"),
                        "analytic_mm2": round(analytic_area, 6),
                        "kernel_mm2": round(kernel_area, 6),
                        "delta_pct": round(delta_pct, 4),
                        "message": msg,
                    }
                    op_warnings = operation.get("warnings")
                    if not isinstance(op_warnings, list):
                        op_warnings = []
                        operation["warnings"] = op_warnings
                    op_warnings.append(warn_entry)
                    res_warnings = result.get("warnings")
                    if not isinstance(res_warnings, list):
                        res_warnings = []
                        result["warnings"] = res_warnings
                    res_warnings.append(warn_entry)
                elif abs(delta_pct) > 0.05:
                    # BUG-339: surface subtle >0.05% solved-section area drift
                    # (e.g. autodim or relaxed geometry_tolerance_mm on curved
                    # profiles) as a top-level warning while preserving status='ok'.
                    agreement["severity"] = "warning"
                    msg = (
                        f"Sketch '{operation.get('label', '')}' analytic area ({analytic_area:.4f} mm2) "
                        f"drifted from Creo kernel solved area ({kernel_area:.4f} mm2) by "
                        f"{delta_pct:+.4f}% (>0.05% precision notice). Check solver.geometry_deviation "
                        "and solver.rigid_solve; consider splitting large-radius/tangent arcs or "
                        "tightening geometry_tolerance_mm if sub-0.05% fidelity is required."
                    )
                    agreement["warning"] = msg
                    warn_entry = {
                        "code": "SKETCH_AREA_DRIFT_WARNING",
                        "severity": "warning",
                        "label": operation.get("label"),
                        "analytic_mm2": round(analytic_area, 6),
                        "kernel_mm2": round(kernel_area, 6),
                        "delta_pct": round(delta_pct, 4),
                        "message": msg,
                    }
                    op_warnings = operation.get("warnings")
                    if not isinstance(op_warnings, list):
                        op_warnings = []
                        operation["warnings"] = op_warnings
                    op_warnings.append(warn_entry)
                    res_warnings = result.get("warnings")
                    if not isinstance(res_warnings, list):
                        res_warnings = []
                        result["warnings"] = res_warnings
                    res_warnings.append(warn_entry)
                operation["section_area_agreement"] = agreement
        except (KeyError, TypeError, ValueError):
            # Diagnostics must never turn a delivered native result into a
            # failure; record that the input report is unavailable instead.
            operation["profile"] = {"source": "input", "analysis": "unavailable"}
    return result


_ARC_ACTUAL_FIELDS = (
    "query_code",
    "frame",
    "start_uv",
    "end_uv",
    "center_uv",
    "radius_mm",
    "start_tangent_uv",
    "end_tangent_uv",
    "dir",
    "sweep_deg",
)


_ARC_MEASURED_FIELDS = (
    "start_uv",
    "end_uv",
    "start_tangent_uv",
    "end_tangent_uv",
    "dir",
    "sweep_deg",
)


def _unknown_arc_actual(query_code: Any = None) -> dict[str, Any]:
    entry: dict[str, Any] = {"source": "unknown", "query_code": query_code, "frame": None}
    entry.update({key: None for key in _ARC_ACTUAL_FIELDS if key not in entry})
    return entry


def project_arc_echo(entities: list[dict[str, Any]], measured: Any) -> list[dict[str, Any]]:
    """Project the executor's measured arc geometry onto the input arcs (FEAT-034).

    Reported values are only ever the executor's own query result (``source=
    "native"``) or explicitly unknown with the raw query code. Requested input
    values are never echoed here as measured geometry.
    """
    by_name: dict[str, dict[str, Any]] = {}
    if isinstance(measured, list):
        for item in measured:
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                by_name[item["name"]] = item
    projection: list[dict[str, Any]] = []
    for entity in entities:
        if not isinstance(entity, dict) or entity.get("type") != "arc":
            continue
        name = str(entity.get("name"))
        record = by_name.get(name)
        if isinstance(record, dict) and record.get("source") in ("native", "unknown"):
            entry = {"name": name, "source": record["source"]}
            entry.update({key: record.get(key) for key in _ARC_ACTUAL_FIELDS})
            if entry["source"] == "native" and any(
                entry[key] is None for key in _ARC_MEASURED_FIELDS
            ):
                entry = {"name": name, **_unknown_arc_actual(record.get("query_code"))}
            projection.append(entry)
        else:
            projection.append({"name": name, **_unknown_arc_actual()})
    return projection


_REVOLVE_AXIS_SOURCES = ("explicit", "internal_centerline", "unknown")


_REVOLVE_AXIS_KINDS = ("datum_axis", "surface", "section_centerline", "unknown")


_REVOLVE_AXIS_FRAMES = ("model", "sketch_local")


_REVOLVE_AXIS_RESOLUTION_FIELDS = (
    "feature_axis_query_code",
    "axis_item_query_code",
    "axis_surface_query_code",
    "section_centerline_count",
    "section_query_code",
)


def _finite_vector(value: Any, size: int) -> list[float] | None:
    if not isinstance(value, list) or len(value) != size:
        return None
    if any(type(item) not in (int, float) or not math.isfinite(item) for item in value):
        return None
    return [float(item) for item in value]


def _axis_code(value: Any) -> int | None:
    return value if type(value) is int else None


def _unknown_revolve_axis() -> dict[str, Any]:
    return {
        "source": "unknown",
        "kind": "unknown",
        "id": None,
        "frame": None,
        "origin": None,
        "direction": None,
        "length_unit": None,
        "geometry_known": False,
        "query_code": None,
        "resolution": {key: None for key in _REVOLVE_AXIS_RESOLUTION_FIELDS},
    }


def normalize_revolve_axis(block: Any) -> dict[str, Any] | None:
    """Validate the executor's resolved revolve-axis report (FEAT-008/T09B).

    Values are only ever the executor's own query results; request parameters
    are never echoed as measured geometry. A record whose measured fields
    cannot be trusted degrades to explicit unknown (null values plus the raw
    query codes) instead of keeping numbers of unclear provenance. A missing
    block stays missing (legacy jobs) and is never fabricated from inputs.
    """
    if not isinstance(block, dict):
        return _unknown_revolve_axis()
    source = block.get("source")
    kind = block.get("kind")
    frame = block.get("frame")
    entry = _unknown_revolve_axis()
    entry["source"] = source if source in _REVOLVE_AXIS_SOURCES else "unknown"
    entry["kind"] = kind if kind in _REVOLVE_AXIS_KINDS else "unknown"
    feature_id = block.get("id")
    entry["id"] = feature_id if type(feature_id) is int and feature_id >= 0 else None
    entry["length_unit"] = (
        block.get("length_unit") if isinstance(block.get("length_unit"), dict) else None
    )
    entry["query_code"] = _axis_code(block.get("query_code"))
    resolution = block.get("resolution")
    if isinstance(resolution, dict):
        for key in _REVOLVE_AXIS_RESOLUTION_FIELDS:
            entry["resolution"][key] = _axis_code(resolution.get(key))
    frame_ok = frame in _REVOLVE_AXIS_FRAMES
    size = 3 if frame == "model" else 2
    origin = _finite_vector(block.get("origin"), size) if frame_ok else None
    direction = _finite_vector(block.get("direction"), size) if frame_ok else None
    known = block.get("geometry_known") is True
    if known and frame_ok and origin is not None and direction is not None:
        entry["frame"] = frame
        entry["origin"] = origin
        entry["direction"] = direction
        entry["geometry_known"] = True
    return entry


def annotate_revolve_axis(result: dict[str, Any]) -> dict[str, Any]:
    """Normalize the revolve_axis block on each revolve operation record.

    The request's axis is never read here: an unreported or uninterpretable
    axis stays unknown rather than being backfilled from the request.
    """
    operations = result.get("operations")
    if not isinstance(operations, list):
        return result
    for operation in operations:
        if not isinstance(operation, dict) or operation.get("op") != "revolve":
            continue
        if "revolve_axis" not in operation:
            continue
        operation["revolve_axis"] = normalize_revolve_axis(operation.get("revolve_axis"))
    return result


# W05: frozen receipt of "what the caller asked for" vs "what the created
# feature tree stored". A null request field means the field was omitted (the
# omission is captured before schema defaults are applied); a null effective
# field means the tree did not yield a value. Neither side is backfilled from
# the other, and through_all never gains a fabricated blind depth.
EXTRUDE_DEPTH_FIELDS = (
    "source",
    "query_code",
    "requested_depth_type",
    "requested_depth_mm",
    "effective_depth_type",
    "effective_depth_mm",
    "defaulted_fields",
)


EXTRUDE_DEPTH_TYPES = ("blind", "through_all", "symmetric", "to_next", "to_surface")
EXTRUDE_DEPTH2_TYPES = ("blind", "to_next", "to_surface")


EXTRUDE_DEPTH_SOURCES = ("feature_tree", "unknown")


EXTRUDE_DEPTH_DEFAULTED = ("depth", "depth_type")


def _finite_scalar(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def normalize_extrude_depth(block: Any) -> dict[str, Any]:
    entry: dict[str, Any] = {key: None for key in EXTRUDE_DEPTH_FIELDS}
    entry["source"] = "unknown"
    entry["defaulted_fields"] = []
    if not isinstance(block, dict):
        return entry
    source = block.get("source")
    entry["source"] = source if source in EXTRUDE_DEPTH_SOURCES else "unknown"
    code = block.get("query_code")
    entry["query_code"] = code if type(code) is int else None
    requested_type = block.get("requested_depth_type")
    entry["requested_depth_type"] = (
        requested_type if requested_type in EXTRUDE_DEPTH_TYPES else None
    )
    entry["requested_depth_mm"] = _finite_scalar(block.get("requested_depth_mm"))
    effective_type = block.get("effective_depth_type")
    entry["effective_depth_type"] = (
        effective_type if effective_type in EXTRUDE_DEPTH_TYPES else None
    )
    entry["effective_depth_mm"] = _finite_scalar(block.get("effective_depth_mm"))
    for extra_key in (
        "requested_depth2_mm",
        "effective_depth2_mm",
        "effective_total_depth_mm",
        "requested_draft_angle_deg",
        "effective_draft_angle_deg",
    ):
        val = _finite_scalar(block.get(extra_key))
        if val is not None:
            entry[extra_key] = val
    for depth2_type_key in ("requested_depth2_type", "effective_depth2_type"):
        val_str = block.get(depth2_type_key)
        if val_str in EXTRUDE_DEPTH2_TYPES:
            entry[depth2_type_key] = val_str
    if isinstance(block.get("draft_enabled"), bool):
        entry["draft_enabled"] = block["draft_enabled"]
    defaulted = block.get("defaulted_fields")
    if isinstance(defaulted, list):
        entry["defaulted_fields"] = [
            field for field in EXTRUDE_DEPTH_DEFAULTED if field in defaulted
        ]
    # 0.50.1 feedback report II-1 (Creo 9 dispatch B): direction="symmetric"
    # carries the TOTAL span (Creo PRO_EXT_DEPTH_SYMMETRIC semantics), so
    # depth=74 builds +/-37 mm. Spell the interpretation out on the receipt
    # so both sides can be verified without re-deriving the convention.
    if entry["effective_depth_type"] == "symmetric":
        value = entry["effective_depth_mm"]
        if value is not None:
            entry["depth_semantics"] = "total_span"
            entry["per_side_mm"] = value / 2.0
    return entry


def annotate_symmetric_depth_semantics(entry: dict[str, Any], direction: Any) -> None:
    """Label the request side of a direction="symmetric" extrude.

    The public API spells the symmetric depth mode as ``direction`` (depth_type
    is only blind/through_all), so the requested breakdown is derived from the
    operation's direction when the depth block alone cannot know it. Only real
    request values are halved; nothing is backfilled.
    """
    if direction != "symmetric":
        return
    entry.setdefault("depth_semantics", "total_span")
    requested = entry.get("requested_depth_mm")
    if isinstance(requested, (int, float)) and not isinstance(requested, bool):
        entry.setdefault("requested_per_side_mm", float(requested) / 2.0)


def annotate_extrude_depth(result: dict[str, Any], inputs: Any = None) -> dict[str, Any]:
    """Normalize the extruded feature's depth receipt on its own record.

    A record without the block (legacy jobs or a failed create) is left alone;
    the projection never invents a receipt from the request.
    """
    operations = result.get("operations")
    if not isinstance(operations, list):
        return result
    input_list = inputs if isinstance(inputs, list) else []
    for position, operation in enumerate(operations):
        if not isinstance(operation, dict) or operation.get("op") != "extrude":
            continue
        if "extrude_depth" not in operation:
            continue
        entry = normalize_extrude_depth(operation.get("extrude_depth"))
        direction = operation.get("direction")
        if direction is None and position < len(input_list):
            source = input_list[position]
            if isinstance(source, dict):
                direction = source.get("direction")
        annotate_symmetric_depth_semantics(entry, direction)
        operation["extrude_depth"] = entry
    return result


# BUG-112: surface_offset reports the source quilt area beside this receipt.
# ``available`` is only ever the executor's own success flag; a failed Init, a
# successful Init without a handle, or a failed measurement stays unavailable
# with its code and reason. A record with an unavailable area can never keep a
# finite measured offset distance: the two measurements are one claim.
def normalize_source_area_status(block: Any) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "available": False,
        "init_code": None,
        "query_code": None,
        "reason": None,
    }
    if not isinstance(block, dict):
        entry["reason"] = "source_area_status_missing"
        return entry
    init_code = block.get("init_code")
    entry["init_code"] = init_code if type(init_code) is int else None
    query_code = block.get("query_code")
    entry["query_code"] = query_code if type(query_code) is int else None
    reason = block.get("reason")
    entry["reason"] = reason if isinstance(reason, str) and reason else None
    entry["available"] = block.get("available") is True
    if not entry["available"] and entry["reason"] is None:
        entry["reason"] = "source_area_unavailable"
    return entry


def annotate_source_area_status(result: dict[str, Any]) -> dict[str, Any]:
    """Project the surface_offset source-area receipt onto its own record.

    A record without the block stays untouched (legacy jobs are never given a
    synthetic receipt). When the receipt says the area is unavailable, the
    source area and the derived offset distance are nulls: neither may outlive
    the evidence that produced them.
    """
    operations = result.get("operations")
    if not isinstance(operations, list):
        return result
    for operation in operations:
        if not isinstance(operation, dict) or operation.get("op") != "surface_offset":
            continue
        if "source_area_status" not in operation:
            continue
        status = normalize_source_area_status(operation.get("source_area_status"))
        operation["source_area_status"] = status
        if not status["available"]:
            operation["source_area_mm2"] = None
            operation["measured_offset_distance_mm"] = None
        elif "measured_offset_distance_mm" in operation:
            operation["measured_offset_distance_mm"] = _finite_scalar(
                operation.get("measured_offset_distance_mm")
            )
    return result


# FEAT-039/R01: the offset distance is a derived measurement, not the request
# echo. The executor only publishes it when the source is a single planar face
# and the part had no solid before the offset; every other shape keeps the value
# null with a reason. The receipt below says which basis produced it.
OFFSET_DISTANCE_SOURCES = ("volume_over_source_area",)


def normalize_offset_distance_status(block: Any) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "available": False,
        "source": None,
        "query_code": None,
        "reason": None,
    }
    if not isinstance(block, dict):
        entry["reason"] = "offset_distance_status_missing"
        return entry
    code = block.get("query_code")
    entry["query_code"] = code if type(code) is int else None
    reason = block.get("reason")
    entry["reason"] = reason if isinstance(reason, str) and reason else None
    entry["available"] = block.get("available") is True
    source = block.get("source")
    entry["source"] = source if source in OFFSET_DISTANCE_SOURCES else None
    if entry["available"] and entry["source"] is None:
        entry["available"] = False
        entry["reason"] = entry["reason"] or "offset_distance_source_unknown"
    if not entry["available"] and entry["reason"] is None:
        entry["reason"] = "offset_distance_unavailable"
    return entry


def annotate_offset_distance_status(result: dict[str, Any]) -> dict[str, Any]:
    """Project the surface_offset distance receipt onto its own record.

    A record without the block stays untouched (legacy jobs are never given a
    synthetic receipt). An unavailable or malformed receipt nulls the measured
    distance and a non-finite "available" measurement is downgraded: the number
    may never outlive the basis that produced it.
    """
    operations = result.get("operations")
    if not isinstance(operations, list):
        return result
    for operation in operations:
        if not isinstance(operation, dict) or operation.get("op") != "surface_offset":
            continue
        if "offset_distance_status" not in operation:
            continue
        status = normalize_offset_distance_status(operation.get("offset_distance_status"))
        measured = _finite_scalar(operation.get("measured_offset_distance_mm"))
        if status["available"] and (measured is None or measured < 0):
            status["available"] = False
            status["reason"] = status["reason"] or "offset_distance_not_finite"
        operation["offset_distance_status"] = status
        operation["measured_offset_distance_mm"] = measured if status["available"] else None
    return result


# FEAT-039/H06: the §4.5 kept-side evidence of surface_trim. The executor now
# samples the target and retained regions (tessellation triangles) and reports
# the centroid, axis-aligned bounds and world normal beside the status that
# produced each one. This projection only enforces the frozen rule that a value
# never outlives its status: an unavailable status nulls its value, a point or
# bbox without a known unit scale stays null, and a non-planar region has no
# direction. Blocks that were never reported stay untouched (legacy jobs are
# never given a synthetic receipt).
KEPT_SIDE_VALUE_KEYS = (
    ("target_centroid", "target_centroid_status", "point"),
    ("kept_centroid", "kept_centroid_status", "point"),
    ("target_bbox_mm", "target_bbox_status", "bbox"),
    ("kept_bbox_mm", "kept_bbox_status", "bbox"),
    ("target_direction", "target_direction_status", "direction"),
    ("kept_direction", "kept_direction_status", "direction"),
)


#: Diagnostics reported beside the measurement status. They ride through
#: unchanged: this projection never derives or repairs them.
KEPT_SIDE_STATUS_DIAGNOSTICS = (
    "source",
    "planar",
    "face_count",
    "triangle_count",
    "tessellation_complete",
    "max_normal_deviation_deg",
)


def _finite_vector(value: Any, size: int) -> list[float] | None:
    if not isinstance(value, (list, tuple)) or len(value) != size:
        return None
    entries: list[float] = []
    for item in value:
        scalar = _finite_scalar(item)
        if scalar is None:
            return None
        entries.append(scalar)
    return entries


def _bbox_value(value: Any) -> dict[str, list[float]] | None:
    if not isinstance(value, dict):
        return None
    minimum = _finite_vector(value.get("min"), 3)
    maximum = _finite_vector(value.get("max"), 3)
    size = _finite_vector(value.get("size"), 3)
    if minimum is None or maximum is None or size is None:
        return None
    return {"min": minimum, "max": maximum, "size": size}


# DEV-142: re-export split surface/mirror annotators for backward compatibility.
from creo_mechdog.results.annotations_surface import (  # noqa: E402, F401
    _OPEN_EDGE_RECORD_KEYS,
    _SKETCH_ORIGIN_DIAGNOSTIC_FIELDS,
    CURVATURE_VALUE_KEYS,
    SURFACE_CURVATURE_SAMPLE_NOTE,
    SURFACE_GROUP_OPEN_EDGE_RECORD_LIMIT,
    SURFACE_GROUP_STATES,
    SURFACE_QUALITY_SAMPLE_NOTE,
    _kept_side_value,
    _normalize_open_edge_record,
    _normalize_open_edge_records,
    _null_curvature_values,
    _open_edge_point,
    _status_is_available,
    _unknown_sketch_origin_diagnostics,
    annotate_arc_geometry,
    annotate_geometry_deviation,
    annotate_kept_side_basis,
    annotate_mirror_expansion,
    annotate_name_conflict_registry,
    annotate_plane_reuse_warnings,
    annotate_sketch_origin_diagnostics,
    annotate_sketch_shifted,
    annotate_surface_curvature,
    annotate_surface_group,
    annotate_surface_quality,
    normalize_kept_side_basis,
    normalize_region_measurement_status,
    normalize_sketch_origin_diagnostics,
    normalize_surface_curvature,
    normalize_surface_curvature_face,
    normalize_surface_group,
    normalize_surface_quality,
    surface_curvature_readout,
    surface_group_failure_payload,
    surface_quality_readout,
)
