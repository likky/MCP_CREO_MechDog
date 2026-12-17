"""Offline tests for the v0.89 parts-family recipes and creo_get_recipe contract."""

from __future__ import annotations

import asyncio
import json
import sys
import unittest
from pathlib import Path

from creo_mechdog import recipe_loader, schema, server

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import package as pkg_tool  # noqa: E402

NEW_TOPICS = {
    "shaft_step_and_keyway": {"datum_axis", "sketch", "revolve", "extrude", "chamfer"},
    "flange_and_bolt_hole_pattern": {"sketch", "extrude", "datum_axis", "axis_pattern"},
    "thin_wall_housing": {"sketch", "extrude", "shell", "round"},
    "sheetmetal_bent_bracket": {"sheetmetal_planar_wall", "sheetmetal_flange"},
    "assembly_and_interference": {"assemble_component"},
}


def _recipe_json_blocks(content: str) -> list[object]:
    blocks = []
    for segment in content.split("```json")[1:]:
        body = segment.split("```", 1)[0]
        blocks.append(json.loads(body))
    return blocks


class RecipeRegistryTests(unittest.TestCase):
    def test_list_recipes_includes_new_family_topics(self) -> None:
        listing = recipe_loader.list_recipes()
        self.assertEqual(listing["recipe_count"], len(listing["recipes"]))
        by_topic = {item["topic"]: item for item in listing["recipes"]}
        self.assertGreaterEqual(listing["recipe_count"], 11)
        for topic in NEW_TOPICS:
            self.assertIn(topic, by_topic)
            entry = by_topic[topic]
            self.assertTrue(entry["title"].strip())
            self.assertTrue(entry["summary"].strip())
            self.assertTrue(entry["applies_to_tools"])
            self.assertEqual(entry["resource_uri"], f"creo://recipes/{topic}")
        self.assertIn("creo_execute_plan", by_topic["shaft_step_and_keyway"]["applies_to_tools"])
        self.assertIn(
            "creo_check_interference", by_topic["assembly_and_interference"]["applies_to_tools"]
        )

    def test_index_manifest_is_unique_and_points_at_real_markdown(self) -> None:
        index = json.loads(
            (ROOT / "src/creo_mechdog/recipes/index.json").read_text(encoding="utf-8")
        )
        self.assertEqual(index["schema_version"], "creo-recipes/1.0")
        topics = [entry["topic"] for entry in index["recipes"]]
        self.assertEqual(len(topics), len(set(topics)))
        for entry in index["recipes"]:
            target = (ROOT / "src/creo_mechdog/recipes" / entry["file"]).resolve()
            self.assertEqual(target.parent, (ROOT / "src/creo_mechdog/recipes").resolve())
            self.assertTrue(target.is_file(), entry["file"])
            self.assertTrue(target.read_text(encoding="utf-8").startswith("# "))

    def test_all_registered_recipes_load_with_consistent_metadata(self) -> None:
        listing = recipe_loader.list_recipes()
        by_topic = {item["topic"]: item for item in listing["recipes"]}
        for topic in recipe_loader.available_topics():
            with self.subTest(topic=topic):
                rec = recipe_loader.get_recipe(topic)
                self.assertEqual(rec["topic"], topic)
                self.assertEqual(rec["title"], by_topic[topic]["title"])
                self.assertEqual(rec["summary"], by_topic[topic]["summary"])
                self.assertEqual(rec["applies_to_tools"], by_topic[topic]["applies_to_tools"])
                self.assertEqual(rec["resource_uri"], f"creo://recipes/{topic}")
                self.assertTrue(rec["content_markdown"].strip().startswith("# "))

    def test_new_recipe_json_examples_validate_as_plan_operations(self) -> None:
        for topic, expected_ops in NEW_TOPICS.items():
            with self.subTest(topic=topic):
                content = recipe_loader.get_recipe(topic)["content_markdown"]
                blocks = _recipe_json_blocks(content)
                self.assertGreaterEqual(len(blocks), 1)
                seen_ops: set[str] = set()
                for block in blocks:
                    operations = block["operations"] if isinstance(block, dict) else block
                    self.assertIsInstance(operations, list)
                    schema.validate_operations(operations)
                    seen_ops.update(op["op"] for op in operations)
                self.assertTrue(expected_ops <= seen_ops, expected_ops - seen_ops)

    def test_new_recipes_document_expected_tools_and_self_checks(self) -> None:
        expectations = {
            "shaft_step_and_keyway": ("revolve", "keyseat", "edge_filter", "saved_file_reloaded"),
            "flange_and_bolt_hole_pattern": ("axis_pattern", "bolt_holes", "volume_mm3"),
            "thin_wall_housing": ("shell", "round", "degenerate_full_round"),
            "sheetmetal_bent_bracket": ("creo_new_sheetmetal", "sheetmetal_flange", "auto_relief"),
            "assembly_and_interference": (
                "creo_check_interference",
                "rotation_input",
                "component_bounds",
            ),
        }
        for topic, markers in expectations.items():
            content = recipe_loader.get_recipe(topic)["content_markdown"]
            for marker in markers:
                with self.subTest(topic=topic, marker=marker):
                    self.assertIn(marker, content)


