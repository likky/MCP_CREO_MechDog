"""Unit tests for creo_capabilities(keyword=...) & hidden-tool routing (FEAT-175)."""

from __future__ import annotations

import asyncio
import os
import unittest
from unittest import mock

from creo_mechdog import server
from creo_mechdog.model_queries import RESPONSE_BUDGET, serialized_size


class CapabilitiesKeywordTests(unittest.TestCase):
    def _query(self, **kwargs):
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            return asyncio.run(server.creo_capabilities(**kwargs))

    def test_keyword_flange_routes_sheetmetal_ops_and_tools(self) -> None:
        resp = self._query(keyword="flange")
        self.assertEqual(resp["keyword"], "flange")
        self.assertEqual(resp["tool_profile"], "compact")
        self.assertIn("sheetmetal_flange", resp["matching_operations"])
        self.assertIn("sheetmetal_base_flange", resp["matching_operations"])
        op = resp["matching_operations"]["sheetmetal_flange"]
        self.assertEqual(op["category"], "sheetmetal")
        self.assertIsInstance(op["required_fields"], list)

        tools = {item["tool"]: item for item in resp["matching_tools"]}
        self.assertIn("creo_sheetmetal_flange", tools)
        self.assertFalse(tools["creo_sheetmetal_flange"]["exposed_in_compact"])
        self.assertEqual(
            tools["creo_sheetmetal_flange"]["route"],
            {"kind": "plan_op", "tool": "creo_execute_plan", "op": "sheetmetal_flange"},
        )

    def test_keyword_drawing_routes_drawing_ops_and_new_drawing(self) -> None:
        resp = self._query(keyword="drawing")
        for expected_op in ("drawing_model", "drawing_sheet", "drawing_view"):
            self.assertIn(expected_op, resp["matching_operations"])
        tools = {item["tool"]: item for item in resp["matching_tools"]}
        self.assertIn("creo_new_drawing", tools)
        self.assertEqual(tools["creo_new_drawing"]["route"]["kind"], "compact_tool")
        self.assertEqual(tools["creo_new_drawing"]["route"]["tool"], "creo_execute_plan")

    def test_keyword_airfoil_and_boundary(self) -> None:
        airfoil = self._query(keyword="airfoil")
        self.assertIn("airfoil_sketch", airfoil["matching_operations"])
        self.assertIn("update_airfoil", airfoil["matching_operations"])
        airfoil_tools = {item["tool"]: item for item in airfoil["matching_tools"]}
        self.assertEqual(
            airfoil_tools["creo_new_airfoil_blade"]["route"]["tool"],
            "creo_new_loft_part",
        )

        boundary = self._query(keyword="boundary")
        self.assertIn("surface_boundary_fill", boundary["matching_operations"])
        recipe_topics = {r["topic"] for r in boundary["recipes"]}
        self.assertIn("boundary_blend", recipe_topics)

    def test_keyword_adopt_reports_requires_full_profile(self) -> None:
        resp = self._query(keyword="adopt")
        tools = {item["tool"]: item for item in resp["matching_tools"]}
        self.assertIn("creo_adopt_file", tools)
        self.assertIn("creo_adopt_current_model", tools)
        route = tools["creo_adopt_file"]["route"]
        self.assertEqual(route["kind"], "requires_full_profile")
        self.assertEqual(route["requires_tool_profile"], "full")

    def test_category_plus_keyword_intersects_results(self) -> None:
        broad = self._query(category="sheetmetal")
        narrow = self._query(category="sheetmetal", keyword="flange")
        self.assertGreater(broad["matching_operation_count"], narrow["matching_operation_count"])
        self.assertGreater(narrow["matching_operation_count"], 0)
        for op_name in narrow["matching_operations"]:
            self.assertIn(op_name, broad["matching_operations"])

    def test_unknown_keyword_returns_suggestions(self) -> None:
        resp = self._query(keyword="extrudx")
        self.assertEqual(resp["matching_operation_count"], 0)
        self.assertEqual(resp["matching_tool_count"], 0)
        self.assertIn("suggestions", resp)
        self.assertIn("extrude", resp["suggestions"])

        none_resp = self._query(keyword="zzzznonexistent")
        self.assertEqual(none_resp["matching_operation_count"], 0)
        self.assertEqual(none_resp["suggestions"], [])

    def test_broad_keyword_stays_within_32k_budget_and_is_deterministic(self) -> None:
        first = self._query(keyword="a")
        second = self._query(keyword="a")
        self.assertEqual(first, second)
        self.assertLessEqual(serialized_size(first), RESPONSE_BUDGET)
        surface = self._query(keyword="surface")
        self.assertLessEqual(serialized_size(surface), RESPONSE_BUDGET)


if __name__ == "__main__":
    unittest.main()
