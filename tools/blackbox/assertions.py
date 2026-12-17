"""Path resolution, template interpolation, and assertion evaluation for black-box scenarios."""

from __future__ import annotations

import math
import re
from typing import Any

_PLACEHOLDER_RE = re.compile(r"\$\{([A-Za-z0-9_.\[\]*-]+)\}")
_TOKEN_RE = re.compile(r"([^[.\]]+)|\[(\*|\d+)\]")
_MISSING = object()

VALID_ASSERTION_OPS = frozenset(
    {
        "equals",
        "not_equals",
        "approx",
        "range",
        "exists",
        "absent",
        "contains",
        "contains_all",
        "contains_any",
        "not_contains",
        "in",
        "any_of",
        "len_eq",
        "len_gte",
        "len_lte",
        "type",
        "regex",
    }
)


def _tokenize_path(path: str) -> list[tuple[str, str | int]]:
    tokens: list[tuple[str, str | int]] = []
    pos = 0
    length = len(path)
    while pos < length:
        if path[pos] == ".":
            pos += 1
            continue
        match = _TOKEN_RE.match(path, pos)
        if not match:
            raise ValueError(f"Invalid path syntax at offset {pos} in {path!r}")
        key_part, idx_part = match.groups()
        if key_part is not None:
            tokens.append(("key", key_part))
        elif idx_part == "*":
            tokens.append(("wildcard", "*"))
        else:
            tokens.append(("index", int(idx_part)))
        pos = match.end()
    return tokens


def _walk(obj: Any, tokens: list[tuple[str, str | int]], offset: int) -> tuple[bool, Any]:
    if offset >= len(tokens):
        return True, obj
    kind, val = tokens[offset]
    if kind == "key":
        if isinstance(obj, dict) and val in obj:
            return _walk(obj[val], tokens, offset + 1)
        return False, None
    if kind == "index":
        assert isinstance(val, int)
        if isinstance(obj, (list, tuple)) and 0 <= val < len(obj):
            return _walk(obj[val], tokens, offset + 1)
        return False, None
    if kind == "wildcard":
        if not isinstance(obj, (list, tuple)):
            return False, None
        collected: list[Any] = []
        for item in obj:
            ok, resolved = _walk(item, tokens, offset + 1)
            if ok:
                collected.append(resolved)
        return True, collected
    return False, None


def resolve_path(obj: Any, path: str) -> tuple[bool, Any]:
    """Resolve dot/bracket/wildcard paths like ``surfaces[*].radius_mm`` on *obj*."""
    if path == "":
        return True, obj
    tokens = _tokenize_path(path)
    return _walk(obj, tokens, 0)


def _lookup_context(expr: str, context: dict[str, Any]) -> Any:
    ok, val = resolve_path(context, expr)
    if not ok:
        raise KeyError(f"Unresolved template expression: ${{{expr}}}")
    return val


def render_template(value: Any, context: dict[str, Any]) -> Any:
    """Recursively substitute ``${expr}`` placeholders using *context*."""
    if isinstance(value, dict):
        return {k: render_template(v, context) for k, v in value.items()}
    if isinstance(value, list):
        return [render_template(item, context) for item in value]
    if isinstance(value, str):
        full = _PLACEHOLDER_RE.fullmatch(value)
        if full:
            return _lookup_context(full.group(1), context)

        def _replace(match: re.Match[str]) -> str:
            resolved = _lookup_context(match.group(1), context)
            return str(resolved)

        return _PLACEHOLDER_RE.sub(_replace, value)
    return value


def _strict_equal(actual: Any, expected: Any) -> bool:
    if isinstance(actual, bool) != isinstance(expected, bool):
        return False
    return actual == expected


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _type_matches(actual: Any, expected_type: str) -> bool:
    if expected_type == "null":
        return actual is None
    if expected_type == "bool":
        return isinstance(actual, bool)
    if expected_type == "int":
        return isinstance(actual, int) and not isinstance(actual, bool)
    if expected_type == "float":
        return isinstance(actual, float)
    if expected_type == "number":
        return _is_number(actual)
    if expected_type == "str":
        return isinstance(actual, str)
    if expected_type == "list":
        return isinstance(actual, list)
    if expected_type == "dict":
        return isinstance(actual, dict)
    return False


