"""Deterministic Creo Feature Graph IR validator and lowering compiler.

Inspired by feature-graph.schema.json and mcp_gate.py's zero-side-effect
admission gate: every structural, unit, schema-version, node-reference, and
semantic_ref check executes offline before touching Creo or acquiring the
Toolkit channel.
"""

from __future__ import annotations

import copy
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from creo_mechdog.geometry_selectors import (
    SEMANTIC_REF_KIND,
    is_semantic_ref,
    validate_semantic_ref,
)
from creo_mechdog.schema import validate_operations
from creo_mechdog.validation_errors import PreflightError

CONTRACT_PATH = Path(__file__).resolve().parent / "contracts" / "creo-feature-ir.schema.json"
ACCEPTED_SCHEMA_VERSIONS = frozenset({"creo-ir/1.0"})
ACCEPTED_UNITS = frozenset({"mm"})
ACCEPTED_ANGLE_UNITS = frozenset({"deg"})
ACCEPTED_MODEL_TYPES = frozenset({"part", "sheetmetal", "assembly"})
_LABEL_RE = re.compile(r"^[a-z][a-z0-9_]{0,27}$")

SUPPORTED_NODE_TYPES = frozenset(
    {
        "box",
        "datum_plane",
        "datum_axis",
        "datum_csys",
        "datum_points",
        "sketch",
        "extrude",
        "revolve",
        "hole",
        "round",
        "fillet",
        "chamfer",
        "shell",
        "draft",
        "rib",
        "mirror",
        "linear_pattern",
        "axis_pattern",
        "sweep",
        "surface_fill",
        "surface_offset",
        "surface_loft",
        "surface_trim",
        "surface_round",
        "quilt_merge",
        "thicken",
        "solidify",
        "project_curve",
        "curve_from_points",
        "boolean_bodies",
    }
)

# Node types that map directly to a native operation of the same name (with
# node["id"] -> op["label"] and node["type"] -> op["op"]).
_PASSTHROUGH_TYPES = SUPPORTED_NODE_TYPES - {"box", "fillet"}


