"""Serial public-MCP stdio regression runner for DEV-136."""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp import Client
from mcp.client.stdio import StdioServerParameters

from tools.blackbox import EVIDENCE_CLASS
from tools.blackbox.assertions import evaluate_assertions, render_template

TERMINAL_JOB_STATUSES = frozenset(
    {"succeeded", "failed", "unknown_outcome", "cancelled", "aborted"}
)
ACTIVE_STARTUP_STATES = frozenset(
    {
        "checking",
        "waiting_for_channel",
        "building_worker",
        "connecting",
        "starting",
        "waiting_for_connection",
    }
)


def _extract_payload(reply: Any) -> dict[str, Any]:
    structured = getattr(reply, "structured_content", None)
    if isinstance(structured, dict):
        return structured
    content = getattr(reply, "content", None) or []
    texts: list[str] = []
    for item in content:
        text = getattr(item, "text", None)
        if isinstance(text, str) and text:
            texts.append(text)
    raw_text = "\n".join(texts)
    if raw_text:
        try:
            parsed = json.loads(raw_text)
            if isinstance(parsed, dict):
                return parsed
            return {"_value": parsed}
        except json.JSONDecodeError:
            return {"_raw_text": raw_text}
    return {}


def _is_busy_rejection(is_error: bool, payload: dict[str, Any]) -> bool:
    if payload.get("status") == "busy" or payload.get("error_code") == "toolkit_busy":
        return True
    raw = str(payload.get("_raw_text") or payload.get("message") or "").lower()
    return is_error and "toolkit_busy" in raw


def _git_metadata(repo_root: Path) -> tuple[str | None, bool | None]:
    try:
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
            creationflags=flags,
        )
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
            creationflags=flags,
        )
        rev = commit.stdout.strip() if commit.returncode == 0 else None
        dirty = bool(status.stdout.strip()) if status.returncode == 0 else None
        return rev, dirty
    except (OSError, subprocess.SubprocessError):
        return None, None


async def _call_tool_with_busy_retry(
    client: Client,
    tool: str,
    args: dict[str, Any],
    *,
    busy_retry_budget: float,
) -> tuple[bool, dict[str, Any], int]:
    """Call a tool serially, retrying ONLY when rejected as busy before acceptance."""
    deadline = time.monotonic() + max(0.0, busy_retry_budget)
    busy_retries = 0
    while True:
        reply = await client.call_tool(tool, args)
        is_error = bool(getattr(reply, "is_error", False))
        payload = _extract_payload(reply)
        if _is_busy_rejection(is_error, payload) and time.monotonic() < deadline:
            busy_retries += 1
            await asyncio.sleep(2.0)
            continue
        return is_error, payload, busy_retries


async def _wait_for_job(
    client: Client,
    initial_payload: dict[str, Any],
    wait_cfg: dict[str, Any],
) -> tuple[bool, dict[str, Any]]:
    job_id = initial_payload.get("job_id")
    if not isinstance(job_id, str) or not job_id:
        return False, initial_payload

    target_detail = str(wait_cfg.get("detail") or "compact")
    timeout_s = float(wait_cfg.get("timeout_seconds") or 180.0)
    poll_wait_s = int(wait_cfg.get("poll_wait_seconds") or 20)
    deadline = time.monotonic() + timeout_s

    current = initial_payload
    last_is_error = False
    while current.get("status") not in TERMINAL_JOB_STATUSES:
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Job {job_id} did not reach terminal status within {timeout_s}s")
        remaining = max(1, min(poll_wait_s, int(deadline - time.monotonic())))
        reply = await client.call_tool(
            "creo_get_job",
            {"job_id": job_id, "detail": "poll", "wait_seconds": remaining},
        )
        last_is_error = bool(getattr(reply, "is_error", False))
        current = _extract_payload(reply)
        if current.get("status") not in TERMINAL_JOB_STATUSES:
            await asyncio.sleep(0.5)

    if current.get("detail") != target_detail:
        final_args: dict[str, Any] = {"job_id": job_id, "detail": target_detail}
        if wait_cfg.get("section") is not None:
            final_args["section"] = wait_cfg["section"]
        if wait_cfg.get("sections") is not None:
            final_args["sections"] = wait_cfg["sections"]
        if wait_cfg.get("limit") is not None:
            final_args["limit"] = wait_cfg["limit"]
        reply = await client.call_tool("creo_get_job", final_args)
        last_is_error = bool(getattr(reply, "is_error", False))
        current = _extract_payload(reply)

    return last_is_error, current


