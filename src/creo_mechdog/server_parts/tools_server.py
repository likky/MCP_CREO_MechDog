"""Server identity, job listing and capability tools.

DEV-119: moved verbatim out of ``creo_mechdog.server``; registration order
lives in ``server_parts.registry`` and names patched through the server
facade are resolved at call time.
"""

from __future__ import annotations

from typing import Any, Literal

import creo_mechdog.server as _facade
from creo_mechdog import bridge, recipe_loader
from creo_mechdog.capability_pages import capabilities_response
from creo_mechdog.server_parts.base import READ


async def creo_list_jobs(
    limit: int = 10,
    detail: Literal["compact", "full"] = "compact",
    sections: list[str] | None = None,
) -> dict[str, Any]:
    """List recent jobs, including jobs that continue after their MCP client disconnects. detail=compact returns one bounded item per job (job_id, model_id, status, stage, created/finished times, outcome classification and a message capped at 200 characters and by bytes); call creo_get_job with that job_id for result blocks, revision, rollback, save/reload evidence, failure context or pagination. limit is 1-50. sections is accepted for compatibility only and applies to creo_get_job detail=compact, not to these fixed list items; an unknown block name is still rejected with isError listing every known name."""
    return {"jobs": await _facade.invoke(bridge.list_jobs, limit, detail, sections)}


def _read_source_version() -> str | None:
    version_file = _facade._CODE_ROOT / "version.py"
    try:
        text = version_file.read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("VERSION") and "=" in stripped:
            raw = stripped.split("=", 1)[1].strip().strip('"').strip("'")
            if raw:
                return raw
    return None


async def creo_server_info() -> dict[str, Any]:
    """Return read-only server identity, version, tool count, and channel policy without connecting Toolkit."""
    from creo_mechdog.validation_errors import ValidationMCPServer

    tools = await _facade.mcp.list_tools()
    if isinstance(_facade.mcp, ValidationMCPServer):
        all_tools = await _facade.mcp.list_all_tools()
        tool_profile, tool_profile_source = _facade.mcp.current_tool_profile()
    else:
        all_tools = tools
        tool_profile, tool_profile_source = ("full", "default")
    cfg = bridge.config() if (bridge.ROOT / "config.json").exists() else {}
    source_version = _read_source_version() or _facade.VERSION
    source_changed = _facade._source_fingerprints() != _facade._LOADED_FINGERPRINTS
    payload: dict[str, Any] = {
        "server_name": "MCP_CREO_MechDog",
        "version": _facade.VERSION,
        "startup_version": _facade.VERSION,
        "source_version": source_version,
        "source_changed_since_startup": source_changed,
        "tool_profile": tool_profile,
        "tool_profile_source": tool_profile_source,
        "tool_count": len(tools),
        "total_registered_tool_count": len(all_tools),
        "toolkit_channel_mode": "single_channel_nonblocking",
        "units": {"length": "mm", "angle": "deg"},
        "creo_root": cfg.get("creo_root"),
    }
    if source_changed:
        payload["warnings"] = [
            {
                "code": "SERVICE_SOURCE_CHANGED_SINCE_STARTUP",
                "message": (
                    f"Running MCP service ({_facade.VERSION}) differs from source tree "
                    f"({source_version}). Resident callback tools (creo_loft, creo_surface_loft) "
                    "are blocked until the MCP service is restarted and creo_callback_status "
                    "reports readiness='ready'."
                ),
                "next_action": "restart_mcp_service_and_wait_callback_ready",
            }
        ]
    return payload


_CATEGORY_ALIASES: dict[str, tuple[str, ...]] = {
    "surface": (
        "surface",
        "loft",
        "sweep",
        "quilt",
        "thicken",
        "solidify",
        "spatial_curve",
        "project_curve",
        "curve",
        "airfoil",
    ),
    "solid": (
        "extrude",
        "revolve",
        "loft",
        "sweep",
        "hole",
        "round",
        "chamfer",
        "shell",
        "draft",
        "mirror",
        "rib",
        "boolean",
    ),
    "sketch": ("sketch", "airfoil", "update_sketch"),
    "sheetmetal": ("sheetmetal", "flange", "wall", "unbend", "bend", "flat_pattern"),
    "assembly": (
        "assembly",
        "assemble",
        "component",
        "placement",
        "constraint",
        "interference",
        "recolor",
    ),
    "drawing": ("drawing", "gtol", "roughness", "dimension_tolerance"),
    "pattern": ("pattern", "transform", "mirror"),
    "datum": ("datum", "plane", "axis", "csys", "point"),
    "feature": (
        "feature",
        "group",
        "reorder",
        "udf",
        "dimension",
        "parameter",
        "relation",
        "material",
    ),
}