class CreoGetRecipeToolTests(unittest.TestCase):
    def test_enumeration_when_topic_is_omitted_or_blank(self) -> None:
        for topic in (None, "", "   "):
            with self.subTest(topic=topic):
                listing = asyncio.run(server.creo_get_recipe(topic))
                self.assertIn("recipes", listing)
                self.assertEqual(listing["recipe_count"], len(listing["recipes"]))
                topics = {item["topic"] for item in listing["recipes"]}
                self.assertTrue(set(NEW_TOPICS) <= topics)

    def test_fetch_each_new_topic_and_strip_whitespace(self) -> None:
        expected_markers = {
            "shaft_step_and_keyway": "keyseat",
            "flange_and_bolt_hole_pattern": "bolt_holes",
            "thin_wall_housing": "hollow",
            "sheetmetal_bent_bracket": "lip_left",
            "assembly_and_interference": "i002_cover",
        }
        for topic, marker in expected_markers.items():
            with self.subTest(topic=topic):
                detail = asyncio.run(server.creo_get_recipe(f"  {topic}  "))
                self.assertEqual(detail["topic"], topic)
                self.assertEqual(detail["resource_uri"], f"creo://recipes/{topic}")
                self.assertIn(marker, detail["content_markdown"])

    def test_unknown_and_malformed_topics_are_rejected(self) -> None:
        cases = (
            ("nonexistent_topic", "Unknown recipe topic"),
            ("../server.py", "Invalid recipe topic"),
            ("Shaft_Step_And_Keyway", "Invalid recipe topic"),
            ("shaft-step-and-keyway", "Invalid recipe topic"),
            ("shaft step", "Invalid recipe topic"),
        )
        for topic, message in cases:
            with self.subTest(topic=topic):
                with self.assertRaisesRegex(ValueError, message):
                    asyncio.run(server.creo_get_recipe(topic))
        listing = recipe_loader.list_recipes()
        with self.assertRaisesRegex(ValueError, "available topics"):
            recipe_loader.get_recipe("nonexistent_topic")
        self.assertTrue(set(NEW_TOPICS) <= {item["topic"] for item in listing["recipes"]})


class RecipeDistributionTests(unittest.TestCase):
    def test_new_recipes_and_visual_check_are_in_package_allowlist(self) -> None:
        packaged = {path.relative_to(ROOT).as_posix() for path in pkg_tool.source_files(ROOT)}
        for topic in NEW_TOPICS:
            src = ROOT / "src/creo_mechdog/recipes" / f"{topic}.md"
            mirror = ROOT / "templates/recipes" / f"{topic}.md"
            self.assertTrue(mirror.is_file(), mirror)
            self.assertEqual(mirror.read_bytes(), src.read_bytes())
            self.assertIn(f"src/creo_mechdog/recipes/{topic}.md", packaged)
            self.assertIn(f"templates/recipes/{topic}.md", packaged)
        self.assertIn(
            ".agents/skills/creo-modeling/references/visual_check.md",
            packaged,
        )


if __name__ == "__main__":
    unittest.main()
