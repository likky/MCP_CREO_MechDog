"""Offline unit tests for DEV-137 read-only acceptance triage tool."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from creo_mechdog.backlog_counts import summarize  # noqa: E402
from tools.triage_acceptance import (  # noqa: E402
    classify_gap,
    extract_gap_clause,
    parse_acceptance_rows,
    render_triage_markdown,
    triage_backlog,
)

SAMPLE_BACKLOG = """\
## 仍需修复

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [BUG-017](work-items/BUG-017.md) | P1 | 仍需修复 | 未排期 | 其他区不该被算入。 |

## 已有修复但待验收

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [BUG-306](work-items/BUG-306.md) | P1 | 已有修复但待验收 | 0.87.0 | 游标修复已过；剩：WorkBuddy 黑盒。 |
| [BUG-298](work-items/BUG-298.md) | P0 | 已有修复但待验收 | 0.82.0 | 实机已过；剩：Creo 9/12.4、WorkBuddy 黑盒。 |
| [BUG-290](work-items/BUG-290.md) | P1 | 已有修复但待验收 | 0.78.0 | 修复白名单；待发版与远端复核。 |
| [BUG-101](work-items/BUG-101.md) | P2 | 已有修复但待验收 | 0.50.0 | 已在 Creo 10 验收；剩 Creo 9/12.4 复验。 |

## 部分交付，剩余待验收

| ID / 工作卡 | 优先级 | 当前状态 | 目标版本 | 简短剩余工作 / 依赖 |
| --- | --- | --- | --- | --- |
| [DEV-091](work-items/DEV-091.md) | P1 | 部分交付，剩余待验收 | 未排期 | 缺外部 Arm2 原模型与输入。 |
"""


class TestAcceptanceTriage(unittest.TestCase):
    def test_parse_rows_only_target_sections(self) -> None:
        rows = parse_acceptance_rows(SAMPLE_BACKLOG)
        self.assertEqual(
            [r["id"] for r in rows], ["BUG-306", "BUG-298", "BUG-290", "BUG-101", "DEV-091"]
        )

    def test_extract_clause_and_classify(self) -> None:
        self.assertEqual(extract_gap_clause("游标已修；剩：WorkBuddy 黑盒。"), "WorkBuddy 黑盒。")
        self.assertEqual(classify_gap("游标已修；剩：WorkBuddy 黑盒。"), ["workbuddy_blackbox"])
        self.assertEqual(
            classify_gap("实机已过；剩：Creo 9/12.4、WorkBuddy 黑盒。"),
            ["workbuddy_blackbox", "other_creo_versions"],
        )
        self.assertEqual(classify_gap("修复白名单；待发版与远端复核。"), ["release_pending"])
        self.assertEqual(classify_gap("缺外部 Arm2 原模型与输入。"), ["external_input"])

    def test_triage_cross_reference_and_candidates(self) -> None:
        bb_report = {
            "by_item": {
                "BUG-306": {"status": "passed", "scenarios": [{"id": "s22", "status": "passed"}]},
                "BUG-298": {"status": "passed", "scenarios": [{"id": "s21", "status": "passed"}]},
            }
        }
        report = triage_backlog(SAMPLE_BACKLOG, blackbox_report=bb_report)
        self.assertEqual(report["total_pending_acceptance"], 5)
        self.assertEqual(report["blackbox_coverage"]["passed_items"], 2)
        cands = report["candidates"]
        self.assertEqual(
            [x["id"] for x in cands["rule1_workbuddy_only_blackbox_passed"]], ["BUG-306"]
        )
        self.assertEqual(
            [x["id"] for x in cands["rule1b_workbuddy_and_other_creo_blackbox_passed"]],
            ["BUG-298"],
        )
        self.assertEqual([x["id"] for x in cands["rule2_other_creo_only"]], ["BUG-101"])
        self.assertEqual([x["id"] for x in cands["rule3_release_only"]], ["BUG-290"])
        md = render_triage_markdown(report)
        self.assertIn("BUG-306", md)
        self.assertIn("Rule 1 Candidates", md)

    def test_real_backlog_counts_match_backlog_counts_tool(self) -> None:
        backlog_text = (REPO_ROOT / "docs" / "BACKLOG.md").read_text(encoding="utf-8")
        counts = summarize(backlog_text)
        expected = (
            counts["actual_categories"]["已有修复但待验收"]
            + counts["actual_categories"]["部分交付，剩余待验收"]
        )
        report = triage_backlog(backlog_text)
        self.assertEqual(report["total_pending_acceptance"], expected)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