def _evaluate_one(data: Any, spec: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    path = spec["path"]
    op = spec["op"]
    raw_expected = spec.get("value")
    if op == "approx" and "value" not in spec:
        raw_expected = {
            "target": spec.get("target"),
            "abs_tol": spec.get("abs_tol", 1e-3),
            "rel_tol": spec.get("rel_tol", 0.0),
        }
    elif op == "range" and "value" not in spec:
        raw_expected = {"min": spec.get("min"), "max": spec.get("max")}

    expected = render_template(raw_expected, context) if raw_expected is not None else None
    found, actual = resolve_path(data, path)

    if op == "exists":
        want = True if expected is None else bool(expected)
        passed = found is want
        detail = f"exists={found}"
        return {
            "passed": passed,
            "path": path,
            "op": op,
            "expected": want,
            "actual": found,
            "detail": detail,
        }

    if op == "absent":
        want = True if expected is None else bool(expected)
        passed = (not found) is want
        detail = f"absent={not found}"
        return {
            "passed": passed,
            "path": path,
            "op": op,
            "expected": want,
            "actual": not found,
            "detail": detail,
        }

    if not found:
        return {
            "passed": False,
            "path": path,
            "op": op,
            "expected": expected,
            "actual": None,
            "detail": f"path not found: {path!r}",
        }

    passed = False
    detail = ""

    if op == "equals":
        passed = _strict_equal(actual, expected)
        detail = "equal" if passed else f"expected {expected!r}, got {actual!r}"
    elif op == "not_equals":
        passed = not _strict_equal(actual, expected)
        detail = "not equal" if passed else f"unexpectedly equal to {expected!r}"
    elif op == "approx":
        if isinstance(expected, dict):
            target = expected.get("target")
            abs_tol = float(expected.get("abs_tol", 1e-3))
            rel_tol = float(expected.get("rel_tol", 0.0))
        else:
            target = expected
            abs_tol = float(spec.get("abs_tol", 1e-3))
            rel_tol = float(spec.get("rel_tol", 0.0))
        if _is_number(actual) and _is_number(target):
            passed = math.isclose(float(actual), float(target), rel_tol=rel_tol, abs_tol=abs_tol)
            diff = abs(float(actual) - float(target))
            detail = f"diff={diff:.6g} (abs_tol={abs_tol}, rel_tol={rel_tol})"
        else:
            detail = f"non-numeric approx operand(s): actual={actual!r}, target={target!r}"
    elif op == "range":
        if not isinstance(expected, dict):
            detail = f"range expected dict, got {expected!r}"
        elif not _is_number(actual):
            detail = f"actual is not numeric: {actual!r}"
        else:
            lo = expected.get("min")
            hi = expected.get("max")
            ok_lo = lo is None or float(actual) >= float(lo)
            ok_hi = hi is None or float(actual) <= float(hi)
            passed = ok_lo and ok_hi
            detail = f"actual={actual} in [{lo}, {hi}] -> {passed}"
    elif op == "contains":
        if isinstance(actual, str):
            passed = str(expected) in actual
        elif isinstance(actual, (list, tuple, dict, set)):
            passed = (
                any(_strict_equal(item, expected) for item in actual)
                if isinstance(actual, (list, tuple))
                else (expected in actual)
            )
        detail = f"contains({expected!r}) -> {passed}"
    elif op == "contains_all":
        items = expected if isinstance(expected, list) else [expected]
        if isinstance(actual, str):
            passed = all(str(x) in actual for x in items)
        elif isinstance(actual, (list, tuple)):
            passed = all(any(_strict_equal(a, x) for a in actual) for x in items)
        elif isinstance(actual, dict):
            passed = all(x in actual for x in items)
        detail = f"contains_all({items!r}) -> {passed}"
    elif op == "contains_any":
        items = expected if isinstance(expected, list) else [expected]
        if isinstance(actual, str):
            passed = any(str(x) in actual for x in items)
        elif isinstance(actual, (list, tuple)):
            passed = any(any(_strict_equal(a, x) for a in actual) for x in items)
        elif isinstance(actual, dict):
            passed = any(x in actual for x in items)
        detail = f"contains_any({items!r}) -> {passed}"
    elif op == "not_contains":
        if isinstance(actual, str):
            passed = str(expected) not in actual
        elif isinstance(actual, (list, tuple)):
            passed = not any(_strict_equal(a, expected) for a in actual)
        elif isinstance(actual, dict):
            passed = expected not in actual
        detail = f"not_contains({expected!r}) -> {passed}"
    elif op in ("in", "any_of"):
        choices = expected if isinstance(expected, list) else [expected]
        passed = any(_strict_equal(actual, choice) for choice in choices)
        detail = f"{actual!r} in {choices!r} -> {passed}"
    elif op in ("len_eq", "len_gte", "len_lte"):
        if isinstance(actual, (str, list, tuple, dict, set)):
            length = len(actual)
            target_len = int(expected)
            if op == "len_eq":
                passed = length == target_len
            elif op == "len_gte":
                passed = length >= target_len
            else:
                passed = length <= target_len
            detail = f"len={length} ({op} {target_len})"
        else:
            detail = f"object of type {type(actual).__name__} has no len()"
    elif op == "type":
        passed = _type_matches(actual, str(expected))
        detail = f"type={type(actual).__name__}, expected={expected!r}"
    elif op == "regex":
        if isinstance(actual, str):
            passed = re.search(str(expected), actual) is not None
            detail = f"regex {expected!r} matched={passed}"
        else:
            detail = f"regex requires str, got {type(actual).__name__}"
    else:
        detail = f"unsupported op: {op!r}"

    return {
        "passed": passed,
        "path": path,
        "op": op,
        "expected": expected,
        "actual": actual,
        "detail": detail,
    }


def evaluate_assertions(
    data: Any, assertions: list[dict[str, Any]], context: dict[str, Any]
) -> list[dict[str, Any]]:
    """Evaluate all assertion specs against *data* using *context* for templates."""
    return [_evaluate_one(data, spec, context) for spec in assertions]
