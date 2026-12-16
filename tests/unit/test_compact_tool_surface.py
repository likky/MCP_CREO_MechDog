"""Snapshot & regression tests for compact-mode tools/list slimming (FEAT-175)."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import unittest
from unittest import mock

from mcp.server.mcpserver.exceptions import ToolError

from creo_mechdog import config as md_config
from creo_mechdog import server
from creo_mechdog.compact_tool_schema import COMPACT_TOOLS_MAX_BYTES
from tests.unit.golden_support import assert_golden


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_json(value: object) -> str:
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return _sha256_text(canonical)


class CompactToolSurfaceTests(unittest.TestCase):
    def test_compact_tools_list_fits_budget_and_matches_deterministic_snapshot(self) -> None:
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            first = asyncio.run(server.mcp.list_tools())
            second = asyncio.run(server.mcp.list_tools())

        self.assertEqual([t.name for t in first], [t.name for t in second])
        self.assertEqual(len(first), len(md_config.COMPACT_TOOL_SET))
        self.assertEqual({t.name for t in first}, md_config.COMPACT_TOOL_SET)

        serialized = json.dumps(
            [
                {
                    "name": t.name,
                    "description": t.description,
                    "inputSchema": t.input_schema,
                }
                for t in first
            ],
            ensure_ascii=False,
        ).encode("utf-8")
        self.assertLessEqual(
            len(serialized),
            COMPACT_TOOLS_MAX_BYTES,
            f"Compact tools/list exceeded 40 KiB cap: {len(serialized)} > {COMPACT_TOOLS_MAX_BYTES}",
        )

        snapshot = {
            "tool_count": len(first),
            "tool_order": [t.name for t in first],
            "tools": [
                {
                    "name": t.name,
                    "description_sha256": _sha256_text(t.description or ""),
                    "schema_sha256": _sha256_json(t.input_schema),
                    "property_names": list((t.input_schema.get("properties") or {}).keys()),
                }
                for t in first
            ],
        }
        assert_golden(self, "compact_tool_surface", snapshot)

    def test_all_compact_tool_descriptions_are_static_and_env_independent(self) -> None:
        """BUG-302: no compact description may fall back to FastMCP docstring rendering.

        Docstring-derived descriptions drift across mcp/FastMCP versions (multi-paragraph
        docstrings dedent differently), which made the golden snapshot fail in the official
        0.83.0 package. Every compact tool must be described verbatim by
        ``_COMPACT_DESCRIPTIONS`` so the snapshot hashes stay environment-independent.
        """
        from creo_mechdog import compact_tool_schema

        missing = sorted(
            md_config.COMPACT_TOOL_SET - set(compact_tool_schema._COMPACT_DESCRIPTIONS)
        )
        self.assertEqual(
            missing,
            [],
            f"compact tools without a static description (BUG-302): {missing}",
        )

        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            tools = asyncio.run(server.mcp.list_tools())
        for tool in tools:
            self.assertEqual(
                tool.description,
                compact_tool_schema._COMPACT_DESCRIPTIONS[tool.name],
                f"{tool.name} description must be the static compact text",
            )

    def test_compact_drops_heavy_defs_while_full_keeps_complete_schemas(self) -> None:
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            compact = {t.name: t for t in asyncio.run(server.mcp.list_tools())}
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "full"}):
            full = {t.name: t for t in asyncio.run(server.mcp.list_tools())}

        self.assertGreater(len(full), 100)
        for name in ("creo_new_loft_part", "creo_execute_plan"):
            self.assertNotIn("$defs", compact[name].input_schema)
            self.assertIn("$defs", full[name].input_schema)
            self.assertEqual(
                set((compact[name].input_schema.get("properties") or {}).keys()),
                set((full[name].input_schema.get("properties") or {}).keys()),
            )

        # Key parameter enums and defaults must survive slimming.
        exec_props = compact["creo_execute_plan"].input_schema["properties"]
        self.assertEqual(exec_props["verify_mode"]["default"], "final_reload")
        self.assertEqual(exec_props["replace_if_exists"]["default"], False)
        self.assertEqual(exec_props["skip_preview"]["default"], False)
        self.assertEqual(
            exec_props["model_type"]["enum"],
            ["part", "sheetmetal", "assembly", "drawing"],
        )

        loft_props = compact["creo_new_loft_part"].input_schema["properties"]
        self.assertEqual(loft_props["interpolation"]["enum"], ["straight", "smooth"])
        self.assertEqual(loft_props["sections"]["anyOf"][0]["minItems"], 2)
        self.assertEqual(loft_props["sections"]["anyOf"][0]["maxItems"], 20)

    def test_full_pydantic_and_unknown_arg_validation_still_run_in_compact_mode(self) -> None:
        with mock.patch.dict(os.environ, {"CREO_MCP_TOOL_PROFILE": "compact"}):
            with self.assertRaises(ToolError) as unknown_ctx:
                asyncio.run(
                    server.mcp.call_tool(
                        "creo_new_loft_part",
                        {"sections": [], "bogus_kwarg": 123},
                    )
                )
            self.assertIn("unknown argument 'bogus_kwarg'", str(unknown_ctx.exception))

            with self.assertRaises(ToolError) as val_ctx:
                asyncio.run(
                    server.mcp.call_tool(
                        "creo_new_loft_part",
                        {
                            "sections": [
                                {"op": "sketch", "label": "s1"},
                                {"op": "sketch", "label": "s2"},
                            ]
                        },
                    )
                )
            # Full Pydantic validation rejects incomplete SketchOp inside call_tool.
            self.assertIn("Error executing tool creo_new_loft_part", str(val_ctx.exception))


if __name__ == "__main__":
    unittest.main()
