"""Compact-mode MCP tool schema & description slimming (FEAT-175).

Used ONLY by ``ValidationMCPServer.list_tools()`` when ``tool_profile="compact"``
so ``tools/list`` stays deterministic and well under ``COMPACT_TOOLS_MAX_BYTES``
(40 KiB) without mutating full-mode schemas, Pydantic validation inside
``call_tool``, or full-profile docstrings.
"""

from __future__ import annotations

import copy
from typing import Any

COMPACT_TOOLS_MAX_BYTES = 40 * 1024

_COMPACT_DESCRIPTIONS: dict[str, str] = {
    "creo_execute_plan": (
        "Execute an ordered feature plan (max 200 ops). Omit model_id to create a new model "
        "(model_type='part'|'sheetmetal'|'assembly'|'drawing'); existing models require "
        "expected_revision. In compact mode, solid/sheetmetal/surface/drawing ops (round, chamfer, "
        "shell, draft, hole, mirror, linear_pattern, axis_pattern, sweep, feature_state, "
        "drawing_*) run inside operations[]; query exact op syntax via "
        "creo_capabilities(category=..., keyword=...). wait_seconds (default 12, max 25, 0=async) "
        "waits inline and returns a job_id for creo_get_job(detail='poll', wait_seconds=60). "
        "Pass plan_file for large plans, replace_if_exists=true to overwrite, verify_mode='memory'|'final_reload'|'every_step_reload'."
    ),
    "creo_new_loft_part": (
        "Create a NEW metric part with a native solid Blend from 2-20 parallel XY/YZ/XZ sections "
        "(new_part_only for the Blend; later features append via creo_execute_plan). Omit "
        "seed_file/seed_feature_id to auto-select a seed matching count and interpolation "
        "('straight'|'smooth'). Pass plan_file for large profiles, replace_if_exists=true to "
        "overwrite, wait_seconds (default 12, max 25) for inline wait, and "
        "response_detail='summary'|'poll'|'compact'|'full'. Query section fields via "
        "creo_capabilities(category='sketch') or creo_get_recipe('solid_blend_and_seeds')."
    ),
    "creo_inspect_model": (
        "Read a saved verified model snapshot (compact by default: identity, revision, volume, "
        "area, bounding_box_mm, counts, merged_counts). For full arrays set detail='full' with "
        "section ('features'|'surfaces'|'edges'|'bodies'|'components'|'component_bounds'|"
        "'component_cylindrical_axes'|...) and cursor pagination; supports near=[x,y,z]+limit, "
        "label (features), surface_filter (surfaces), and include_extent (features)."
    ),
    "creo_get_job": (
        "Read modeling progress or result without holding the Toolkit channel lock. detail: "
        "'summary' (smallest scalar/status view), 'compact' (32 KiB bounded view, supports "
        "sections=[...]), 'poll' (lightweight compact poll; recommended with wait_seconds=60 and "
        "sections=['inspection_summary']), or 'full' (default, paginated via section/limit/cursor "
        "including operations_result[i] drill-down). response_detail is a compatibility alias."
    ),
    "creo_startup_status": (
        "Check Creo/Toolkit startup readiness and auto-start or select a unique running Creo "
        "session. Pass retry=true after resolving recheck_required or launching Creo; pass "
        "detail='compact' for concise status. Never closes Creo automatically."
    ),
    "creo_export_model": (
        "Export a verified saved model to STEP, STL, IGES, JPEG, PDF, or native_bundle. "
        "stl_options accepts {chord_height_mm, angle_control}; jpeg_options accepts view "
        "(isometric/iso/front/back/top/bottom/left/right or view_matrix), width_px/height_px "
        "(200-2400), fit ('default'|'tight'|'bbox'), zoom (0.1-20.0), and target_mm."
    ),
    "creo_get_mass_properties": (
        "Read native mass, volume, surface area, bounding box, and center of gravity for a model. "
        "Optional density_g_cm3 computes what-if mass without modifying the model."
    ),
    "creo_erase_session_models": (
        "Inspect or erase models currently loaded in Creo session memory (never deletes saved "
        "disk files). Use mode='inspect' first to obtain an evidence_token, then mode='apply' "
        "with targets and idempotency_key."
    ),
}

