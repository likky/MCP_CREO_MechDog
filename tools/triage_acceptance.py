"""DEV-137: Read-only acceptance backlog triage tool.

Parses ``docs/BACKLOG.md`` sections ``已有修复但待验收`` and ``部分交付，剩余待验收``,
classifies each item's remaining gap into multi-label buckets, cross-references
the DEV-136 public-MCP black-box report (if present), and emits candidate lists
for maintainer review. Never modifies ``docs/BACKLOG.md``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BACKLOG = REPO_ROOT / "docs" / "BACKLOG.md"
DEFAULT_BLACKBOX_REPORT = REPO_ROOT / "build" / "blackbox" / "latest.json"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "build" / "triage"

TARGET_SECTIONS = ("已有修复但待验收", "部分交付，剩余待验收")

_SECTION_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
_ROW_RE = re.compile(
    r"^\|\s*\[?((?:BUG|FEAT|DEV)-\d+)\]?(?:\([^)]*\))?\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*(.*?)\s*(?:\|\s*)?$"
)

# Multi-label patterns applied after locating the trailing "剩：/待..." clause when present,
# or the full remaining-work column otherwise.
_REM_SPLIT_RE = re.compile(r"(?:^|[；;。]\s*)(?:剩|剩余|待)\s*[：:]\s*(.+)$")
_WORKBUDDY_RE = re.compile(r"(?:workbuddy|黑盒)", re.IGNORECASE)
_OTHER_CREO_RE = re.compile(
    r"(?:creo\s*(?:9|11|12(?:\.4)?|9/12|9/10|9/11|10/12)|双版本|其他版本|跨版本)",
    re.IGNORECASE,
)
_RELEASE_RE = re.compile(
    r"(?:待发版|随\s*v?0\.\d+|发版|远端复核|actions|ci\s*全绿|打包实跑|推送后|发布后)",
    re.IGNORECASE,
)
_EXTERNAL_RE = re.compile(
    r"(?:原模型|原件|原案|原负载|原报告|反馈方|外部|原\s*rev|原\s*plan|缺.*?(?:输入|模型|夹具)|"
    r"真实.*?(?:反馈|并发|模型|原件)|Arm2|原生栈)",
    re.IGNORECASE,
)
_DOCS_CONFIG_RE = re.compile(
    r"(?:文档门禁|调用端实读|旧客户端配置|文档.*?(?:复核|同步)|提示词|skill)",
    re.IGNORECASE,
)
_LIVE_RE = re.compile(
    r"(?:实机|回归|复测|复核|复验|负例|非轴对齐|子装配|保存重载|全链路|场景|验收|"
    r"实测|验证|抽检|待做|待接手|待查|开放|试跑|对照)",
    re.IGNORECASE,
)


def parse_acceptance_rows(backlog_text: str) -> list[dict[str, str]]:
    """Extract all rows from ``已有修复但待验收`` and ``部分交付，剩余待验收``."""
    matches = list(_SECTION_RE.finditer(backlog_text))
    rows: list[dict[str, str]] = []
    for idx, match in enumerate(matches):
        heading = match.group(1).strip()
        if heading not in TARGET_SECTIONS:
            continue
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(backlog_text)
        body = backlog_text[match.end() : end]
        for line in body.splitlines():
            m = _ROW_RE.match(line.strip())
            if not m:
                continue
            rows.append(
                {
                    "id": m.group(1).strip(),
                    "section": heading,
                    "priority": m.group(2).strip(),
                    "status": m.group(3).strip(),
                    "target_version": m.group(4).strip(),
                    "remaining_text": m.group(5).strip(),
                }
            )
    return rows


def extract_gap_clause(remaining_text: str) -> str:
    """Return the trailing remaining-work clause if present, else the full text."""
    m = _REM_SPLIT_RE.search(remaining_text)
    if m:
        return m.group(1).strip()
    return remaining_text.strip()


def classify_gap(remaining_text: str) -> list[str]:
    """Classify *remaining_text* into one or more normalized gap buckets."""
    clause = extract_gap_clause(remaining_text)
    buckets: list[str] = []
    if _WORKBUDDY_RE.search(clause):
        buckets.append("workbuddy_blackbox")
    if _OTHER_CREO_RE.search(clause):
        buckets.append("other_creo_versions")
    if _RELEASE_RE.search(clause):
        buckets.append("release_pending")
    if _EXTERNAL_RE.search(clause):
        buckets.append("external_input")
    if _DOCS_CONFIG_RE.search(clause):
        buckets.append("docs_or_config_only")
    if not buckets and _LIVE_RE.search(clause):
        buckets.append("live_pending")
    elif buckets and any(
        kw in clause for kw in ("360", "负例", "子装配", "实机回归", "全链路", "更多实机", "独立")
    ):
        # Also flag additional live scenarios if explicitly named alongside blackbox/versions.
        if "live_pending" not in buckets:
            buckets.append("live_pending")
    if not buckets:
        buckets.append("other")
    return buckets


def triage_backlog(
    backlog_text: str,
    *,
    blackbox_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Analyze acceptance rows against optional DEV-136 *blackbox_report*."""
    rows = parse_acceptance_rows(backlog_text)
    by_item = (blackbox_report or {}).get("by_item") or {}

    bucket_counts: Counter[str] = Counter()
    section_counts: Counter[str] = Counter()
    entries: list[dict[str, Any]] = []

    rule1_candidates: list[dict[str, Any]] = []
    rule1b_candidates: list[dict[str, Any]] = []
    rule2_candidates: list[dict[str, Any]] = []
    rule3_candidates: list[dict[str, Any]] = []

    for row in rows:
        item_id = row["id"]
        section_counts[row["section"]] += 1
        buckets = classify_gap(row["remaining_text"])
        for b in buckets:
            bucket_counts[b] += 1

        bb_entry = by_item.get(item_id)
        bb_status = bb_entry.get("status") if isinstance(bb_entry, dict) else "uncovered"
        bb_scenarios = (
            [s["id"] for s in bb_entry.get("scenarios", []) if isinstance(s, dict)]
            if isinstance(bb_entry, dict)
            else []
        )

        entry = {
            **row,
            "gap_clause": extract_gap_clause(row["remaining_text"]),
            "buckets": buckets,
            "blackbox_status": bb_status,
            "blackbox_scenarios": bb_scenarios,
        }
        entries.append(entry)

        bucket_set = set(buckets)
        if bucket_set == {"workbuddy_blackbox"} and bb_status == "passed":
            rule1_candidates.append(entry)
        elif bucket_set == {"workbuddy_blackbox", "other_creo_versions"} and bb_status == "passed":
            rule1b_candidates.append(entry)
        if bucket_set == {"other_creo_versions"}:
            rule2_candidates.append(entry)
        if bucket_set == {"release_pending"}:
            rule3_candidates.append(entry)

    covered_total = sum(1 for e in entries if e["blackbox_status"] != "uncovered")
    covered_passed = sum(1 for e in entries if e["blackbox_status"] == "passed")

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_pending_acceptance": len(entries),
        "by_section": dict(section_counts),
        "bucket_counts": dict(sorted(bucket_counts.items())),
        "blackbox_coverage": {
            "report_present": blackbox_report is not None,
            "covered_items": covered_total,
            "passed_items": covered_passed,
        },
        "candidates": {
            "rule1_workbuddy_only_blackbox_passed": rule1_candidates,
            "rule1b_workbuddy_and_other_creo_blackbox_passed": rule1b_candidates,
            "rule2_other_creo_only": rule2_candidates,
            "rule3_release_only": rule3_candidates,
        },
        "items": entries,
    }