def _reloaded_flag(payload: dict[str, Any]) -> Any:
    if "saved_file_reloaded_and_verified" in payload:
        return payload.get("saved_file_reloaded_and_verified")
    result = payload.get("result")
    if isinstance(result, dict) and "saved_file_reloaded_and_verified" in result:
        return result.get("saved_file_reloaded_and_verified")
    return None


async def run_scenario(
    client: Client,
    scenario: dict[str, Any],
    *,
    run_id: str,
    callback_ready: bool | None = None,
    busy_retry_budget: float = 60.0,
) -> dict[str, Any]:
    """Execute one scenario strictly serially against *client*."""
    started = time.monotonic()
    sc_id = scenario["id"]
    base_record: dict[str, Any] = {
        "id": sc_id,
        "title": scenario["title"],
        "category": scenario["category"],
        "tool_profile": scenario["tool_profile"],
        "covers": list(scenario["covers"]),
        "requires_creo": bool(scenario["requires_creo"]),
        "requires_callback": bool(scenario["requires_callback"]),
    }

    if scenario.get("requires_callback") and callback_ready is False:
        return {
            **base_record,
            "status": "skipped",
            "skip_reason": "callback_not_ready",
            "duration_seconds": round(time.monotonic() - started, 3),
            "steps": [],
            "job_ids": [],
            "model_ids": [],
        }

    context: dict[str, Any] = {"run_id": run_id}
    step_records: list[dict[str, Any]] = []
    job_ids: list[str] = []
    model_ids: list[str] = []
    overall_status = "passed"
    error_message: str | None = None

    for step in scenario["steps"]:
        step_id = step["id"]
        tool = step["tool"]
        step_started = time.monotonic()
        try:
            rendered_args = render_template(step.get("args", {}), context)
            is_error, payload, busy_retries = await _call_tool_with_busy_retry(
                client, tool, rendered_args, busy_retry_budget=busy_retry_budget
            )
            if isinstance(payload.get("job_id"), str) and payload["job_id"]:
                job_ids.append(payload["job_id"])
            if isinstance(payload.get("model_id"), str) and payload["model_id"]:
                model_ids.append(payload["model_id"])

            wait_cfg = step.get("wait_job")
            if (
                wait_cfg
                and not is_error
                and isinstance(payload.get("job_id"), str)
                and payload["job_id"]
            ):
                cfg_dict = wait_cfg if isinstance(wait_cfg, dict) else {}
                is_error, payload = await _wait_for_job(client, payload, cfg_dict)
                if isinstance(payload.get("model_id"), str) and payload["model_id"]:
                    model_ids.append(payload["model_id"])

            context[step_id] = payload

            expect_mcp_error = bool(step.get("expect_mcp_error", False))
            mcp_error_ok = is_error is expect_mcp_error
            assertion_results = evaluate_assertions(payload, step.get("assertions", []), context)

            if step.get("require_reloaded"):
                reloaded = _reloaded_flag(payload)
                assertion_results.append(
                    {
                        "passed": reloaded is True,
                        "path": "saved_file_reloaded_and_verified",
                        "op": "equals",
                        "expected": True,
                        "actual": reloaded,
                        "detail": (
                            "reloaded verified"
                            if reloaded is True
                            else f"expected True, got {reloaded!r}"
                        ),
                    }
                )

            if not mcp_error_ok:
                assertion_results.insert(
                    0,
                    {
                        "passed": False,
                        "path": "_mcp_is_error",
                        "op": "equals",
                        "expected": expect_mcp_error,
                        "actual": is_error,
                        "detail": (
                            f"MCP is_error={is_error}, expected {expect_mcp_error}; "
                            f"payload={json.dumps(payload, ensure_ascii=False)[:300]}"
                        ),
                    },
                )

            step_passed = mcp_error_ok and all(item["passed"] for item in assertion_results)
            step_records.append(
                {
                    "id": step_id,
                    "tool": tool,
                    "passed": step_passed,
                    "is_error": is_error,
                    "busy_retries": busy_retries,
                    "job_id": payload.get("job_id"),
                    "model_id": payload.get("model_id"),
                    "duration_seconds": round(time.monotonic() - step_started, 3),
                    "assertions": assertion_results,
                }
            )
            if not step_passed:
                overall_status = "failed"
                break
        except Exception as exc:  # noqa: BLE001
            overall_status = "error"
            error_message = f"{type(exc).__name__}: {exc}"
            step_records.append(
                {
                    "id": step_id,
                    "tool": tool,
                    "passed": False,
                    "error": error_message,
                    "duration_seconds": round(time.monotonic() - step_started, 3),
                    "assertions": [],
                }
            )
            break

    dedup_jobs = list(dict.fromkeys(job_ids))
    dedup_models = list(dict.fromkeys(model_ids))
    result: dict[str, Any] = {
        **base_record,
        "status": overall_status,
        "duration_seconds": round(time.monotonic() - started, 3),
        "steps": step_records,
        "job_ids": dedup_jobs,
        "model_ids": dedup_models,
    }
    if error_message:
        result["error"] = error_message
    return result


