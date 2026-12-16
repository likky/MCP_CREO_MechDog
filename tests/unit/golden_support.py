"""Pure-stdlib golden JSON snapshot helper for offline contract regression tests."""

from __future__ import annotations

import difflib
import json
import os
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLDEN_ROOT = Path(__file__).resolve().parent / "golden"
DEFAULT_VOLATILE_KEYS = frozenset(
    {"timestamp", "created_at", "started_at", "finished_at", "elapsed_seconds"}
)


def golden_path(name: str) -> Path:
    """Return the path to a checked-in golden JSON snapshot under ``tests/unit/golden/``."""
    return GOLDEN_ROOT / f"{name}.json"


def _normalize_string(text: str) -> str:
    native_root = str(REPO_ROOT)
    posix_root = REPO_ROOT.as_posix()
    for prefix in (native_root, posix_root):
        if prefix and prefix in text:
            text = text.replace(prefix, "<REPO_ROOT>")
    return text


def normalize_for_golden(
    value: Any,
    *,
    volatile_keys: frozenset[str] = DEFAULT_VOLATILE_KEYS,
) -> Any:
    """Recursively normalize payloads into a deterministic JSON-serializable structure."""
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key in sorted(value.keys(), key=str):
            raw_item = value[key]
            if key in volatile_keys and raw_item is not None:
                out[key] = "<VOLATILE>"
            else:
                out[key] = normalize_for_golden(raw_item, volatile_keys=volatile_keys)
        return out
    if isinstance(value, (list, tuple)):
        return [normalize_for_golden(item, volatile_keys=volatile_keys) for item in value]
    if isinstance(value, float) and not isinstance(value, bool):
        rounded = round(value, 6)
        return 0.0 if rounded == 0.0 else rounded
    if isinstance(value, str):
        return _normalize_string(value)
    return value


def assert_golden(
    test_case: unittest.TestCase,
    name: str,
    payload: Any,
    *,
    volatile_keys: frozenset[str] = DEFAULT_VOLATILE_KEYS,
) -> None:
    """Compare normalized ``payload`` against ``golden/<name>.json`` (or update if enabled)."""
    path = golden_path(name)
    normalized = normalize_for_golden(payload, volatile_keys=volatile_keys)
    actual = json.dumps(normalized, ensure_ascii=False, indent=2, sort_keys=True) + "\n"

    if os.environ.get("UPDATE_GOLDEN") == "1":
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(actual)
        return

    if not path.is_file():
        test_case.fail(
            f"Missing golden snapshot: {path}. Re-run with UPDATE_GOLDEN=1 to create/update."
        )

    expected = path.read_text(encoding="utf-8")
    if actual != expected:
        diff_lines = list(
            difflib.unified_diff(
                expected.splitlines(keepends=True),
                actual.splitlines(keepends=True),
                fromfile=f"expected:{path.name}",
                tofile="actual",
            )
        )
        preview = "".join(diff_lines[:120])
        if len(diff_lines) > 120:
            preview += f"\n... ({len(diff_lines) - 120} more diff lines truncated)"
        test_case.fail(f"Golden snapshot mismatch for '{name}':\n{preview}")