def render_triage_markdown(report: dict[str, Any]) -> str:
    """Render Markdown summary for human review."""
    lines = [
        "# Acceptance Backlog Triage Report (DEV-137)",
        "",
        f"- Generated (UTC): `{report['generated_at_utc']}`",
        f"- Total Pending Acceptance: **{report['total_pending_acceptance']}**",
        (
            f"- Sections: `已有修复但待验收` = **{report['by_section'].get('已有修复但待验收', 0)}**, "
            f"`部分交付，剩余待验收` = **{report['by_section'].get('部分交付，剩余待验收', 0)}**"
        ),
        (
            f"- DEV-136 Black-Box Coverage: report_present=`{report['blackbox_coverage']['report_present']}`, "
            f"covered=**{report['blackbox_coverage']['covered_items']}**, "
            f"passed=**{report['blackbox_coverage']['passed_items']}**"
        ),
        "",
        "## Gap Buckets (Multi-label)",
        "",
        "| Bucket | Count |",
        "| --- | ---: |",
    ]
    for bucket, count in report["bucket_counts"].items():
        lines.append(f"| `{bucket}` | {count} |")

    cands = report["candidates"]
    sections = [
        (
            "Rule 1 Candidates: Only `workbuddy_blackbox` Left & DEV-136 Passed",
            cands["rule1_workbuddy_only_blackbox_passed"],
        ),
        (
            "Rule 1b Candidates: `workbuddy_blackbox` + `other_creo_versions` & DEV-136 Passed",
            cands["rule1b_workbuddy_and_other_creo_blackbox_passed"],
        ),
        (
            "Rule 2 Candidates: Only `other_creo_versions` Left",
            cands["rule2_other_creo_only"],
        ),
        (
            "Rule 3 Candidates: Only `release_pending` Left",
            cands["rule3_release_only"],
        ),
    ]
    for title, items in sections:
        lines.extend(["", f"## {title} ({len(items)})", ""])
        if not items:
            lines.append("- None")
            continue
        lines.append("| ID | Section | Target | Black-Box Scenarios | Gap Clause |")
        lines.append("| --- | --- | --- | --- | --- |")
        for item in items:
            sc = ", ".join(item["blackbox_scenarios"]) or "-"
            clause = item["gap_clause"].replace("|", "\\|")
            lines.append(
                f"| `{item['id']}` | {item['section']} | {item['target_version']} | "
                f"`{sc}` | {clause} |"
            )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backlog", type=Path, default=DEFAULT_BACKLOG)
    parser.add_argument("--blackbox-report", type=Path, default=DEFAULT_BLACKBOX_REPORT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args(argv)

    backlog_text = args.backlog.read_text(encoding="utf-8")
    bb_report: dict[str, Any] | None = None
    if args.blackbox_report and args.blackbox_report.is_file():
        bb_report = json.loads(args.blackbox_report.read_text(encoding="utf-8"))

    report = triage_backlog(backlog_text, blackbox_report=bb_report)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "acceptance_triage.json"
    md_path = args.output_dir / "acceptance_triage.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_triage_markdown(report), encoding="utf-8")

    summary = {
        "total_pending_acceptance": report["total_pending_acceptance"],
        "by_section": report["by_section"],
        "bucket_counts": report["bucket_counts"],
        "blackbox_coverage": report["blackbox_coverage"],
        "candidate_counts": {k: len(v) for k, v in report["candidates"].items()},
        "json_path": str(json_path),
        "md_path": str(md_path),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