async def wait_for_creo_ready(
    client: Client, *, budget: float = 180.0
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Wait via public MCP tools until Creo session is connected and query callback status."""
    deadline = time.monotonic() + budget
    while True:
        startup_reply = await client.call_tool("creo_startup_status", {})
        startup = _extract_payload(startup_reply)
        if getattr(startup_reply, "is_error", False) or not startup:
            raise RuntimeError(f"creo_startup_status failed: {startup}")
        state = startup.get("state")
        if state == "ready" and startup.get("connected") is True:
            break
        if state not in ACTIVE_STARTUP_STATES:
            raise RuntimeError(f"Creo startup failed or stopped: {startup}")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out waiting for Creo startup readiness: {startup}")
        await asyncio.sleep(1.0)

    session_reply = await client.call_tool("creo_session_status", {})
    session = _extract_payload(session_reply)
    if getattr(session_reply, "is_error", False) or session.get("connected") is not True:
        raise RuntimeError(f"Creo session is not connected: {session}")

    cb_reply = await client.call_tool("creo_callback_status", {})
    cb = _extract_payload(cb_reply)
    return startup, session, cb


def _callback_is_ready(cb_info: dict[str, Any] | None) -> bool | None:
    if not cb_info:
        return None
    if isinstance(cb_info.get("loft_admittable_now"), bool):
        return cb_info["loft_admittable_now"]
    readiness = cb_info.get("probe_readiness") or cb_info.get("readiness")
    if isinstance(readiness, str):
        return readiness in {"ready", "active", "verified"}
    return None


def _build_by_item(scenario_results: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    by_item: dict[str, dict[str, Any]] = {}
    for sc in scenario_results:
        status = sc["status"]
        for item_id in sc["covers"]:
            entry = by_item.setdefault(
                item_id,
                {"status": status, "scenarios": [], "job_ids": []},
            )
            entry["scenarios"].append({"id": sc["id"], "status": status})
            for jid in sc.get("job_ids") or []:
                if jid not in entry["job_ids"]:
                    entry["job_ids"].append(jid)
            if status in ("failed", "error"):
                entry["status"] = "failed"
            elif status == "passed" and entry["status"] == "skipped":
                entry["status"] = "passed"
    return dict(sorted(by_item.items()))


async def run_suite(
    scenarios: list[dict[str, Any]],
    *,
    repo_root: Path,
    python_exe: str,
    offline: bool = False,
    continue_on_error: bool = True,
    client_factory: Any = None,
) -> dict[str, Any]:
    """Execute *scenarios* grouped by ``tool_profile`` over public MCP stdio."""
    suite_started = time.monotonic()
    run_id = uuid.uuid4().hex[:6]
    commit, dirty = _git_metadata(repo_root)

    grouped: dict[str, list[dict[str, Any]]] = {}
    for profile in ("compact", "full"):
        items = [sc for sc in scenarios if sc["tool_profile"] == profile]
        if items:
            grouped[profile] = items

    server_info: dict[str, Any] = {}
    session_info: dict[str, Any] = {}
    callback_info: dict[str, Any] = {}
    all_results: list[dict[str, Any]] = []
    aborted = False

    for profile, items in grouped.items():
        if aborted:
            break
        if offline:
            server_args = [str(repo_root / "tools" / "test_mcp.py"), "--serve-offline"]
        else:
            server_args = ["-m", "creo_mechdog"]
        env = {**os.environ, "CREO_MCP_TOOL_PROFILE": profile}
        params = StdioServerParameters(
            command=python_exe,
            args=server_args,
            env=env,
            cwd=str(repo_root),
        )
        ctx_mgr = (
            client_factory(params, profile)
            if client_factory is not None
            else Client(params, read_timeout_seconds=120)
        )
        async with ctx_mgr as client:
            info_reply = await client.call_tool("creo_server_info", {})
            server_info = _extract_payload(info_reply)

            needs_creo = any(sc["requires_creo"] for sc in items)
            cb_ready: bool | None = None
            if needs_creo and not offline:
                _, session_info, callback_info = await wait_for_creo_ready(client)
                cb_ready = _callback_is_ready(callback_info)

            for sc in items:
                if sc["requires_creo"] and offline:
                    all_results.append(
                        {
                            "id": sc["id"],
                            "title": sc["title"],
                            "category": sc["category"],
                            "tool_profile": sc["tool_profile"],
                            "covers": list(sc["covers"]),
                            "requires_creo": True,
                            "requires_callback": bool(sc["requires_callback"]),
                            "status": "skipped",
                            "skip_reason": "offline_mode",
                            "duration_seconds": 0.0,
                            "steps": [],
                            "job_ids": [],
                            "model_ids": [],
                        }
                    )
                    continue

                res = await run_scenario(
                    client,
                    sc,
                    run_id=run_id,
                    callback_ready=cb_ready,
                )
                all_results.append(res)
                if not continue_on_error and res["status"] in ("failed", "error"):
                    aborted = True
                    break

    counts = {
        "total": len(all_results),
        "passed": sum(1 for r in all_results if r["status"] == "passed"),
        "failed": sum(1 for r in all_results if r["status"] == "failed"),
        "skipped": sum(1 for r in all_results if r["status"] == "skipped"),
        "error": sum(1 for r in all_results if r["status"] == "error"),
        "duration_seconds": round(time.monotonic() - suite_started, 3),
    }

    return {
        "evidence_class": EVIDENCE_CLASS,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "offline": offline,
        "git_commit": commit,
        "git_dirty": dirty,
        "server_info": server_info,
        "session_info": session_info,
        "callback_info": callback_info,
        "summary": counts,
        "by_item": _build_by_item(all_results),
        "scenarios": all_results,
    }


def render_markdown_report(report: dict[str, Any]) -> str:
    """Render a human-readable Markdown report from *report*."""
    s = report["summary"]
    srv = report.get("server_info") or {}
    ses = report.get("session_info") or {}
    lines = [
        "# Public-MCP Black-Box Regression Report (DEV-136)",
        "",
        f"- Evidence Class: `{report['evidence_class']}` (does not replace WorkBuddy manual black-box)",
        f"- Timestamp (UTC): `{report['timestamp_utc']}`",
        f"- Run ID: `{report['run_id']}` | Offline: `{report['offline']}`",
        f"- Git Commit: `{report.get('git_commit')}` | Dirty: `{report.get('git_dirty')}`",
        f"- Server Version: `{srv.get('version')}` | Creo Root: `{srv.get('creo_root')}`",
        f"- Creo Release Numeric: `{ses.get('release_numeric')}` | Connected: `{ses.get('connected')}`",
        "",
        "## Summary",
        "",
        (
            f"- Total: **{s['total']}** | Passed: **{s['passed']}** | "
            f"Failed: **{s['failed']}** | Error: **{s['error']}** | "
            f"Skipped: **{s['skipped']}** | Duration: **{s['duration_seconds']}s**"
        ),
        "",
        "## Scenarios",
        "",
        "| ID | Category | Profile | Status | Duration (s) | Covers | Jobs |",
        "| --- | --- | --- | --- | ---: | --- | --- |",
    ]
    for sc in report.get("scenarios") or []:
        covers = ", ".join(sc.get("covers") or [])
        jobs = ", ".join(sc.get("job_ids") or []) or "-"
        lines.append(
            f"| `{sc['id']}` | {sc['category']} | {sc['tool_profile']} | "
            f"**{sc['status']}** | {sc['duration_seconds']} | {covers} | `{jobs}` |"
        )

    failures = [sc for sc in report.get("scenarios") or [] if sc["status"] in ("failed", "error")]
    if failures:
        lines.extend(["", "## Failures & Errors", ""])
        for sc in failures:
            lines.append(f"### `{sc['id']}` ({sc['status']})")
            if sc.get("error"):
                lines.append(f"- Error: `{sc['error']}`")
            for step in sc.get("steps") or []:
                if not step.get("passed"):
                    lines.append(f"- Step `{step['id']}` (`{step['tool']}`):")
                    for a in step.get("assertions") or []:
                        if not a.get("passed"):
                            lines.append(f"  - `{a['path']}` ({a['op']}): {a['detail']}")
    lines.append("")
    return "\n".join(lines)


def write_reports(report: dict[str, Any], output_dir: Path) -> tuple[Path, Path]:
    """Persist timestamped and ``latest.{json,md}`` reports in *output_dir*."""
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    md_bytes = render_markdown_report(report).encode("utf-8")

    ts_json = output_dir / f"report_{stamp}.json"
    ts_md = output_dir / f"report_{stamp}.md"
    latest_json = output_dir / "latest.json"
    latest_md = output_dir / "latest.md"

    ts_json.write_bytes(json_bytes)
    ts_md.write_bytes(md_bytes)
    latest_json.write_bytes(json_bytes)
    latest_md.write_bytes(md_bytes)
    return latest_json, latest_md