class IRValidationError(ValueError):
    """Structured offline IR validation failure (guaranteed zero native calls)."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "IR_VALIDATION_FAILED",
        node_id: str | None = None,
        errors: list[dict[str, Any]] | None = None,
    ) -> None:
        self.code = code
        self.node_id = node_id
        self.errors = errors or [{"code": code, "node_id": node_id, "message": message}]
        self.payload = {
            "status": "rejected",
            "error_code": code,
            "node_id": node_id,
            "message": message,
            "errors": self.errors,
            "native_called": False,
        }
        super().__init__(json.dumps(self.payload, ensure_ascii=False))


def _attach_node_ids(
    issues: list[dict[str, Any]], operation_nodes: list[str] | None
) -> list[dict[str, Any]]:
    """Map op_index-based issues onto their IR node ids (FEAT-176)."""
    out: list[dict[str, Any]] = []
    for issue in issues:
        entry = dict(issue)
        index = entry.get("op_index")
        if (
            operation_nodes is not None
            and isinstance(index, int)
            and 0 <= index < len(operation_nodes)
        ):
            entry.setdefault("node_id", operation_nodes[index])
        out.append(entry)
    return out


def _validation_error_issues(
    exc: ValidationError,
    operations: list[dict[str, Any]],
    operation_nodes: list[str] | None,
) -> list[dict[str, Any]]:
    """Bounded, input-free structured issues from a Pydantic validation error."""
    issues: list[dict[str, Any]] = []
    for item in exc.errors(include_url=False, include_input=False):
        loc = list(item.get("loc") or ())
        # OperationValidationError convention: the discriminated-union branch
        # name sits right after the op index and is internal, not a field.
        if (
            len(loc) >= 3
            and loc[0] == "operations"
            and isinstance(loc[1], int)
            and isinstance(loc[2], str)
        ):
            loc = [loc[0], loc[1], *loc[3:]]
        elif len(loc) >= 2 and isinstance(loc[0], int) and isinstance(loc[1], str):
            loc = [loc[0], *loc[2:]]
        op_index: int | None = None
        if len(loc) >= 2 and loc[0] == "operations" and isinstance(loc[1], int):
            op_index = loc[1]
            field_parts = loc[2:]
        elif loc and isinstance(loc[0], int):
            op_index = loc[0]
            field_parts = loc[1:]
        else:
            field_parts = loc
        field_path = ".".join(str(part) for part in field_parts)
        entry: dict[str, Any] = {
            "code": "IR_SCHEMA_VALIDATION_FAILED",
            "severity": "error",
            "type": item.get("type"),
            "reason": str(item.get("msg", "")).removeprefix("Value error, "),
        }
        if field_path:
            entry["field"] = field_path
        if op_index is not None and 0 <= op_index < len(operations):
            entry["op_index"] = op_index
            entry["label"] = operations[op_index].get("label")
        if isinstance(item.get("type"), str) and field_path:
            ctx = item.get("ctx") or {}
            fix: dict[str, Any] | None = None
            if item["type"] == "greater_than" and isinstance(ctx.get("gt"), (int, float)):
                bound = float(ctx["gt"])
                fix = {
                    "action": "set_field",
                    "field": field_path,
                    "suggested_value": bound + 1.0,
                }
            elif item["type"] == "greater_than_equal" and isinstance(ctx.get("ge"), (int, float)):
                fix = {
                    "action": "set_field",
                    "field": field_path,
                    "suggested_value": float(ctx["ge"]),
                }
            elif item["type"] == "less_than" and isinstance(ctx.get("lt"), (int, float)):
                fix = {
                    "action": "set_field",
                    "field": field_path,
                    "suggested_value": float(ctx["lt"]) - 1.0,
                }
            elif item["type"] == "less_than_equal" and isinstance(ctx.get("le"), (int, float)):
                fix = {
                    "action": "set_field",
                    "field": field_path,
                    "suggested_value": float(ctx["le"]),
                }
            if fix:
                entry["suggested_fix"] = fix
        issues.append(entry)
        if len(issues) >= 20:
            break
    return _attach_node_ids(issues, operation_nodes)


@dataclass(frozen=True)
class CompiledIR:
    schema_version: str
    units: str
    model_type: str
    model_name: str | None
    assertions: dict[str, Any] | None
    operations: list[dict[str, Any]]
    node_to_labels: dict[str, list[str]]
    # FEAT-176: static preflight warnings (b_spline degeneracy, ...).
    warnings: list[dict[str, Any]] = field(default_factory=list)
    # BUG-309: pre-validation lowered operations for general.submit(), which
    # runs validate_operations() at admission under StrictModel(extra="forbid").
    raw_operations: list[dict[str, Any]] = field(default_factory=list)


def load_ir_contract() -> dict[str, Any]:
    """Load the checked-in Creo IR JSON schema contract."""
    return json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))


def _finite_pos(value: Any, name: str, node_id: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise IRValidationError(
            f"Node '{node_id}': {name} must be a positive number",
            code="IR_INVALID_PARAM",
            node_id=node_id,
        )
    out = float(value)
    if not math.isfinite(out) or out <= 0.0:
        raise IRValidationError(
            f"Node '{node_id}': {name} must be finite and > 0",
            code="IR_INVALID_PARAM",
            node_id=node_id,
        )
    return out


def _validate_nested_semantic_refs(value: Any, path: str, node_id: str) -> Any:
    """Recursively validate any embedded {kind: 'semantic_ref', ...} objects."""
    if isinstance(value, dict):
        if is_semantic_ref(value):
            try:
                return validate_semantic_ref(value, path=path)
            except ValueError as exc:
                raise IRValidationError(
                    f"Node '{node_id}': {exc}",
                    code="IR_INVALID_SEMANTIC_REF",
                    node_id=node_id,
                ) from exc
        return {
            k: _validate_nested_semantic_refs(v, f"{path}.{k}", node_id) for k, v in value.items()
        }
    if isinstance(value, list):
        return [
            _validate_nested_semantic_refs(item, f"{path}[{idx}]", node_id)
            for idx, item in enumerate(value)
        ]
    return value


def _require_prior_label(
    ref_value: Any,
    seen_labels: set[str],
    *,
    field: str,
    node_id: str,
    allow_external: bool,
) -> None:
    if not isinstance(ref_value, str):
        return
    if not allow_external and ref_value not in seen_labels:
        raise IRValidationError(
            f"Node '{node_id}': {field}='{ref_value}' does not reference an earlier node in this IR",
            code="IR_UNRESOLVED_NODE_REF",
            node_id=node_id,
        )


def _lower_box_node(node: dict[str, Any], node_id: str) -> tuple[list[dict[str, Any]], list[str]]:
    width = _finite_pos(node.get("width_mm", node.get("width")), "width_mm", node_id)
    depth = _finite_pos(node.get("depth_mm", node.get("depth")), "depth_mm", node_id)
    height = _finite_pos(node.get("height_mm", node.get("height")), "height_mm", node_id)
    plane = node.get("plane", "XY")
    offset = node.get("offset", 0.0)
    if (
        isinstance(offset, bool)
        or not isinstance(offset, (int, float))
        or not math.isfinite(offset)
    ):
        raise IRValidationError(
            f"Node '{node_id}': offset must be a finite number",
            code="IR_INVALID_PARAM",
            node_id=node_id,
        )
    direction = node.get("direction", "positive")
    if direction not in ("positive", "negative", "symmetric"):
        raise IRValidationError(
            f"Node '{node_id}': direction must be 'positive', 'negative', or 'symmetric'",
            code="IR_INVALID_PARAM",
            node_id=node_id,
        )
    center = node.get("center_mm", [0.0, 0.0])
    if (
        not isinstance(center, (list, tuple))
        or len(center) != 2
        or any(
            isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c)
            for c in center
        )
    ):
        raise IRValidationError(
            f"Node '{node_id}': center_mm must be [cx, cy]",
            code="IR_INVALID_PARAM",
            node_id=node_id,
        )
    cx, cy = float(center[0]), float(center[1])
    sk_label = f"{node_id}_sk"
    if len(sk_label) > 28:
        sk_label = f"{node_id[:25]}_sk"
    sketch_op: dict[str, Any] = {
        "op": "sketch",
        "label": sk_label,
        "plane": plane,
        "offset": float(offset),
        "dimensioning": "coordinates",
        "entities": [
            {
                "type": "rectangle",
                "name": "rect",
                "min": [cx - width / 2.0, cy - depth / 2.0],
                "max": [cx + width / 2.0, cy + depth / 2.0],
            }
        ],
    }
    extrude_op: dict[str, Any] = {
        "op": "extrude",
        "label": node_id,
        "sketch": sk_label,
        "mode": node.get("mode", "add"),
        "depth_type": "blind",
        "depth": height,
        "direction": direction,
    }
    return [sketch_op, extrude_op], [sk_label, node_id]


def compile_ir(
    ir: dict[str, Any],
    *,
    allow_external_refs: bool = False,
) -> CompiledIR:
    """Validate a Creo Feature Graph IR document offline and lower it to operations."""
    if not isinstance(ir, dict):
        raise IRValidationError("IR document must be a JSON object", code="IR_INVALID_DOCUMENT")

    schema_version = ir.get("schema_version")
    if not isinstance(schema_version, str) or schema_version not in ACCEPTED_SCHEMA_VERSIONS:
        raise IRValidationError(
            f"Unsupported or missing schema_version: {schema_version!r}; "
            f"expected one of {sorted(ACCEPTED_SCHEMA_VERSIONS)}",
            code="IR_INVALID_SCHEMA_VERSION",
        )

    units = ir.get("units")
    if units not in ACCEPTED_UNITS:
        raise IRValidationError(
            f"Unsupported or missing units: {units!r}; Creo IR requires units='mm'",
            code="IR_INVALID_UNITS",
        )

    angle_units = ir.get("angle_units", "deg")
    if angle_units not in ACCEPTED_ANGLE_UNITS:
        raise IRValidationError(
            f"Unsupported angle_units: {angle_units!r}; Creo IR requires angle_units='deg'",
            code="IR_INVALID_UNITS",
        )

    model_type = ir.get("model_type", "part")
    if model_type not in ACCEPTED_MODEL_TYPES:
        raise IRValidationError(
            f"Unsupported model_type: {model_type!r}; expected one of {sorted(ACCEPTED_MODEL_TYPES)}",
            code="IR_INVALID_MODEL_TYPE",
        )

    model_name = ir.get("model_name")
    if model_name is not None and (not isinstance(model_name, str) or not model_name.strip()):
        raise IRValidationError(
            "model_name must be a non-empty string when provided", code="IR_INVALID_PARAM"
        )

    assertions = ir.get("assertions")
    if assertions is not None and not isinstance(assertions, dict):
        raise IRValidationError("assertions must be a JSON object", code="IR_INVALID_PARAM")

    nodes = ir.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        raise IRValidationError("IR requires a non-empty 'nodes' array", code="IR_EMPTY_NODES")

    operations: list[dict[str, Any]] = []
    operation_nodes: list[str] = []
    seen_ids: set[str] = set()
    seen_labels: set[str] = set()
    node_to_labels: dict[str, list[str]] = {}

    for index, raw_node in enumerate(nodes):
        if not isinstance(raw_node, dict):
            raise IRValidationError(f"nodes[{index}] must be an object", code="IR_INVALID_NODE")
        node_id = raw_node.get("id")
        if not isinstance(node_id, str) or not _LABEL_RE.match(node_id):
            raise IRValidationError(
                f"nodes[{index}].id={node_id!r} must match ^[a-z][a-z0-9_]{{0,27}}$",
                code="IR_INVALID_NODE_ID",
                node_id=str(node_id) if node_id is not None else None,
            )
        if node_id in seen_ids:
            raise IRValidationError(
                f"Duplicate node id '{node_id}'", code="IR_DUPLICATE_NODE_ID", node_id=node_id
            )
        seen_ids.add(node_id)

        node_type = raw_node.get("type")
        if not isinstance(node_type, str) or node_type not in SUPPORTED_NODE_TYPES:
            raise IRValidationError(
                f"Node '{node_id}': unsupported type {node_type!r}",
                code="IR_UNSUPPORTED_NODE_TYPE",
                node_id=node_id,
            )

        node = _validate_nested_semantic_refs(raw_node, f"nodes[{index}]", node_id)

        if node_type == "box":
            lowered_ops, produced = _lower_box_node(node, node_id)
            for lbl in produced:
                if lbl in seen_labels:
                    raise IRValidationError(
                        f"Node '{node_id}': generated label '{lbl}' collides with an earlier label",
                        code="IR_DUPLICATE_NODE_ID",
                        node_id=node_id,
                    )
                seen_labels.add(lbl)
            operations.extend(lowered_ops)
            operation_nodes.extend([node_id] * len(lowered_ops))
            node_to_labels[node_id] = produced
            continue

        # Map fillet -> round (Creo native terminology); other supported types map 1:1.
        native_op_name = "round" if node_type == "fillet" else node_type
        op_dict: dict[str, Any] = {"op": native_op_name, "label": node_id}
        for key, val in node.items():
            if key in ("id", "type"):
                continue
            op_dict[key] = val

        # Alias radius -> size on fillet/round for IR ergonomics.
        if native_op_name == "round" and "radius" in op_dict and "size" not in op_dict:
            op_dict["size"] = op_dict.pop("radius")

        # Validate intra-graph sketch/feature references before hitting Creo.
        if native_op_name in ("extrude", "revolve", "rib", "surface_fill"):
            _require_prior_label(
                op_dict.get("sketch"),
                seen_labels,
                field="sketch",
                node_id=node_id,
                allow_external=allow_external_refs,
            )
        elif native_op_name == "surface_loft":
            for idx_s, sec in enumerate(op_dict.get("sections") or ()):
                if isinstance(sec, str):
                    _require_prior_label(
                        sec,
                        seen_labels,
                        field=f"sections[{idx_s}]",
                        node_id=node_id,
                        allow_external=allow_external_refs,
                    )
            for idx_g, guide in enumerate(op_dict.get("guides") or ()):
                if isinstance(guide, str):
                    _require_prior_label(
                        guide,
                        seen_labels,
                        field=f"guides[{idx_g}]",
                        node_id=node_id,
                        allow_external=allow_external_refs,
                    )
        elif native_op_name in ("linear_pattern", "axis_pattern"):
            _require_prior_label(
                op_dict.get("feature"),
                seen_labels,
                field="feature",
                node_id=node_id,
                allow_external=allow_external_refs,
            )

        operations.append(op_dict)
        operation_nodes.append(node_id)
        seen_labels.add(node_id)
        node_to_labels[node_id] = [node_id]

    raw_ops = copy.deepcopy(operations)
    # Run the existing native operation schema validator offline as final gate.
    try:
        validated_ops = validate_operations(operations)
    except PreflightError as exc:
        raise IRValidationError(
            f"Lowered operation validation failed: {exc}",
            code="IR_PREFLIGHT_REJECTED",
            errors=_attach_node_ids(exc.errors, operation_nodes),
        ) from exc
    except ValidationError as exc:
        raise IRValidationError(
            f"Lowered operation validation failed: {exc}",
            code="IR_SCHEMA_VALIDATION_FAILED",
            errors=_validation_error_issues(exc, operations, operation_nodes),
        ) from exc
    except Exception as exc:  # noqa: BLE001
        raise IRValidationError(
            f"Lowered operation validation failed: {exc}",
            code="IR_SCHEMA_VALIDATION_FAILED",
        ) from exc

    # FEAT-176: static preflight runs on the final lowered operations. With
    # allow_external_refs the external model may legitimately own labels this
    # IR never defines (known_labels=None skips the unresolved check), but a
    # reference to a node defined *later* in this IR is always a defect.
    from creo_mechdog.static_preflight import run_static_preflight

    report = run_static_preflight(
        validated_ops,
        known_labels=None,
        operation_nodes=operation_nodes,
        check_unresolved=not allow_external_refs,
        include_warnings=True,
    )
    if report.errors:
        issues = _attach_node_ids(report.errors, operation_nodes)
        first = issues[0]
        raise IRValidationError(
            "IR preflight rejected the lowered plan: "
            + "; ".join(str(issue.get("reason") or issue.get("code")) for issue in issues[:3]),
            code="IR_PREFLIGHT_REJECTED",
            node_id=first.get("node_id"),
            errors=issues,
        )

    return CompiledIR(
        schema_version=schema_version,
        units=units,
        model_type=model_type,
        model_name=model_name,
        assertions=assertions,
        operations=validated_ops,
        node_to_labels=node_to_labels,
        warnings=list(report.warnings),
        raw_operations=raw_ops,
    )


__all__ = [
    "ACCEPTED_ANGLE_UNITS",
    "ACCEPTED_MODEL_TYPES",
    "ACCEPTED_SCHEMA_VERSIONS",
    "ACCEPTED_UNITS",
    "CONTRACT_PATH",
    "CompiledIR",
    "IRValidationError",
    "SEMANTIC_REF_KIND",
    "SUPPORTED_NODE_TYPES",
    "compile_ir",
    "load_ir_contract",
]