_COMPACT_PROPERTY_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "creo_execute_plan": {
        "operations": (
            "Ordered list of feature operations (each dict has 'op'). "
            "Query exact fields on demand with creo_capabilities(category=..., keyword=...)."
        ),
    },
    "creo_new_loft_part": {
        "sections": (
            "2-20 parallel XY/YZ/XZ sketch or airfoil_sketch operations. "
            "Query exact fields via creo_capabilities(category='sketch') or "
            "creo_get_recipe(topic='solid_blend_and_seeds')."
        ),
    },
    "creo_get_job": {
        "detail": (
            "Response view: 'full' (default, paginated), 'compact' (<=32 KiB, supports sections), "
            "'poll' (lightweight compact poll), 'summary' (smallest scalar view). Alias: response_detail."
        ),
        "section": (
            "detail='full' section ('operations_input', 'operations_result', 'result_entries', "
            "'status', 'operations_result_entries', 'operations_input_entries', or 'operations_result[i]')."
        ),
        "cursor": "Opaque pagination cursor for detail='full'.",
        "sections": (
            "Compact/poll block filter (e.g. ['operations', 'inspection_summary', 'component_bounds']); "
            "[] keeps outcome/revision/save evidence only."
        ),
        "wait_seconds": "Long-poll persisted job record 0-300 s without locking Toolkit channel.",
        "response_detail": "Compatibility alias for detail (do not pass conflicting values).",
    },
    "creo_inspect_model": {
        "near": "Optional [x,y,z] mm anchor (requires detail='full', section='edges'|'surfaces').",
        "max_distance_mm": "Optional non-negative mm distance ceiling paired with near.",
        "label": "Exact feature label lookup (requires detail='full', section='features').",
        "surface_filter": (
            "Geometric filter for detail='full', section='surfaces': "
            "{type:'cylinder'|'plane', radius_mm, radius_tolerance_mm, axis, normal, "
            "normal_directed, axis_tolerance_deg, body_id}."
        ),
        "include_extent": "When detail='full', section='features', include per-feature 3D extent_mm.",
    },
    "creo_export_model": {
        "stl_options": "STL quality options: {chord_height_mm, angle_control}.",
        "jpeg_options": (
            "JPEG options: {view|view_matrix, width_px, height_px, fit, zoom, target_mm}."
        ),
    },
}

_STUB_PROPERTIES: dict[str, dict[str, dict[str, Any]]] = {
    "creo_execute_plan": {
        "operations": {
            "anyOf": [
                {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {"op": {"type": "string"}},
                        "required": ["op"],
                        "additionalProperties": True,
                    },
                },
                {"type": "null"},
            ],
            "default": None,
        },
    },
    "creo_new_loft_part": {
        "sections": {
            "anyOf": [
                {
                    "type": "array",
                    "minItems": 2,
                    "maxItems": 20,
                    "items": {
                        "type": "object",
                        "properties": {
                            "op": {
                                "type": "string",
                                "enum": ["sketch", "airfoil_sketch"],
                            }
                        },
                        "required": ["op"],
                        "additionalProperties": True,
                    },
                },
                {"type": "null"},
            ],
            "default": None,
        },
    },
}


def slim_compact_tool(tool: Any) -> Any:
    """Return a compact-mode copy of ``tool`` with slimmed schema & descriptions.

    Leaves ``tool`` untouched if it has no compact overrides. Full Pydantic
    validation still runs inside ``call_tool`` on the registered tool model.
    """
    name = getattr(tool, "name", "")
    updates: dict[str, Any] = {}
    if name in _COMPACT_DESCRIPTIONS:
        updates["description"] = _COMPACT_DESCRIPTIONS[name]

    schema = getattr(tool, "input_schema", None)
    if isinstance(schema, dict):
        stubs = _STUB_PROPERTIES.get(name, {})
        prop_descs = _COMPACT_PROPERTY_DESCRIPTIONS.get(name, {})
        if "$defs" in schema or stubs or prop_descs:
            slim_schema = {k: copy.deepcopy(v) for k, v in schema.items() if k != "$defs"}
            props = dict(slim_schema.get("properties") or {})
            for prop_name, stub in stubs.items():
                if prop_name in props:
                    props[prop_name] = copy.deepcopy(stub)
            for prop_name, short_desc in prop_descs.items():
                if prop_name in props and isinstance(props[prop_name], dict):
                    prop_copy = dict(props[prop_name])
                    prop_copy["description"] = short_desc
                    props[prop_name] = prop_copy
            slim_schema["properties"] = props
            updates["input_schema"] = slim_schema

    if not updates:
        return tool
    return tool.model_copy(update=updates)
