"""Unit tests for v0.102.0 mechanical-claw feedback fixes.

Covers:
- BUG-337: sweep profile_frame mismatch fails fast instead of silently succeeding,
  and sweep_geometry reports trajectory_reversed / trajectory endpoints.
- FEAT-220: creo_new_assembly(replace_if_exists=True) and
  creo_regenerate(reload_components=True, rebind_by_name=True, component_source_overrides=...).
- BUG-338: probe_points results are preserved in compact job summaries.
- FEAT-221: probe_points is admitted on assembly models and native point_probe.cpp
  handles PRO_MDL_ASSEMBLY traversal and component ray casting.
- FEAT-222: full_round supports edge_filter, 2k twin-edge auto-pairing, multiple
  sets in references[], and reference_mode="sequential".
- FEAT-223: creo-modeling skill updates reflect v0.102.0 guidance.
"""

from __future__ import annotations

import asyncio
import inspect
import unittest
from pathlib import Path
from unittest import mock

from creo_mechdog import compact_sections, generic_bridge, server
from creo_mechdog.results.field_tiers import FIELD_RULES
from creo_mechdog.results.limits import bounded_summary
from creo_mechdog.schema import validate_operations

ROOT = Path(__file__).resolve().parents[2]


class V0102ClawFeedbackTests(unittest.TestCase):
    def test_bug337_sweep_profile_frame_mismatch_fails_fast_and_reports_reversal(self) -> None:
        src = (ROOT / "native" / "mirror_draft_sweep.cpp").read_text(encoding="utf-8")
        self.assertIn("trajectory_chain_endpoints", src)
        self.assertIn("compute_trajectory_reversed", src)
        self.assertIn('"trajectory_reversed"', src)
        self.assertIn("Sweep profile_frame alignment failed", src)
        self.assertIn("requested_frame_not_in_section_plane", src)
        self.assertIn('stage_operation_result({{"sweep_geometry", fail_geom}})', src)

    def test_feat220_new_assembly_accepts_replace_if_exists(self) -> None:
        sig = inspect.signature(server.creo_new_assembly)
        self.assertIn("replace_if_exists", sig.parameters)
        self.assertEqual(sig.parameters["replace_if_exists"].default, False)

        with mock.patch.object(
            server, "invoke", new=mock.AsyncMock(return_value={"ok": True})
        ) as m:
            asyncio.run(
                server.creo_new_assembly(model_name="mech_claw_asm", replace_if_exists=True)
            )
        m.assert_awaited_once()
        _, kwargs = m.call_args
        self.assertEqual(kwargs.get("model_type"), "assembly")
        self.assertTrue(kwargs.get("replace_if_exists"))

    def test_feat220_regenerate_schema_accepts_rebind_and_overrides(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "regenerate",
                    "rebind_by_name": True,
                }
            ]
        )
        self.assertTrue(ops[0]["reload_components"])
        self.assertTrue(ops[0]["rebind_by_name"])

        ops2 = validate_operations(
            [
                {
                    "op": "regenerate",
                    "component_source_overrides": {"finger_1": "6d65e5fb269c4d749a585d68daa953e1"},
                }
            ]
        )
        self.assertTrue(ops2[0]["reload_components"])
        self.assertEqual(
            ops2[0]["component_source_overrides"],
            {"finger_1": "6d65e5fb269c4d749a585d68daa953e1"},
        )

        with self.assertRaises(ValueError):
            validate_operations([{"op": "save", "rebind_by_name": True}])

        with self.assertRaises(ValueError):
            validate_operations([{"op": "regenerate", "component_source_overrides": {}}])

        asm_cpp = (ROOT / "native" / "assembly_constraints.cpp").read_text(encoding="utf-8")
        self.assertIn('aliases[comp_label]["source_model_id"] = src_id;', asm_cpp)
        self.assertIn('"old_source_model_id"', asm_cpp)
        self.assertIn('"rebound"', asm_cpp)

    def test_bug338_probe_points_preserved_in_compact_summary(self) -> None:
        self.assertIn("probe_points", compact_sections.OPERATION_KEYS)
        rule_paths = {r.path for r in FIELD_RULES}
        self.assertIn("probe_points", rule_paths)

        job = {
            "job_id": "job1",
            "model_id": "mdl1",
            "status": "succeeded",
            "revision": 1,
            "result": {
                "operations": [
                    {
                        "op": "probe_points",
                        "index": 0,
                        "succeeded": True,
                        "execution_status": "succeeded",
                        "effect_status": "measured",
                        "probe_points": {
                            "status": "measured",
                            "results": [
                                {
                                    "index": 0,
                                    "point_mm": [10.0, 0.0, 0.0],
                                    "inside_solid": True,
                                    "on_boundary": False,
                                }
                            ],
                        },
                    }
                ]
            },
        }
        summary = bounded_summary(job)
        ops = summary["result"]["operations"]
        self.assertEqual(len(ops), 1)
        self.assertIn("probe_points", ops[0])
        self.assertEqual(ops[0]["probe_points"]["status"], "measured")
        self.assertTrue(ops[0]["probe_points"]["results"][0]["inside_solid"])

    def test_feat221_probe_points_admitted_on_assembly_and_native_implemented(self) -> None:
        bridge_src = (ROOT / "src" / "creo_mechdog" / "generic_bridge.py").read_text(
            encoding="utf-8"
        )
        self.assertIn('"probe_points"', bridge_src)
        self.assertIn("probe_points", generic_bridge.INSPECTION_ONLY_OPERATIONS)

        probe_cpp = (ROOT / "native" / "point_probe.cpp").read_text(encoding="utf-8")
        self.assertIn("PRO_MDL_ASSEMBLY", probe_cpp)
        self.assertIn("collect_assembly_probe_leaves", probe_cpp)
        self.assertIn('"hit_components"', probe_cpp)
        self.assertIn('"probed_component_count"', probe_cpp)

    def test_feat222_full_round_accepts_edge_filter_and_multi_set(self) -> None:
        ops = validate_operations(
            [
                {
                    "op": "round",
                    "label": "arm_ends",
                    "surface_type": "full_round",
                    "reference_mode": "sequential",
                    "references": [
                        {
                            "edges": [
                                {
                                    "kind": "edge_filter",
                                    "length_range_mm": [7.0, 8.0],
                                    "expected_count": 4,
                                }
                            ]
                        }
                    ],
                }
            ]
        )
        self.assertEqual(ops[0]["surface_type"], "full_round")
        self.assertEqual(ops[0]["reference_mode"], "sequential")

        ops_multi = validate_operations(
            [
                {
                    "op": "round",
                    "label": "two_arms",
                    "surface_type": "full_round",
                    "references": [
                        {"edges": [{"kind": "edge", "id": 79}, {"kind": "edge", "id": 95}]},
                        {"edges": [{"kind": "edge", "id": 71}, {"kind": "edge", "id": 87}]},
                    ],
                }
            ]
        )
        self.assertEqual(len(ops_multi[0]["references"]), 2)

        round_cpp = (ROOT / "native" / "generic_round.cpp").read_text(encoding="utf-8")
        self.assertIn("FEAT-222", round_cpp)
        self.assertIn("plane_to_edges", round_cpp)

    def test_feat223_skill_docs_updated_for_v0102(self) -> None:
        skill_root = ROOT / ".agents" / "skills" / "creo-modeling"
        self.assertIn("0.102.0", (skill_root / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn(
            "trajectory_reversed",
            (skill_root / "references" / "sweep.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "先按精确尺寸试建",
            (skill_root / "references" / "spec_parsing.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "obb_corners_bounding_box_mm",
            (skill_root / "references" / "spec_parsing.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "hit_components",
            (skill_root / "references" / "visual_check.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "FEAT-222", (skill_root / "references" / "round.md").read_text(encoding="utf-8")
        )
        self.assertIn(
            "rebind_by_name",
            (skill_root / "references" / "assembly.md").read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
