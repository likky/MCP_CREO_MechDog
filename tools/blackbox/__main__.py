"""CLI entry point for the DEV-136 public-MCP black-box regression runner."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.blackbox.runner import run_suite, write_reports  # noqa: E402
from tools.blackbox.schema import (  # noqa: E402
    SCENARIOS_DIR,
    load_backlog_ids,
    load_scenarios,
    validate_scenarios,
)


def _select_scenarios(
    scenarios: list[dict[str, Any]],
    *,
    ids: list[str] | None,
    category: str | None,
    protocol_only: bool,
) -> list[dict[str, Any]]:
    selected = list(scenarios)
    if ids:
        wanted = set(ids)
        selected = [sc for sc in selected if sc["id"] in wanted]
        missing = sorted(wanted - {sc["id"] for sc in selected})
        if missing:
            raise ValueError(f"Unknown scenario id(s): {', '.join(missing)}")
    if category:
        selected = [sc for sc in selected if sc["category"] == category]
    if protocol_only:
        selected = [sc for sc in selected if not sc["requires_creo"]]
    return selected


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenarios-dir",
        type=Path,
        default=SCENARIOS_DIR,
        help="Directory containing scenario JSON files.",
    )
    parser.add_argument("--validate-only", action="store_true", help="Validate scenarios and exit.")
    parser.add_argument("--list", action="store_true", help="List available scenarios and exit.")
    parser.add_argument("--all", action="store_true", help="Run all scenarios.")
    parser.add_argument("--id", nargs="+", dest="ids", help="Run specific scenario id(s).")
    parser.add_argument("--category", help="Filter scenarios by category.")
    parser.add_argument(
        "--protocol-only",
        action="store_true",
        help="Run only scenarios with requires_creo=false.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Use offline MCP stdio fixture (skips requires_creo=true scenarios).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT / "build" / "blackbox",
        help="Directory where JSON and Markdown reports are written.",
    )
    parser.add_argument(
        "--stop-on-failure",
        action="store_true",
        help="Abort immediately after the first failed or errored scenario.",
    )
    args = parser.parse_args(argv)

    scenarios = load_scenarios(args.scenarios_dir)
    backlog_ids = load_backlog_ids(REPO_ROOT)
    errors = validate_scenarios(scenarios, backlog_ids=backlog_ids)

    if args.validate_only:
        print(
            json.dumps(
                {
                    "scenario_count": len(scenarios),
                    "valid": not errors,
                    "errors": errors,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if not errors else 1

    if errors:
        print(json.dumps({"valid": False, "errors": errors}, ensure_ascii=False, indent=2))
        return 1

    if args.list:
        listing = [
            {
                "id": sc["id"],
                "category": sc["category"],
                "tool_profile": sc["tool_profile"],
                "requires_creo": sc["requires_creo"],
                "covers": sc["covers"],
            }
            for sc in scenarios
        ]
        print(json.dumps(listing, ensure_ascii=False, indent=2))
        return 0

    if not (args.all or args.ids or args.category or args.protocol_only):
        parser.error("Specify --validate-only, --list, --all, --id, --category, or --protocol-only")

    selected = _select_scenarios(
        scenarios,
        ids=args.ids,
        category=args.category,
        protocol_only=args.protocol_only,
    )
    if not selected:
        print(json.dumps({"error": "No scenarios matched selection"}, ensure_ascii=False))
        return 1

    report = asyncio.run(
        run_suite(
            selected,
            repo_root=REPO_ROOT,
            python_exe=sys.executable,
            offline=args.offline,
            continue_on_error=not args.stop_on_failure,
        )
    )
    latest_json, latest_md = write_reports(report, args.output_dir)
    summary = {
        "evidence_class": report["evidence_class"],
        "run_id": report["run_id"],
        "summary": report["summary"],
        "latest_json": str(latest_json),
        "latest_md": str(latest_md),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    s = report["summary"]
    return 0 if (s["failed"] == 0 and s["error"] == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
