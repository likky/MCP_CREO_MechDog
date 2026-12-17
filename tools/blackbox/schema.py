"""Scenario schema loader and static validator for DEV-136 black-box scenarios."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from tools.blackbox.assertions import VALID_ASSERTION_OPS

SCENARIOS_DIR = Path(__file__).resolve().parent / "scenarios"

VALID_CATEGORIES = frozenset(
    {
        "protocol",
        "sketch",
        "solid",
        "round_chamfer",
        "pattern_mirror",
        "assembly",
        "surface_loft",
        "sheetmetal",
        "inspection",
        "negative",
    }
)
VALID_TOOL_PROFILES = frozenset({"compact", "full"})
_BACKLOG_ID_RE = re.compile(r"^(?:BUG|FEAT|DEV)-\d{3}$")
_BACKLOG_SCAN_RE = re.compile(r"\b(?:BUG|FEAT|DEV)-\d{3}\b")
_MODEL_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_]*$")
_PLACEHOLDER_RE = re.compile(r"\$\{([A-Za-z0-9_.\[\]*-]+)\}")


def load_backlog_ids(repo_root: Path) -> set[str]:
    """Scan ``docs/BACKLOG.md`` and ``docs/BACKLOG_COMPLETED.md`` for IDs."""
    ids: set[str] = set()
    for rel in ("docs/BACKLOG.md", "docs/BACKLOG_COMPLETED.md"):
        path = repo_root / rel
        if path.is_file():
            ids.update(_BACKLOG_SCAN_RE.findall(path.read_text(encoding="utf-8")))
    return ids


def load_scenarios(directory: Path = SCENARIOS_DIR) -> list[dict[str, Any]]:
    """Load all scenario JSON files in sorted filename order."""
    if not directory.is_dir():
        return []
    scenarios: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"Scenario file must contain a JSON object: {path}")
        data.setdefault("_source_file", path.name)
        scenarios.append(data)
    return scenarios


def _extract_root_refs(value: Any) -> list[str]:
    refs: list[str] = []
    if isinstance(value, dict):
        for v in value.values():
            refs.extend(_extract_root_refs(v))
    elif isinstance(value, list):
        for item in value:
            refs.extend(_extract_root_refs(item))
    elif isinstance(value, str):
        for match in _PLACEHOLDER_RE.finditer(value):
            expr = match.group(1)
            root = expr.split(".", 1)[0].split("[", 1)[0]
            refs.append(root)
    return refs


def validate_scenarios(
    scenarios: list[dict[str, Any]],
    *,
    backlog_ids: set[str] | None = None,
) -> list[str]:
    """Return a list of validation errors; empty list means valid."""
    errors: list[str] = []
    seen_ids: set[str] = set()

    for idx, sc in enumerate(scenarios):
        tag = sc.get("_source_file") or f"scenario[{idx}]"
        sc_id = sc.get("id")
        if not isinstance(sc_id, str) or not sc_id.strip():
            errors.append(f"{tag}: missing non-empty string 'id'")
        elif sc_id in seen_ids:
            errors.append(f"{tag}: duplicate scenario id {sc_id!r}")
        else:
            seen_ids.add(sc_id)

        title = sc.get("title")
        if not isinstance(title, str) or not title.strip():
            errors.append(f"{tag}: missing non-empty string 'title'")

        category = sc.get("category")
        if category not in VALID_CATEGORIES:
            errors.append(f"{tag}: invalid category {category!r}")

        tool_profile = sc.get("tool_profile")
        if tool_profile not in VALID_TOOL_PROFILES:
            errors.append(f"{tag}: invalid tool_profile {tool_profile!r}")

        covers = sc.get("covers")
        if not isinstance(covers, list) or not covers:
            errors.append(f"{tag}: 'covers' must be a non-empty list of IDs")
        else:
            for item_id in covers:
                if not isinstance(item_id, str) or not _BACKLOG_ID_RE.match(item_id):
                    errors.append(f"{tag}: invalid backlog ID format {item_id!r}")
                elif backlog_ids is not None and item_id not in backlog_ids:
                    errors.append(f"{tag}: covered ID {item_id!r} not found in backlog")

        for flag in ("requires_creo", "requires_callback"):
            if not isinstance(sc.get(flag), bool):
                errors.append(f"{tag}: {flag!r} must be a boolean")

        steps = sc.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{tag}: 'steps' must be a non-empty list")
            continue

        prior_step_ids: set[str] = set()
        for s_idx, step in enumerate(steps):
            if not isinstance(step, dict):
                errors.append(f"{tag}: step[{s_idx}] must be a dict")
                continue
            step_id = step.get("id")
            if not isinstance(step_id, str) or not step_id.strip():
                errors.append(f"{tag}: step[{s_idx}] missing non-empty 'id'")
            elif step_id in prior_step_ids or step_id == "run_id":
                errors.append(f"{tag}: step[{s_idx}] invalid or duplicate id {step_id!r}")

            tool = step.get("tool")
            if not isinstance(tool, str) or not tool.startswith("creo_"):
                errors.append(f"{tag}: step {step_id!r} tool must start with 'creo_'")

            args = step.get("args", {})
            if not isinstance(args, dict):
                errors.append(f"{tag}: step {step_id!r} 'args' must be a dict")
            else:
                model_name = args.get("model_name")
                if isinstance(model_name, str):
                    rendered = model_name.replace("${run_id}", "a1b2c3")
                    if not rendered.startswith("bb_"):
                        errors.append(
                            f"{tag}: step {step_id!r} model_name {model_name!r} must start with 'bb_'"
                        )
                    if len(rendered) > 31:
                        errors.append(
                            f"{tag}: step {step_id!r} rendered model_name {rendered!r} exceeds 31 chars"
                        )
                    if not _MODEL_NAME_RE.match(rendered):
                        errors.append(
                            f"{tag}: step {step_id!r} rendered model_name {rendered!r} has invalid chars"
                        )

            allowed_roots = {"run_id"} | prior_step_ids
            for ref in _extract_root_refs(args):
                if ref not in allowed_roots:
                    errors.append(
                        f"{tag}: step {step_id!r} references unknown or forward id {ref!r}"
                    )

            assertions = step.get("assertions", [])
            if not isinstance(assertions, list):
                errors.append(f"{tag}: step {step_id!r} 'assertions' must be a list")
            else:
                for a_idx, assertion in enumerate(assertions):
                    if not isinstance(assertion, dict):
                        errors.append(f"{tag}: step {step_id!r} assertion[{a_idx}] must be a dict")
                        continue
                    if not isinstance(assertion.get("path"), str):
                        errors.append(
                            f"{tag}: step {step_id!r} assertion[{a_idx}] missing 'path' string"
                        )
                    op = assertion.get("op")
                    if op not in VALID_ASSERTION_OPS:
                        errors.append(
                            f"{tag}: step {step_id!r} assertion[{a_idx}] invalid op {op!r}"
                        )
                    for ref in _extract_root_refs(assertion):
                        if ref not in allowed_roots:
                            errors.append(
                                f"{tag}: step {step_id!r} assertion[{a_idx}] unknown ref {ref!r}"
                            )

            if isinstance(step_id, str) and step_id.strip():
                prior_step_ids.add(step_id)

    return errors