def _category_capabilities_response(
    category: str,
    full_payload: dict[str, Any],
) -> dict[str, Any]:
    """Return on-demand operation parameter syntax and recipes for one category."""
    from typing import get_args

    from creo_mechdog.schema import Operation

    key = category.strip().lower()
    keywords = _CATEGORY_ALIASES.get(key, (key,))
    families = full_payload.get("families") or {}
    matching_families: dict[str, Any] = {}
    for fam_name, fam_val in families.items():
        haystack = f"{fam_name} {fam_val.get('tool', '')} {' '.join(fam_val.get('operations') or ())}".lower()
        if any(kw in haystack for kw in keywords):
            matching_families[fam_name] = fam_val

    matching_ops: dict[str, Any] = {}
    # Unwrap Annotated[Union[...], Field(...)] -> Union[...] -> op classes
    union_type = get_args(Operation)[0] if get_args(Operation) else Operation
    for op_cls in get_args(union_type):
        op_field = getattr(op_cls, "model_fields", {}).get("op")
        if op_field is None:
            continue
        op_args = get_args(op_field.annotation)
        op_name = str(op_args[0]) if op_args else op_cls.__name__
        if any(kw in op_name.lower() for kw in keywords):
            fields_summary: dict[str, Any] = {}
            for fname, finfo in op_cls.model_fields.items():
                if fname == "op":
                    continue
                fields_summary[fname] = {
                    "required": finfo.is_required(),
                    "type": str(finfo.annotation),
                }
            matching_ops[op_name] = {
                "op": op_name,
                "fields": fields_summary,
            }

    all_recipes = recipe_loader.list_recipes().get("recipes") or []
    matching_recipes = [
        r
        for r in all_recipes
        if any(
            kw in f"{r.get('topic', '')} {r.get('title', '')} {r.get('summary', '')}".lower()
            for kw in keywords
        )
    ]

    result: dict[str, Any] = {
        "category": category,
        "tool_profile": full_payload.get("tool_profile"),
        "available_categories": sorted(_CATEGORY_ALIASES.keys()),
    }
    if key == "surface":
        result["callback_free_alternatives"] = {
            "summary": (
                "When resident Blend callback is unavailable or source_changed_since_startup=true, "
                "direct loft / surface_loft(resident_panel) cannot append to an existing part. "
                "Use these callback-free routes instead:"
            ),
            "routes": [
                {
                    "use_case": "Multi-section solid loft (2-8 parallel XY, YZ, or XZ sections, straight or smooth)",
                    "tool": "creo_new_loft_part",
                    "scope": "new_part_only for the Blend itself (creates a new part; subsequent non-loft features such as sketch/extrude/hole/axis_pattern/round CAN be appended directly to this part via creo_execute_plan without splitting into an assembly; add intermediate sections if 3-section smooth bulges mid-span)",
                },
                {
                    "use_case": "Thin tapered curved wall (surface_loft + thicken alternative)",
                    "tool": "creo_new_loft_part(interpolation='straight')",
                    "scope": "Construct closed thin-band offsets at each Z station as solid loft sections",
                },
                {
                    "use_case": "Same-part tapered transition, axisymmetric spindle/cone, or variable-section solid",
                    "tool": "creo_execute_plan",
                    "scope": "three-point-arc revolve(mode='add') for axisymmetric/orthogonal spindles or arm-end cones (no callback, no Blend overshoot), extrude(draft_angle=...) for tapered walls, or revolve(new_body=true) + extrude(new_body=true) + boolean_bodies(method='intersect')",
                },
            ],
        }
    result.update(
        {
            "matching_family_count": len(matching_families),
            "matching_families": matching_families,
            "matching_operation_count": len(matching_ops),
            "matching_operations": matching_ops,
            "recipes": matching_recipes,
        }
    )
    return result


async def creo_capabilities(
    detail: Literal["compact", "full"] = "compact",
    section: str | None = None,
    limit: int = 50,
    cursor: str | None = None,
    category: str | None = None,
) -> dict[str, Any]:
    """Describe capability boundaries, tool families, reference syntax and test evidence. Default detail=compact returns one bounded summary page (name/version/tool_count/scope/support_status/operation list/family index/pagination guide). Pass category (e.g. 'surface', 'solid', 'sketch', 'sheetmetal', 'assembly', 'drawing', 'pattern', 'datum') to query on-demand operation parameter syntax and lazy-loaded recipes without listing all 125 tools. detail=full pages one section at a time with limit and next_cursor from a frozen in-process snapshot (600 s; cursors from an older snapshot or another process are rejected)."""
    tool_entries = [
        {"name": tool.name, "description": tool.description}
        for tool in await _facade.mcp.list_tools()
    ]
    if category is not None and category.strip():
        return await _facade.invoke(
            lambda: _category_capabilities_response(
                category, _facade._capabilities_payload(tool_entries)
            )
        )
    return await _facade.invoke(
        capabilities_response,
        lambda: _facade._capabilities_payload(tool_entries),
        detail=detail,
        section=section,
        limit=limit,
        cursor=cursor,
    )


async def creo_get_recipe(topic: str | None = None) -> dict[str, Any]:
    """Lazy-load engineering process recipes for complex Creo operations (no Creo connection).

    Omit topic to list available recipes with summaries; pass a topic (e.g.
    'boundary_blend', 'variable_section_sweep', 'surface_trim_merge',
    'solid_blend_and_seeds', 'ir_and_semantic_refs') to read the full rules on demand.
    """
    if topic is None or not topic.strip():
        return recipe_loader.list_recipes()
    return recipe_loader.get_recipe(topic.strip())


TOOLS = (
    (creo_list_jobs, READ),
    (creo_server_info, READ),
    (creo_capabilities, READ),
    (creo_get_recipe, READ),
)
