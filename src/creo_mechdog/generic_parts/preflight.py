"""Pre-dispatch checks for revolve axis, loft sections and draft collapse.

Moved verbatim out of :mod:`creo_mechdog.generic_bridge` (DEV-118)."""

from __future__ import annotations

import math


def _check_revolve_axis_missing(operations: list[dict], aliases: dict | None) -> None:
    """BUG-233: reject revolve without explicit axis when its sketch has no centerline.

    Checks both sketches created earlier in the same plan and existing model
    sketch aliases whose recorded ``geometry`` is known, preventing opaque
    native ``ProFeatureWithoptionsCreate=-1`` failures.
    """
    sketch_has_centerline: dict[str, bool] = {}
    if isinstance(aliases, dict):
        for name, meta in aliases.items():
            if not isinstance(name, str) or not isinstance(meta, dict):
                continue
            geom = meta.get("geometry")
            if isinstance(geom, list):
                has_cl = any(
                    isinstance(e, dict) and e.get("type") == "centerline" for e in geom
                ) or isinstance(meta.get("revolve_centerline_id"), int)
                sketch_has_centerline[name.lower()] = has_cl
    for index, op in enumerate(operations):
        kind = op.get("op")
        if kind == "sketch" and isinstance(op.get("label"), str):
            entities = op.get("entities") or []
            sketch_has_centerline[op["label"].lower()] = any(
                isinstance(e, dict) and e.get("type") == "centerline" for e in entities
            )
            continue
        if kind == "update_sketch_geometry" and isinstance(op.get("sketch"), str):
            entities = op.get("entities") or []
            sketch_has_centerline[op["sketch"].lower()] = any(
                isinstance(e, dict) and e.get("type") == "centerline" for e in entities
            )
            continue
        if kind != "revolve" or op.get("axis") is not None:
            continue
        sketch_ref = op.get("sketch")
        if not isinstance(sketch_ref, str):
            continue
        has_cl = sketch_has_centerline.get(sketch_ref.lower())
        if has_cl is False:
            raise ValueError(
                f"operations[{index}]: REVOLVE_AXIS_MISSING: revolve without an explicit axis "
                f"requires a construction centerline in sketch {sketch_ref!r} (found 0 "
                "centerlines). Add a {'type': 'centerline', 'name': ..., 'start': [u1, v1], "
                "'end': [u2, v2]} entity to the sketch or pass an explicit axis (e.g. "
                "{'kind': 'sketch_points', 'points': [[u1, v1], [u2, v2]]} or a datum axis)."
            )


