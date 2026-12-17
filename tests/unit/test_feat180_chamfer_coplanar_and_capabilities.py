"""FEAT-180 capabilities half: keyword queries surface boundary highlights and
one-line field descriptions (the coplanar chamfer half is native and is verified
by the Creo 10 live acceptance).

Repro (2026-12-17 gripper feedback): ``creo_capabilities(keyword="chamfer")``
never showed the FEAT-177 per-set ``reference_surface`` rules or the D1/D2 face
direction, so callers could only reverse-engineer them from measured centroids.
"""

from __future__ import annotations

import asyncio
import os
import unittest
from unittest import mock

from creo_mechdog import server
from creo_mechdog.model_queries import RESPONSE_BUDGET, serialized_size
from creo_mechdog.server_parts.tools_server import _enforce_capabilities_query_budget


class CapabilitiesHighlightTests(unittest.TestCase):
    def _query(self, **kwargs):
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            return asyncio.run(server.creo_capabilities(**kwargs))

    def test_chamfer_query_shows_direction_and_reference_surface_highlights(self) -> None:
        resp = self._query(keyword="chamfer")
        highlights = resp["matching_boundary_highlights"]
        ids = {item["id"] for item in highlights}
        self.assertIn("chamfer_d1_d2_direction", ids)
        chamfer = next(item for item in highlights if item["id"] == "chamfer_d1_d2_direction")
        self.assertIn("FEAT-177", chamfer["effect"])
        self.assertIn("FEAT-180", chamfer["effect"])
        self.assertIn("adjacent faces", chamfer["effect"])
        self.assertNotIn("long_poll_limit", ids)
        self.assertEqual(resp["matching_boundary_highlight_count"], len(highlights))

    def test_matching_fields_carry_one_line_descriptions(self) -> None:
        resp = self._query(keyword="chamfer")
        fields = resp["matching_operations"]["chamfer"]["fields"]
        self.assertIn("description", fields["propagate"])
        self.assertNotIn("\n", fields["propagate"]["description"])
        self.assertLessEqual(len(fields["propagate"]["description"]), 140)

    def test_bare_query_has_no_boundary_highlights(self) -> None:
        resp = self._query()
        self.assertNotIn("matching_boundary_highlights", resp)

    def test_broad_query_stays_within_budget_and_is_deterministic(self) -> None:
        first = self._query(keyword="a")
        second = self._query(keyword="a")
        self.assertEqual(first, second)
        self.assertLessEqual(serialized_size(first), RESPONSE_BUDGET)
        surface = self._query(keyword="surface")
        self.assertLessEqual(serialized_size(surface), RESPONSE_BUDGET)

    def test_category_solid_keeps_operation_fields_and_recipes_within_budget(self) -> None:
        resp = self._query(category="solid")
        self.assertLessEqual(serialized_size(resp), RESPONSE_BUDGET)
        self.assertIn("sections", resp["matching_operations"]["loft"]["fields"])
        self.assertGreater(len(resp["recipes"]), 0)
        self.assertIn("topic", resp["recipes"][0])


