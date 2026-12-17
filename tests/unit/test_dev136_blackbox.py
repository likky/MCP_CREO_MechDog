"""Offline unit tests for DEV-136 public-MCP black-box regression runner."""

from __future__ import annotations

import ast
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import package as pkg_tool  # noqa: E402
from tools.blackbox import EVIDENCE_CLASS  # noqa: E402
from tools.blackbox.assertions import evaluate_assertions, render_template, resolve_path  # noqa: E402
from tools.blackbox.runner import render_markdown_report, run_scenario  # noqa: E402
from tools.blackbox.schema import (  # noqa: E402
    SCENARIOS_DIR,
    load_backlog_ids,
    load_scenarios,
    validate_scenarios,
)


class _FakeMCPClient:
    """Minimal async MCP client stub returning scripted replies per call."""

    def __init__(self, responses: list[tuple[bool, dict | None, str | None]]) -> None:
        self._responses = list(responses)
        self.calls: list[tuple[str, dict]] = []

    async def call_tool(self, tool: str, args: dict) -> SimpleNamespace:
        self.calls.append((tool, args))
        if not self._responses:
            raise AssertionError(f"Unexpected extra call_tool({tool!r}, {args!r})")
        is_error, structured, text = self._responses.pop(0)
        content = [SimpleNamespace(text=text)] if text is not None else []
        return SimpleNamespace(is_error=is_error, structured_content=structured, content=content)


class TestBlackboxAssertions(unittest.TestCase):
    def test_resolve_path_dot_index_wildcard(self) -> None:
        data = {
            "a": {"b": [10, 20]},
            "surfaces": [{"radius_mm": 5.0}, {"name": "plane"}, {"radius_mm": 3.5}],
        }
        self.assertEqual(resolve_path(data, ""), (True, data))
        self.assertEqual(resolve_path(data, "a.b[1]"), (True, 20))
        self.assertEqual(resolve_path(data, "a.b[5]"), (False, None))
        self.assertEqual(resolve_path(data, "surfaces[*].radius_mm"), (True, [5.0, 3.5]))

    def test_render_template_typed_and_embedded(self) -> None:
        ctx = {"run_id": "abc123", "s1": {"model_id": "m1", "revision": 2}}
        rendered = render_template(
            {
                "name": "bb_box_${run_id}",
                "model_id": "${s1.model_id}",
                "expected_revision": "${s1.revision}",
            },
            ctx,
        )
        self.assertEqual(rendered["name"], "bb_box_abc123")
        self.assertEqual(rendered["model_id"], "m1")
        self.assertEqual(rendered["expected_revision"], 2)
        self.assertIsInstance(rendered["expected_revision"], int)
        with self.assertRaises(KeyError):
            render_template("${missing.path}", ctx)

    def test_assertion_operators(self) -> None:
        data = {
            "flag": True,
            "count": 1,
            "vol": 100.0004,
            "tags": ["alpha", "beta"],
            "msg": "adjacent 0 of 2",
            "none_val": None,
        }
        specs = [
            {"path": "flag", "op": "equals", "value": True},
            {"path": "count", "op": "equals", "value": True},  # bool != int
            {"path": "count", "op": "not_equals", "value": 2},
            {"path": "vol", "op": "approx", "target": 100.0, "abs_tol": 1e-3},
            {"path": "vol", "op": "range", "min": 99.0, "max": 101.0},
            {"path": "tags", "op": "exists", "value": True},
            {"path": "missing_key", "op": "absent", "value": True},
            {"path": "tags", "op": "contains", "value": "alpha"},
            {"path": "msg", "op": "contains_all", "value": ["adjacent", "0 of 2"]},
            {"path": "msg", "op": "contains_any", "value": ["nope", "adjacent"]},
            {"path": "msg", "op": "not_contains", "value": "forbidden"},
            {"path": "count", "op": "in", "value": [1, 2]},
            {"path": "tags", "op": "len_eq", "value": 2},
            {"path": "tags", "op": "len_gte", "value": 2},
            {"path": "tags", "op": "len_lte", "value": 2},
            {"path": "none_val", "op": "type", "value": "null"},
            {"path": "msg", "op": "regex", "value": r"\d+ of \d+"},
        ]
        results = evaluate_assertions(data, specs, {})
        self.assertTrue(results[0]["passed"])
        self.assertFalse(results[1]["passed"])
        for res in results[2:]:
            self.assertTrue(res["passed"], res)


