"""FEAT-137: creo_capabilities paging accepts both opaque cursors and 'offset:limit'."""

from __future__ import annotations

import unittest

from creo_mechdog import capability_pages as pages
from creo_mechdog.model_queries import decode_cursor, encode_cursor

PAYLOAD = {
    "name": "MCP_CREO_MechDog",
    "version": "0.4.2",
    "unit": "mm",
    "support_status": {"disk_open": {"status": "supported"}},
    "operations": ["sketch", "extrude"],
    "tools": [{"name": f"tool_{index}", "description": "d" * 40} for index in range(7)],
    "families": {f"family_{index}": {"enabled": True, "tool": f"t{index}"} for index in range(5)},
    "references": {"by_tool": {"a": 1}},
    "seed_library": {"seeds": ["two_smooth"]},
    "verified_evidence": {"historical_features": {"big": "x" * 100}},
    "runtime": {"code_root": "fixture"},
}


class CapabilitiesOffsetLimitPagingTests(unittest.TestCase):
    def setUp(self):
        pages.reset_snapshot()
        self.addCleanup(pages.reset_snapshot)

    def _response(self, **kwargs):
        return pages.capabilities_response(lambda: dict(PAYLOAD), **kwargs)

    def test_offset_limit_returns_requested_slice_and_follows_up_with_cursor(self):
        first = self._response(detail="full", section="tools", cursor="2:3")
        self.assertEqual(first["detail"], "full")
        self.assertEqual(first["section"], "tools")
        self.assertEqual(first["offset"], 2)
        self.assertEqual(first["returned"], 3)
        self.assertEqual(first["total"], 7)
        self.assertFalse(first["complete"])
        self.assertEqual([entry["key"] for entry in first["entries"]], ["2", "3", "4"])
        self.assertEqual(
            [entry["value"]["name"] for entry in first["entries"]],
            ["tool_2", "tool_3", "tool_4"],
        )
        self.assertIsInstance(first["next_cursor"], str)
        self.assertEqual(decode_cursor(first["next_cursor"])["offset"], 5)

        second = self._response(
            detail="full", section="tools", limit=10, cursor=first["next_cursor"]
        )
        self.assertEqual(second["offset"], 5)
        self.assertEqual([entry["key"] for entry in second["entries"]], ["5", "6"])
        self.assertTrue(second["complete"])
        self.assertNotIn("next_cursor", second)

    def test_offset_limit_from_cursor_sets_page_size_over_limit_argument(self):
        page = self._response(detail="full", section="tools", limit=50, cursor="1:2")
        self.assertEqual(page["offset"], 1)
        self.assertEqual(page["returned"], 2)
        self.assertEqual(
            [entry["value"]["name"] for entry in page["entries"]], ["tool_1", "tool_2"]
        )

    def test_offset_limit_can_read_tail_without_next_cursor(self):
        page = self._response(detail="full", section="families", cursor="3:10")
        self.assertEqual(page["offset"], 3)
        self.assertEqual([entry["key"] for entry in page["entries"]], ["family_3", "family_4"])
        self.assertEqual(page["returned"], 2)
        self.assertTrue(page["complete"])
        self.assertNotIn("next_cursor", page)

    def test_offset_limit_tolerates_surrounding_whitespace(self):
        page = self._response(detail="full", section="tools", cursor=" 3:2 ")
        self.assertEqual(page["offset"], 3)
        self.assertEqual(
            [entry["value"]["name"] for entry in page["entries"]], ["tool_3", "tool_4"]
        )

    def test_offset_limit_out_of_range_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "out of range"):
            self._response(detail="full", section="tools", cursor="8:5")
        with self.assertRaisesRegex(ValueError, "out of range"):
            self._response(detail="full", section="overview", cursor="99:1")

    def test_malformed_offset_limit_is_rejected_with_clear_message(self):
        malformed = (
            "-1:5",
            "1:-5",
            "1:",
            ":5",
            "1:5:2",
            "a:5",
            "1.5:2",
            "1 : 2",
            "tools",
        )
        for cursor in malformed:
            with self.subTest(cursor=cursor):
                with self.assertRaises(ValueError) as context:
                    self._response(detail="full", section="tools", cursor=cursor)
                self.assertIn("offset:limit", str(context.exception))

    def test_offset_limit_page_size_bounds_match_limit_contract(self):
        for cursor in ("0:0", "0:201", "2:999"):
            with self.subTest(cursor=cursor):
                with self.assertRaisesRegex(ValueError, "1-200"):
                    self._response(detail="full", section="tools", cursor=cursor)

    def test_existing_cursor_contract_is_unchanged(self):
        first = self._response(detail="full", section="tools", limit=2)
        self.assertEqual(first["offset"], 0)
        self.assertEqual([entry["key"] for entry in first["entries"]], ["0", "1"])
        cursor = first["next_cursor"]
        self.assertEqual(decode_cursor(cursor)["offset"], 2)

        second = self._response(detail="full", section="tools", limit=2, cursor=cursor)
        self.assertEqual(second["offset"], 2)
        self.assertEqual([entry["key"] for entry in second["entries"]], ["2", "3"])

        with self.assertRaisesRegex(ValueError, "invalid or the snapshot changed"):
            self._response(detail="full", section="families", limit=2, cursor=cursor)

        wrong = decode_cursor(cursor)
        wrong["kind"] = "session_models"
        with self.assertRaisesRegex(ValueError, "invalid or the snapshot changed"):
            self._response(detail="full", section="tools", limit=2, cursor=encode_cursor(wrong))

    def test_non_cursor_and_non_string_cursors_are_rejected(self):
        with self.assertRaises(ValueError):
            self._response(detail="full", section="tools", cursor="garbage")
        with self.assertRaisesRegex(ValueError, "Invalid capabilities cursor"):
            self._response(detail="full", section="tools", cursor=123)  # type: ignore[arg-type]

    def test_stale_snapshot_cursor_rejected_while_offset_limit_remains_explicit(self):
        first = self._response(detail="full", section="tools", limit=2)
        cursor = first["next_cursor"]
        pages.reset_snapshot()
        altered = {**PAYLOAD, "version": "0.5.1"}
        pages.capabilities_response(lambda: altered)
        with self.assertRaisesRegex(ValueError, "invalid or the snapshot changed"):
            pages.capabilities_response(
                lambda: altered, detail="full", section="tools", limit=2, cursor=cursor
            )
        explicit = pages.capabilities_response(
            lambda: altered, detail="full", section="tools", cursor="1:2"
        )
        self.assertEqual(
            [entry["value"]["name"] for entry in explicit["entries"]], ["tool_1", "tool_2"]
        )

    def test_compact_still_rejects_offset_limit_cursor(self):
        for kwargs in ({"cursor": "0:5"}, {"cursor": "0:5", "section": "tools"}):
            with self.subTest(kwargs=kwargs):
                with self.assertRaisesRegex(ValueError, "detail=full"):
                    self._response(**kwargs)

    def test_limit_argument_bounds_still_enforced_with_offset_limit_cursor(self):
        for limit in (0, 201, True, "5"):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    self._response(detail="full", section="tools", limit=limit, cursor="0:5")


if __name__ == "__main__":
    unittest.main()