class CapabilitiesBudgetLadderTests(unittest.TestCase):
    def _op_entry(self, name: str, field_payload: dict) -> dict:
        return {"op": name, "required_fields": [], "fields": field_payload}

    def test_field_descriptions_are_dropped_before_fields_and_highlights(self) -> None:
        fields = {
            f"f{i}": {
                "required": False,
                "type": "float | None",
                "description": "d" * 180,
            }
            for i in range(220)
        }
        result = {
            "matching_operations": {"chamfer": self._op_entry("chamfer", fields)},
            "matching_boundary_highlights": [{"id": "chamfer_d1_d2_direction", "effect": "e"}],
        }
        self.assertGreater(serialized_size(result), RESPONSE_BUDGET)
        trimmed = _enforce_capabilities_query_budget(result)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        kept = trimmed["matching_operations"]["chamfer"]["fields"]
        self.assertTrue(kept)
        self.assertNotIn("description", kept["f0"])
        self.assertIn("matching_boundary_highlights", trimmed)

    def test_highlights_are_capped_before_fields_are_dropped(self) -> None:
        fields = {f"f{i}": {"required": False, "type": "float | None"} for i in range(300)}
        highlights = [{"id": f"h{i}", "effect": "x" * 1000} for i in range(16)]
        result = {
            "matching_operations": {"chamfer": self._op_entry("chamfer", fields)},
            "matching_boundary_highlights": highlights,
        }
        self.assertGreater(serialized_size(result), RESPONSE_BUDGET)
        self.assertLessEqual(serialized_size(fields), RESPONSE_BUDGET)
        trimmed = _enforce_capabilities_query_budget(result)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        self.assertIn("fields", trimmed["matching_operations"]["chamfer"])
        self.assertTrue(trimmed["matching_boundary_highlights_truncated"])
        self.assertGreater(len(trimmed["matching_boundary_highlights"]), 0)

    def test_fields_are_dropped_when_the_syntax_itself_exceeds_budget(self) -> None:
        fields = {f"f{i}": {"required": False, "type": str(i) * 400} for i in range(140)}
        result = {
            "matching_operations": {"chamfer": self._op_entry("chamfer", fields)},
            "matching_boundary_highlights": [{"id": "h0", "effect": "x"}],
        }
        trimmed = _enforce_capabilities_query_budget(result)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        self.assertNotIn("fields", trimmed["matching_operations"]["chamfer"])

    def test_highlights_are_capped_within_budget_when_they_alone_overflow(self) -> None:
        highlights = [{"id": f"h{i}", "effect": "x" * 900} for i in range(60)]
        result = {"matching_boundary_highlights": highlights}
        trimmed = _enforce_capabilities_query_budget(result)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        self.assertTrue(trimmed["matching_boundary_highlights_truncated"])
        self.assertGreater(len(trimmed["matching_boundary_highlights"]), 0)
        self.assertLess(len(trimmed["matching_boundary_highlights"]), 60)

    def test_recipes_and_family_scope_are_slimmed_before_operation_fields(self) -> None:
        # Sized so Stage 1 (recipe slimming + scope->220 chars) and Stage 1.5 still leave
        # the payload slightly above 32 KiB until Stage 1.75 drops family ``scope``.
        fields = {f"f{i}": {"required": False, "type": "float | None"} for i in range(335)}
        orig_recipe = {
            "topic": "shaft_step_and_keyway",
            "title": "Shaft Step & Keyway",
            "summary": "s" * 2000,
            "applies_to_tools": ["creo_execute_plan", "creo_revolve"],
            "resource_uri": "creo://recipes/shaft_step_and_keyway",
        }
        result = {
            "matching_families": {
                f"fam_{i}": {
                    "enabled": True,
                    "tool": "creo_execute_plan",
                    "scope": "w" * 2000,
                    "operations": ["extrude"],
                }
                for i in range(8)
            },
            "matching_operations": {"extrude": self._op_entry("extrude", fields)},
            "recipes": [orig_recipe, dict(orig_recipe, topic="flange_and_bolt_hole_pattern")],
        }
        self.assertGreater(serialized_size(result), RESPONSE_BUDGET)
        trimmed = _enforce_capabilities_query_budget(result)
        self.assertLessEqual(serialized_size(trimmed), RESPONSE_BUDGET)
        self.assertIn("fields", trimmed["matching_operations"]["extrude"])
        self.assertNotIn("scope", trimmed["matching_families"]["fam_0"])
        self.assertEqual(
            set(trimmed["recipes"][0].keys()),
            {"topic", "title", "resource_uri"},
        )
        # Ensure cached recipe dict from recipe_loader is not mutated in place.
        self.assertIn("summary", orig_recipe)
        self.assertIn("applies_to_tools", orig_recipe)


if __name__ == "__main__":
    unittest.main()