class TestBlackboxSchemaAndIsolation(unittest.TestCase):
    def test_repo_scenarios_valid_and_at_least_50(self) -> None:
        scenarios = load_scenarios(SCENARIOS_DIR)
        self.assertGreaterEqual(len(scenarios), 50)
        backlog_ids = load_backlog_ids(REPO_ROOT)
        errors = validate_scenarios(scenarios, backlog_ids=backlog_ids)
        self.assertEqual(errors, [])

    def test_validate_scenarios_rejects_bad_inputs(self) -> None:
        bad = [
            {
                "id": "dup",
                "title": "t",
                "category": "bad_cat",
                "tool_profile": "weird",
                "covers": ["UNKNOWN-999"],
                "requires_creo": False,
                "requires_callback": False,
                "steps": [
                    {
                        "id": "s1",
                        "tool": "not_creo",
                        "args": {
                            "model_name": "no_prefix_" + "x" * 25,
                            "ref": "${s2.id}",
                        },
                        "assertions": [{"path": "a", "op": "bogus_op"}],
                    }
                ],
            },
            {
                "id": "dup",
                "title": "",
                "category": "solid",
                "tool_profile": "compact",
                "covers": [],
                "requires_creo": "yes",
                "requires_callback": False,
                "steps": [],
            },
        ]
        errors = validate_scenarios(bad, backlog_ids={"BUG-001"})
        joined = "\n".join(errors)
        self.assertIn("invalid category", joined)
        self.assertIn("invalid tool_profile", joined)
        self.assertIn("UNKNOWN-999", joined)
        self.assertIn("must start with 'creo_'", joined)
        self.assertIn("must start with 'bb_'", joined)
        self.assertIn("exceeds 31 chars", joined)
        self.assertIn("unknown or forward id", joined)
        self.assertIn("invalid op", joined)
        self.assertIn("duplicate scenario id", joined)

    def test_strict_blackbox_isolation_no_creo_mechdog_imports(self) -> None:
        bb_dir = REPO_ROOT / "tools" / "blackbox"
        for py_file in sorted(bb_dir.glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertFalse(
                            alias.name.startswith("creo_mechdog"),
                            f"{py_file.name} imports {alias.name}",
                        )
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    self.assertFalse(
                        mod.startswith("creo_mechdog"),
                        f"{py_file.name} imports from {mod}",
                    )

    def test_package_allowlist_ships_blackbox_scenarios(self) -> None:
        files = pkg_tool.source_files(REPO_ROOT)
        rels = {p.relative_to(REPO_ROOT).as_posix() for p in files}
        for json_path in SCENARIOS_DIR.glob("*.json"):
            rel = json_path.relative_to(REPO_ROOT).as_posix()
            self.assertIn(rel, rels, f"Missing {rel} from tools/package.py allowlist")


class TestBlackboxRunner(unittest.IsolatedAsyncioTestCase):
    async def test_run_scenario_busy_retry_and_job_poll(self) -> None:
        scenario = {
            "id": "fake_solid",
            "title": "Fake solid flow",
            "category": "solid",
            "tool_profile": "compact",
            "covers": ["BUG-307"],
            "requires_creo": True,
            "requires_callback": False,
            "steps": [
                {
                    "id": "build",
                    "tool": "creo_execute_plan",
                    "args": {"model_name": "bb_fake_${run_id}"},
                    "wait_job": {"detail": "summary", "timeout_seconds": 30},
                    "require_reloaded": True,
                    "assertions": [
                        {"path": "status", "op": "equals", "value": "succeeded"},
                        {"path": "result.volume_mm3", "op": "approx", "target": 100.0},
                    ],
                },
                {
                    "id": "inspect",
                    "tool": "creo_inspect_model",
                    "args": {"model_id": "${build.model_id}"},
                    "assertions": [{"path": "ok", "op": "equals", "value": True}],
                },
            ],
        }
        client = _FakeMCPClient(
            [
                # 1st attempt rejected as busy before acceptance -> retry allowed
                (True, {"status": "busy", "error_code": "toolkit_busy"}, None),
                # 2nd attempt accepted (queued)
                (False, {"job_id": "j1", "model_id": "m1", "status": "queued"}, None),
                # Poll returns terminal poll view (detail='poll')
                (
                    False,
                    {"job_id": "j1", "model_id": "m1", "status": "succeeded", "detail": "poll"},
                    None,
                ),
                # Final detail fetch returns detail='summary'
                (
                    False,
                    {
                        "job_id": "j1",
                        "model_id": "m1",
                        "status": "succeeded",
                        "detail": "summary",
                        "result": {"volume_mm3": 100.0, "saved_file_reloaded_and_verified": True},
                    },
                    None,
                ),
                # Step 2 inspect
                (False, {"ok": True}, None),
            ]
        )
        res = await run_scenario(client, scenario, run_id="123456", busy_retry_budget=10.0)
        self.assertEqual(res["status"], "passed", res)
        self.assertEqual(res["job_ids"], ["j1"])
        self.assertEqual(res["model_ids"], ["m1"])
        self.assertEqual(res["steps"][0]["busy_retries"], 1)
        self.assertEqual(client.calls[-1][1], {"model_id": "m1"})

    async def test_run_scenario_skips_when_callback_not_ready(self) -> None:
        scenario = {
            "id": "cb_only",
            "title": "Callback scenario",
            "category": "surface_loft",
            "tool_profile": "compact",
            "covers": ["FEAT-168"],
            "requires_creo": True,
            "requires_callback": True,
            "steps": [{"id": "s1", "tool": "creo_server_info", "args": {}, "assertions": []}],
        }
        client = _FakeMCPClient([])
        res = await run_scenario(client, scenario, run_id="123456", callback_ready=False)
        self.assertEqual(res["status"], "skipped")
        self.assertEqual(res["skip_reason"], "callback_not_ready")

    def test_render_markdown_includes_evidence_class(self) -> None:
        md = render_markdown_report(
            {
                "evidence_class": EVIDENCE_CLASS,
                "timestamp_utc": "2026-12-17T00:00:00Z",
                "run_id": "abc",
                "offline": True,
                "git_commit": "deadbeef",
                "git_dirty": False,
                "server_info": {"version": "0.87.1", "creo_root": "C:/Creo"},
                "session_info": {},
                "summary": {
                    "total": 1,
                    "passed": 1,
                    "failed": 0,
                    "skipped": 0,
                    "error": 0,
                    "duration_seconds": 0.1,
                },
                "scenarios": [
                    {
                        "id": "s01",
                        "category": "protocol",
                        "tool_profile": "compact",
                        "status": "passed",
                        "duration_seconds": 0.1,
                        "covers": ["BUG-302"],
                        "job_ids": [],
                    }
                ],
            }
        )
        self.assertIn(EVIDENCE_CLASS, md)
        self.assertIn("s01", md)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