def _extract_revolve_axis_2d(
    entities: list[dict], axis_ref: object
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Return ``(origin_uv, unit_dir_uv)`` for a revolve centerline or sketch_points axis."""
    if isinstance(axis_ref, dict) and axis_ref.get("kind") == "sketch_points":
        pts = axis_ref.get("points")
        if isinstance(pts, list) and len(pts) == 2:
            try:
                p0 = (float(pts[0][0]), float(pts[0][1]))
                p1 = (float(pts[1][0]), float(pts[1][1]))
            except (TypeError, ValueError, IndexError):
                return None
            length = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            if length > 1e-9:
                return p0, ((p1[0] - p0[0]) / length, (p1[1] - p0[1]) / length)
        return None
    if axis_ref is not None:
        return None
    for ent in entities:
        if isinstance(ent, dict) and ent.get("type") == "centerline":
            s = ent.get("start")
            e = ent.get("end")
            if (
                isinstance(s, (list, tuple))
                and isinstance(e, (list, tuple))
                and len(s) >= 2
                and len(e) >= 2
            ):
                try:
                    p0 = (float(s[0]), float(s[1]))
                    p1 = (float(e[0]), float(e[1]))
                except (TypeError, ValueError):
                    continue
                length = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                if length > 1e-9:
                    return p0, ((p1[0] - p0[0]) / length, (p1[1] - p0[1]) / length)
    return None


def _check_revolve_axis_collinear_split(operations: list[dict], aliases: dict | None) -> None:
    """BUG-286: reject revolve profiles whose axis-lying edge is split into collinear segments.

    In Creo, two or more collinear line segments lying directly on the revolve
    centerline and meeting at an interior vertex on the axis frequently fail
    regeneration ('unregenerated') without diagnostic detail. Catch this before
    queueing a native job and report the exact merged segment endpoints.
    """
    sketch_entities: dict[str, list[dict]] = {}
    if isinstance(aliases, dict):
        for name, meta in aliases.items():
            if (
                isinstance(name, str)
                and isinstance(meta, dict)
                and isinstance(meta.get("geometry"), list)
            ):
                sketch_entities[name.lower()] = meta["geometry"]
    for index, op in enumerate(operations):
        kind = op.get("op")
        if kind == "sketch" and isinstance(op.get("label"), str):
            sketch_entities[op["label"].lower()] = list(op.get("entities") or [])
            continue
        if kind == "update_sketch_geometry" and isinstance(op.get("sketch"), str):
            sketch_entities[op["sketch"].lower()] = list(op.get("entities") or [])
            continue
        if kind != "revolve":
            continue
        sketch_ref = op.get("sketch")
        if not isinstance(sketch_ref, str):
            continue
        entities = sketch_entities.get(sketch_ref.lower())
        if not entities:
            continue
        axis_2d = _extract_revolve_axis_2d(entities, op.get("axis"))
        if axis_2d is None:
            continue
        (ax0, ay0), (dx, dy) = axis_2d
        # Collect non-construction straight segments lying collinearly on the revolve axis.
        axis_segs: list[tuple[str, tuple[float, float], tuple[float, float], float, float]] = []
        for idx_e, ent in enumerate(entities):
            if not isinstance(ent, dict) or ent.get("construction"):
                continue
            etype = ent.get("type")
            ename = str(ent.get("name") or f"entity_{idx_e}")
            raw_pairs: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
            if etype == "line" and "start" in ent and "end" in ent:
                try:
                    raw_pairs.append(
                        (
                            ename,
                            (float(ent["start"][0]), float(ent["start"][1])),
                            (float(ent["end"][0]), float(ent["end"][1])),
                        )
                    )
                except (TypeError, ValueError, IndexError):
                    continue
            elif etype == "polyline" and isinstance(ent.get("points"), list):
                pts = ent["points"]
                pairs = list(range(len(pts) - 1))
                for pi in pairs:
                    try:
                        raw_pairs.append(
                            (
                                f"{ename}[{pi}]",
                                (float(pts[pi][0]), float(pts[pi][1])),
                                (float(pts[pi + 1][0]), float(pts[pi + 1][1])),
                            )
                        )
                    except (TypeError, ValueError, IndexError):
                        continue
                if ent.get("closed") and len(pts) >= 3:
                    try:
                        raw_pairs.append(
                            (
                                f"{ename}[close]",
                                (float(pts[-1][0]), float(pts[-1][1])),
                                (float(pts[0][0]), float(pts[0][1])),
                            )
                        )
                    except (TypeError, ValueError, IndexError):
                        pass
            for seg_name, p0, p1 in raw_pairs:
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) <= 1e-6:
                    continue
                d0 = abs((p0[0] - ax0) * dy - (p0[1] - ay0) * dx)
                d1 = abs((p1[0] - ax0) * dy - (p1[1] - ay0) * dx)
                if d0 <= 1e-4 and d1 <= 1e-4:
                    t0 = (p0[0] - ax0) * dx + (p0[1] - ay0) * dy
                    t1 = (p1[0] - ax0) * dx + (p1[1] - ay0) * dy
                    axis_segs.append((seg_name, p0, p1, t0, t1))
        if len(axis_segs) < 2:
            continue
        # Detect any connected pair of collinear segments sharing an interior node on the axis.
        for i in range(len(axis_segs)):
            for j in range(i + 1, len(axis_segs)):
                name_a, a0, a1, ta0, ta1 = axis_segs[i]
                name_b, b0, b1, tb0, tb1 = axis_segs[j]
                shared: tuple[float, float] | None = None
                for pa in (a0, a1):
                    for pb in (b0, b1):
                        if math.hypot(pa[0] - pb[0], pa[1] - pb[1]) <= 1e-3:
                            shared = pa
                            break
                    if shared is not None:
                        break
                if shared is not None:
                    pts_with_t = [(ta0, a0), (ta1, a1), (tb0, b0), (tb1, b1)]
                    p_min = min(pts_with_t, key=lambda x: x[0])[1]
                    p_max = max(pts_with_t, key=lambda x: x[0])[1]
                    raise ValueError(
                        f"operations[{index}]: REVOLVE_AXIS_COLLINEAR_SPLIT: revolve sketch "
                        f"{sketch_ref!r} has collinear segments on the revolve axis "
                        f"({name_a}, {name_b}) sharing interior vertex "
                        f"[{shared[0]:.6g}, {shared[1]:.6g}], which causes Creo revolve "
                        "regeneration to fail ('unregenerated'). Merge them into a single line "
                        f"segment from [{p_min[0]:.6g}, {p_min[1]:.6g}] to "
                        f"[{p_max[0]:.6g}, {p_max[1]:.6g}]."
                    )


def _sketch_plane_normal_and_offset(
    plane: object, offset: object
) -> tuple[tuple[float, float, float], float] | None:
    """Return ``(unit_normal, signed_offset)`` when the sketch plane is statically known."""
    off = float(offset) if isinstance(offset, (int, float)) else 0.0
    if plane == "XY":
        return (0.0, 0.0, 1.0), off
    if plane == "XZ":
        return (0.0, -1.0, 0.0), off
    if plane == "YZ":
        return (1.0, 0.0, 0.0), off
    if isinstance(plane, dict):
        normal = plane.get("normal")
        origin = plane.get("origin")
        if (
            isinstance(normal, (list, tuple))
            and isinstance(origin, (list, tuple))
            and len(normal) == 3
            and len(origin) == 3
        ):
            try:
                nx, ny, nz = (float(v) for v in normal)
                ox, oy, oz = (float(v) for v in origin)
            except (TypeError, ValueError):
                return None
            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length <= 1e-12:
                return None
            un = (nx / length, ny / length, nz / length)
            return un, ox * un[0] + oy * un[1] + oz * un[2] + off
    return None


def _check_loft_sections(operations: list[dict]) -> None:
    """Refuse Blend inputs that hang the Creo dashboard before a job exists.

    Feedback 2026-12-03 C1/C2: direct solid ``loft`` accepts arbitrary parallel
    section planes (XY, YZ, XZ or custom parallel datums) with strictly
    monotonic offsets along the first section's normal, and every section must
    form one closed non-degenerate contour before the job is queued.
    """
    from creo_mechdog.profile_checks import closed_profile
    from creo_mechdog.profile_diagnostics import CLOSURE_TOLERANCE_MM

    sketches: dict[str, dict] = {}
    for op in operations:
        if op.get("op") in ("sketch", "airfoil_sketch") and isinstance(op.get("label"), str):
            sketches[op["label"]] = op
    for index, op in enumerate(operations):
        if op.get("op") != "loft":
            continue
        label = op.get("label") or f"operations[{index}]"
        string_sections = [
            section for section in op.get("sections") or [] if isinstance(section, str)
        ]
        ref_normal: tuple[float, float, float] | None = None
        offsets: list[float] = []
        order_checkable = True
        for section in string_sections:
            sketch = sketches.get(section)
            if sketch is None:
                order_checkable = False
                continue
            plane = sketch.get("plane", "XY")
            frame = _sketch_plane_normal_and_offset(plane, sketch.get("offset", 0.0))
            if frame is not None:
                normal, signed_offset = frame
                if ref_normal is None:
                    ref_normal = normal
                    offsets.append(signed_offset)
                else:
                    dot_n = (
                        normal[0] * ref_normal[0]
                        + normal[1] * ref_normal[1]
                        + normal[2] * ref_normal[2]
                    )
                    if abs(dot_n) < 1.0 - 1e-6:
                        raise ValueError(
                            f"LOFT_SECTION_FRAME_UNSUPPORTED: loft '{label}' section '{section}' "
                            f"lies on {plane!r}, which is not parallel to the first section plane."
                        )
                    # Project onto the first section's normal orientation.
                    offsets.append(signed_offset if dot_n > 0 else -signed_offset)
            else:
                order_checkable = False
            if sketch.get("dimensions") or sketch.get("constraints"):
                # Solved coordinates are not in the plan; native owns this check.
                continue
            tolerance = float(sketch.get("closure_tolerance_mm") or CLOSURE_TOLERANCE_MM)
            if sketch.get("endpoint_policy") == "weld":
                move = sketch.get("max_endpoint_move_mm")
                if isinstance(move, (int, float)):
                    tolerance = max(tolerance, 2.0 * float(move))
            try:
                closed_profile(sketch.get("entities") or [], tolerance=tolerance)
            except ValueError as error:
                raise ValueError(
                    f"LOFT_SECTION_NOT_CLOSED: loft '{label}' section '{section}' is not one "
                    f"closed contour ({error}). This input can hang the Creo Blend dashboard "
                    "until the job timeout; fix the sketch (snap_endpoints) or switch to "
                    "surface_loft + surface_fill + quilt_merge + solidify."
                ) from error
        if order_checkable and len(offsets) == len(string_sections) and len(offsets) >= 2:
            deltas = [later - earlier for earlier, later in zip(offsets, offsets[1:])]
            if any(abs(d) <= 1e-6 for d in deltas) or not (
                all(d > 0 for d in deltas) or all(d < 0 for d in deltas)
            ):
                raise ValueError(
                    f"LOFT_SECTION_ORDER: loft '{label}' section offsets must be strictly "
                    f"monotonic along the section plane normal; got {offsets}. Reorder sections."
                )


_PANEL_SINGLE_CURVE_TYPES = {"line", "arc", "spline", "b_spline", "bspline"}


_PANEL_COMPOSITE_TYPES = {
    "polyline",
    "rectangle",
    "rounded_rectangle",
    "slot",
    "arc_slot",
    "polygon",
    "offset",
    "circle",
    "ellipse",
    "closed_spline",
}


def _check_panel_surface_loft_sections(operations: list[dict]) -> None:
    """Refuse resident-panel sections that would raise PANEL_CURVE_AMBIGUOUS."""
    sketches: dict[str, dict] = {}
    for op in operations:
        if op.get("op") in ("sketch", "airfoil_sketch") and isinstance(op.get("label"), str):
            sketches[op["label"]] = op
    for index, op in enumerate(operations):
        if op.get("op") != "surface_loft" or op.get("creation_route") != "resident_panel":
            continue
        label = op.get("label") or f"operations[{index}]"
        for field in ("sections", "guides"):
            for position, section in enumerate(op.get(field) or []):
                if isinstance(section, str):
                    section_label = section
                elif isinstance(section, dict):
                    if section.get("kind") == "datum_point_feature":
                        continue
                    section_label = section.get("label")
                else:
                    continue
                if not isinstance(section_label, str):
                    continue
                sketch = sketches.get(section_label)
                if sketch is None:
                    continue
                curves = [
                    entity
                    for entity in sketch.get("entities") or []
                    if not entity.get("construction")
                ]
                where = f"surface_loft '{label}' {field}[{position}] sketch '{section_label}'"
                if len(curves) != 1:
                    raise ValueError(
                        f"PANEL_CURVE_AMBIGUOUS: {where} holds {len(curves)} non-construction "
                        "curves; the resident-panel route selects exactly one open "
                        "non-composite curve per sketch (a polyline is split into segments "
                        "when selected). Put one line/arc/spline in this sketch."
                    )
                curve_type = curves[0].get("type")
                if (
                    curve_type in _PANEL_COMPOSITE_TYPES
                    or curve_type not in _PANEL_SINGLE_CURVE_TYPES
                ):
                    raise ValueError(
                        f"PANEL_CURVE_AMBIGUOUS: {where} uses a {curve_type!r} entity; the "
                        "resident-panel route needs one open non-composite curve. Use a single "
                        "line, arc, or spline entity instead."
                    )


def _check_draft_collapse(operations: list[dict]) -> None:
    """BUG-226: reject inward draft_angle that analytically collapses the section.

    Neutral plane is the sketch plane; each wall offsets inward by
    ``delta = effective_depth * tan(|draft_angle|)`` (``depth / 2`` for
    symmetric). For a single closed section in the same plan, refuse before
    taking the Toolkit channel when ``delta`` collapses the minimum half-span
    (or, for an ellipse, exceeds the end curvature radius ``b^2 / a`` where the
    inward offset self-intersects and triggers Creo status=6).
    """
    sketches: dict[str, dict] = {}
    for op in operations:
        if op.get("op") == "sketch" and isinstance(op.get("label"), str):
            sketches[op["label"]] = op
            continue
        if op.get("op") != "extrude" or op.get("mode") != "add":
            continue
        draft_angle = op.get("draft_angle")
        if draft_angle is None or draft_angle >= 0 or op.get("depth_type", "blind") != "blind":
            continue
        sketch_ref = op.get("sketch")
        if not isinstance(sketch_ref, str) or sketch_ref not in sketches:
            continue
        sketch = sketches[sketch_ref]
        if sketch.get("dimensions") or sketch.get("constraints"):
            continue
        entities = [e for e in sketch.get("entities", []) if not e.get("construction")]
        if not entities:
            continue
        depth = float(op.get("depth", 1.0))
        depth2 = float(op["depth2"]) if op.get("depth2") is not None else 0.0
        direction = op.get("direction", "positive")
        effective_depth = depth / 2.0 if direction == "symmetric" else max(depth, depth2)
        if effective_depth <= 0:
            continue
        delta = effective_depth * math.tan(math.radians(abs(float(draft_angle))))
        label = op.get("label", "extrude")

        if len(entities) == 1 and entities[0].get("type") == "circle":
            radius = float(entities[0]["radius"])
            if delta >= radius - 1e-6:
                max_deg = math.degrees(math.atan(radius / effective_depth))
                raise ValueError(
                    f"DRAFT_COLLAPSES_SECTION: extrude '{label}' inward draft_angle={draft_angle} "
                    f"deg over effective_depth={effective_depth:g} mm offsets each wall by "
                    f"delta={delta:.3f} mm (>= circle radius {radius:g} mm; full diameter shrinks "
                    f"by 2*delta={2 * delta:.3f} mm). Reduce |draft_angle| strictly below "
                    f"{max_deg:.2f} deg (or shorten depth)."
                )
            continue

        if len(entities) == 1 and entities[0].get("type") == "ellipse":
            rx = float(entities[0]["x_radius"])
            ry = float(entities[0]["y_radius"])
            b = min(rx, ry)
            a = max(rx, ry)
            r_curv = (b * b) / a
            if delta >= r_curv - 1e-6:
                max_deg = math.degrees(math.atan(r_curv / effective_depth))
                reason = (
                    f">= ellipse minor semi-axis {b:g} mm"
                    if delta >= b - 1e-6
                    else f">= ellipse major-end curvature radius b^2/a={r_curv:.3f} mm "
                    f"(inward offset self-intersects; minor semi-axis is {b:g} mm)"
                )
                raise ValueError(
                    f"DRAFT_COLLAPSES_SECTION: extrude '{label}' inward draft_angle={draft_angle} "
                    f"deg over effective_depth={effective_depth:g} mm offsets each wall by "
                    f"delta={delta:.3f} mm ({reason}). Reduce |draft_angle| strictly below "
                    f"{max_deg:.2f} deg (or shorten depth)."
                )
            continue

        # Bounding-box half-span and corner-fillet self-intersection check
        # (BUG-226, feedback 2026-12-03 S7).
        us: list[float] = []
        vs: list[float] = []
        fillet_radii: list[tuple[str, float]] = []
        arc_candidates: list[tuple[str, float, float, float]] = []
        supported_bbox = True
        for e in entities:
            etype = e.get("type")
            if etype == "rectangle":
                us.extend((float(e["min"][0]), float(e["max"][0])))
                vs.extend((float(e["min"][1]), float(e["max"][1])))
            elif etype == "rounded_rectangle":
                us.extend((float(e["min"][0]), float(e["max"][0])))
                vs.extend((float(e["min"][1]), float(e["max"][1])))
                if e.get("radius") is not None:
                    fillet_radii.append(
                        (str(e.get("name", "rounded_rectangle")), float(e["radius"]))
                    )
            elif etype == "slot":
                r = float(e["radius"])
                fillet_radii.append((str(e.get("name", "slot")), r))
                for pt in (e["start"], e["end"]):
                    us.extend((float(pt[0]) - r, float(pt[0]) + r))
                    vs.extend((float(pt[1]) - r, float(pt[1]) + r))
            elif etype == "arc_slot":
                r_out = float(e["arc_radius"]) + float(e["slot_radius"])
                cx, cy = float(e["center"][0]), float(e["center"][1])
                us.extend((cx - r_out, cx + r_out))
                vs.extend((cy - r_out, cy + r_out))
                fillet_radii.append((str(e.get("name", "arc_slot")), float(e["slot_radius"])))
            elif etype == "polygon":
                r = float(e["radius"])
                sides = int(e.get("sides", 6))
                if not e.get("inscribed", True) and sides >= 3:
                    r = r / math.cos(math.pi / sides)
                cx, cy = float(e["center"][0]), float(e["center"][1])
                us.extend((cx - r, cx + r))
                vs.extend((cy - r, cy + r))
            elif etype == "polyline":
                for pt in e.get("points", []):
                    us.append(float(pt[0]))
                    vs.append(float(pt[1]))
            elif etype == "line":
                for pt in (e["start"], e["end"]):
                    us.append(float(pt[0]))
                    vs.append(float(pt[1]))
            elif etype == "arc":
                cx, cy = float(e["center"][0]), float(e["center"][1])
                r = float(e["radius"])
                us.extend((cx - r, cx + r))
                vs.extend((cy - r, cy + r))
                arc_candidates.append((str(e.get("name", "arc")), r, cx, cy))
            else:
                supported_bbox = False
                break
        if supported_bbox and us and vs:
            min_u, max_u = min(us), max(us)
            min_v, max_v = min(vs), max(vs)
            min_half = min(max_u - min_u, max_v - min_v) / 2.0
            if min_half > 0 and delta >= min_half - 1e-6:
                max_deg = math.degrees(math.atan(min_half / effective_depth))
                raise ValueError(
                    f"DRAFT_COLLAPSES_SECTION: extrude '{label}' inward "
                    f"draft_angle={draft_angle} deg over effective_depth={effective_depth:g} "
                    f"mm offsets each wall by delta={delta:.3f} mm (>= section minimum "
                    f"half-span {min_half:.3f} mm; full span shrinks by "
                    f"2*delta={2 * delta:.3f} mm). Reduce |draft_angle| strictly below "
                    f"{max_deg:.2f} deg (or shorten depth)."
                )
            # Convex corner arcs (center strictly inside the profile bounding box)
            # shrink by delta under inward draft and self-intersect when delta >= r.
            for aname, r, cx, cy in arc_candidates:
                if min_u + 1e-6 < cx < max_u - 1e-6 and min_v + 1e-6 < cy < max_v - 1e-6:
                    fillet_radii.append((aname, r))
            for fname, r in fillet_radii:
                if r > 0 and delta >= r - 1e-6:
                    max_deg = math.degrees(math.atan(r / effective_depth))
                    raise ValueError(
                        f"DRAFT_FILLET_SELF_INTERSECTION: extrude '{label}' inward "
                        f"draft_angle={draft_angle} deg over effective_depth={effective_depth:g} "
                        f"mm offsets each wall inward by delta={delta:.3f} mm (>= corner fillet "
                        f"radius {r:g} mm on '{fname}'), causing profile fillet self-intersection "
                        f"during regeneration. Reduce |draft_angle| strictly below "
                        f"{max_deg:.2f} deg, shorten depth, or enlarge the corner radius."
                    )


def callback_free_route_hint(*, has_loft: bool, has_panel: bool) -> str:
    """Actionable route text for BLEND_CALLBACK_SETUP_REQUIRED.

    0.51.0 feedback report II-2 suggestion 3 (dispatch F): when the rejected
    request is a surface_loft on an existing part, the receipt must state that
    creo_new_loft_part (scope=new_part_only) cannot substitute for it, instead
    of staying silent and letting callers assume a callback-free route exists.
    """
    if has_loft:
        return (
            " callback_free_route=creo_new_loft_part (scope=new_part_only for the Blend itself: cannot "
            "append a Blend to an existing model, though subsequent non-loft features like "
            "sketch/extrude/hole/axis_pattern/round CAN be appended to the created part via "
            "creo_execute_plan; bundled seeds cover 2/3/4/5/6 straight & 2/3/4/5/6/7/8 smooth; "
            "use creo_list_seeds; for multiple independent lofts without the callback, create each "
            "lofted body with creo_new_loft_part and assemble via creo_new_assembly + "
            "assemble_component). Same-part callback-free alternatives: (1) extrude with "
            "draft_angle for tapered transitions; (2) three-point-arc revolve(mode='add') for "
            "axisymmetric/orthogonal spindles or arm-end cones without Blend overshoot; (3) "
            "revolve(new_body=true) + extrude(new_body=true) + boolean_bodies(method='intersect', "
            "targets=[{kind:'body', label:'<revolve_label>'}], "
            "tools=[{kind:'body', label:'<extrude_label>'}]) for variable-section ellipsoids; "
            "(4) multi-segment extrude/revolve or angled datum_plane cuts."
        )
    if has_panel:
        return (
            " callback_free_route: none for surface_loft on an existing part - "
            "creo_new_loft_part is scope=new_part_only (it only creates a NEW solid "
            "blend part; it cannot generate open surfaces and cannot append to an "
            "existing model). Load the resident callback via Creo Auxiliary "
            "Applications, then retry creation_route='resident_panel'. For solid approximations "
            "without callback, use extrude+draft_angle, revolve+boolean_bodies(intersect) with "
            "body labels, or multi-segment thin extrude/revolve."
        )
    return ""
