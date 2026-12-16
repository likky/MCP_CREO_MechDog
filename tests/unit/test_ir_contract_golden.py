"""Offline boundary-1 golden contract tests (Python IR/plan -> native payload)."""

from __future__ import annotations

import asyncio
import copy
import json
import os
import re
import sys
import unittest
from unittest.mock import patch

from creo_mechdog import server
from creo_mechdog.schema import OPERATIONS, validate_operations
from tests.unit.golden_support import GOLDEN_ROOT, REPO_ROOT, assert_golden

if str(REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tools"))

import package as pkg_tool  # noqa: E402

_LABEL_RE = re.compile(r"^[a-z][a-z0-9_]{0,27}$")


def _capture_ir_submit(test_case: unittest.TestCase, ir_doc: dict, **kwargs) -> tuple[dict, dict]:
    """Run ``creo_execute_ir`` with ``submit`` mocked and return (tool_result, submitted_payload)."""
    with (
        patch.object(server.startup, "require_ready", return_value=None),
        patch.object(
            server.general,
            "submit",
            return_value={"job_id": "golden-job", "model_id": "golden-model", "status": "queued"},
        ) as mock_submit,
    ):
        result = asyncio.run(server.creo_execute_ir(ir_doc, **kwargs))
    mock_submit.assert_called_once()
    call_args, call_kwargs = mock_submit.call_args
    raw_ops = call_args[0]
    normalized_ops = validate_operations(copy.deepcopy(raw_ops))
    payload = {
        "entry": "creo_execute_ir",
        "model_type": call_kwargs.get("model_type"),
        "model_name": call_args[2],
        "assertions": call_args[4],
        "operations": normalized_ops,
    }
    return result, payload


def _capture_plan_submit(
    test_case: unittest.TestCase, raw_operations: list[dict], **kwargs
) -> tuple[dict, dict]:
    """Run ``creo_execute_plan`` with ``submit`` mocked and return (tool_result, submitted_payload)."""
    typed_ops = OPERATIONS.validate_python(raw_operations)
    with (
        patch.object(server.startup, "require_ready", return_value=None),
        patch.object(
            server.general,
            "submit",
            return_value={"job_id": "golden-job", "model_id": "golden-model", "status": "queued"},
        ) as mock_submit,
    ):
        result = asyncio.run(server.creo_execute_plan(operations=typed_ops, **kwargs))
    mock_submit.assert_called_once()
    call_args, call_kwargs = mock_submit.call_args
    raw_ops = call_args[0]
    normalized_ops = validate_operations(copy.deepcopy(raw_ops))
    payload = {
        "entry": "creo_execute_plan",
        "model_type": call_kwargs.get("model_type"),
        "model_name": call_args[2],
        "assertions": call_args[4],
        "operations": normalized_ops,
    }
    return result, payload


class IRContractGoldenTests(unittest.TestCase):
    def test_golden_ir_box_extrude_hole(self) -> None:
        ir_doc = {
            "schema_version": "creo-ir/1.0",
            "units": "mm",
            "model_name": "golden_block_hole",
            "assertions": {"require_solid": True},
            "nodes": [
                {
                    "id": "base_block",
                    "type": "box",
                    "width_mm": 80.0,
                    "depth_mm": 60.0,
                    "height_mm": 20.0,
                },
                {
                    "id": "mount_hole",
                    "type": "hole",
                    "placement": {
                        "kind": "feature_face",
                        "feature": "base_block",
                        "face": "top",
                    },
                    "reference1": {"kind": "datum_plane", "axis": "x"},
                    "reference2": {"kind": "datum_plane", "axis": "y"},
                    "offset1": 15.0,
                    "offset2": -10.0,
                    "diameter": 10.0,
                    "depth": 12.0,
                },
            ],
        }
        result, payload = _capture_ir_submit(self, ir_doc)
        self.assertEqual([op["op"] for op in payload["operations"]], ["sketch", "extrude", "hole"])
        for op in payload["operations"]:
            self.assertRegex(op["label"], _LABEL_RE)
        self.assertEqual(
            result["ir_compilation"]["node_to_labels"],
            {"base_block": ["base_block_sk", "base_block"], "mount_hole": ["mount_hole"]},
        )
        assert_golden(self, "ir/ir_box_extrude_hole", payload)

    def test_golden_ir_round_chamfer_dry_run(self) -> None:
        ir_doc = {
            "schema_version": "creo-ir/1.0",
            "units": "mm",
            "model_name": "golden_dressup_dry_run",
            "nodes": [
                {
                    "id": "base_block",
                    "type": "box",
                    "width_mm": 80.0,
                    "depth_mm": 50.0,
                    "height_mm": 20.0,
                },
                {
                    "id": "top_fillet",
                    "type": "fillet",
                    "radius": 2.0,
                    "dry_run": True,
                    "references": [
                        {
                            "edge": {
                                "kind": "edge_filter",
                                "on_face": {
                                    "kind": "plane",
                                    "normal": [0.0, 0.0, 1.0],
                                    "offset": 20.0,
                                },
                                "exclude_tangent_edges": True,
                            }
                        }
                    ],
                },
                {
                    "id": "front_chamfer",
                    "type": "chamfer",
                    "distance": 1.5,
                    "dry_run": True,
                    "references": [
                        {
                            "edge": {
                                "kind": "semantic_ref",
                                "target": "edge",
                                "bbox_mm": {"min": [-41.0, 24.0, 19.0], "max": [41.0, 26.0, 21.0]},
                                "length_mm": 80.0,
                                "length_tolerance_mm": 0.1,
                                "adjacent_normals": [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0]],
                            }
                        }
                    ],
                },
            ],
        }
        _, payload = _capture_ir_submit(self, ir_doc)
        self.assertEqual(
            [op["op"] for op in payload["operations"]],
            ["sketch", "extrude", "round", "chamfer"],
        )
        round_op, chamfer_op = payload["operations"][2], payload["operations"][3]
        self.assertTrue(round_op["dry_run"])
        self.assertEqual(round_op["size"], 2.0)
        self.assertEqual(round_op["references"][0]["edge"]["kind"], "edge_filter")
        self.assertTrue(chamfer_op["dry_run"])
        self.assertEqual(chamfer_op["size"], 1.5)
        self.assertEqual(chamfer_op["references"][0]["edge"]["kind"], "semantic_ref")
        assert_golden(self, "ir/ir_round_chamfer_dry_run", payload)

    def test_golden_ir_b_spline_non_rational_tangents(self) -> None:
        def _make_ir(end_tangent: list[float]) -> dict:
            return {
                "schema_version": "creo-ir/1.0",
                "units": "mm",
                "model_name": "golden_bspline_tangent",
                "nodes": [
                    {
                        "id": "spline_sk",
                        "type": "sketch",
                        "plane": "XY",
                        "dimensioning": "coordinates",
                        "entities": [
                            {
                                "type": "b_spline",
                                "name": "cam_curve",
                                "degree": 3,
                                "through_points": [
                                    [0.0, 0.0],
                                    [20.0, 15.0],
                                    [50.0, 10.0],
                                ],
                                "parametrization": "centripetal",
                                "start_tangent": [1.0, 0.0],
                                "end_tangent": end_tangent,
                            },
                            {
                                "type": "line",
                                "name": "close_right",
                                "start": [50.0, 10.0],
                                "end": [50.0, 0.0],
                            },
                            {
                                "type": "line",
                                "name": "close_bottom",
                                "start": [50.0, 0.0],
                                "end": [0.0, 0.0],
                            },
                        ],
                    }
                ],
            }

        _, payload = _capture_ir_submit(self, _make_ir([0.0, -1.0]))
        spline = payload["operations"][0]["entities"][0]
        self.assertEqual(spline["type"], "b_spline")
        self.assertEqual(len(spline["control_points"]), 5)
        self.assertEqual(len(spline["knots"]), 9)
        self.assertIsNone(spline.get("weights"))
        self.assertNotIn("weights", spline)
        self.assertNotIn("through_points", spline)
        self.assertNotIn("start_tangent", spline)
        self.assertNotIn("end_tangent", spline)

        _, alt_payload = _capture_ir_submit(self, _make_ir([1.0, 1.0]))
        alt_spline = alt_payload["operations"][0]["entities"][0]
        self.assertNotEqual(spline["control_points"], alt_spline["control_points"])

        assert_golden(self, "ir/ir_b_spline_tangent", payload)

    def test_golden_plan_sheetmetal(self) -> None:
        operations = [
            {
                "op": "sheetmetal_planar_wall",
                "label": "base_wall",
                "plane": "XY",
                "length": 120.0,
                "width": 80.0,
                "thickness": 2.0,
                "direction": "positive",
            }
        ]
        _, payload = _capture_plan_submit(
            self,
            operations,
            model_name="golden_sheetmetal",
            model_type="sheetmetal",
        )
        self.assertEqual(payload["model_type"], "sheetmetal")
        self.assertEqual(payload["operations"][0]["op"], "sheetmetal_planar_wall")
        assert_golden(self, "ir/plan_sheetmetal", payload)

    def test_golden_plan_assembly(self) -> None:
        src_a = "a" * 32
        src_b = "b" * 32
        operations = [
            {
                "op": "assemble_component",
                "label": "base_part",
                "source_model_id": src_a,
                "placement": "fixed",
                "translation": [10.0, 20.0, 0.0],
                "rotation": [0.0, 0.0, 90.0],
            },
            {
                "op": "assemble_component",
                "label": "top_part",
                "source_model_id": src_b,
                "placement": "constraints",
                "constraints": [
                    {
                        "type": "mate",
                        "assembly_component": "base_part",
                        "assembly_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "points_mm": [[0.0, 0.0, 10.0]],
                            "axis": [0.0, 0.0, 1.0],
                            "tolerance_mm": 0.01,
                        },
                        "component_reference": {
                            "kind": "geometry_selector",
                            "target": "surface",
                            "points_mm": [[0.0, 0.0, 0.0]],
                            "axis": [0.0, 0.0, -1.0],
                            "tolerance_mm": 0.01,
                        },
                    }
                ],
            },
        ]
        _, payload = _capture_plan_submit(
            self,
            operations,
            model_name="golden_assembly",
            model_type="assembly",
        )
        self.assertEqual(payload["model_type"], "assembly")
        self.assertEqual(len(payload["operations"]), 2)
        assert_golden(self, "ir/plan_assembly", payload)

    def test_offline_rejects_through_points_with_weights_and_bad_tangent_degree(self) -> None:
        bad_weights_ir = {
            "schema_version": "creo-ir/1.0",
            "units": "mm",
            "nodes": [
                {
                    "id": "sk1",
                    "type": "sketch",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "b_spline",
                            "name": "s1",
                            "degree": 3,
                            "through_points": [[0.0, 0.0], [10.0, 5.0], [20.0, 0.0]],
                            "weights": [1.0, 1.0, 1.0],
                        }
                    ],
                }
            ],
        }
        bad_degree_ir = {
            "schema_version": "creo-ir/1.0",
            "units": "mm",
            "nodes": [
                {
                    "id": "sk1",
                    "type": "sketch",
                    "plane": "XY",
                    "entities": [
                        {
                            "type": "b_spline",
                            "name": "s1",
                            "degree": 1,
                            "through_points": [[0.0, 0.0], [10.0, 5.0], [20.0, 0.0]],
                            "start_tangent": [1.0, 0.0],
                        }
                    ],
                }
            ],
        }
        bad_model_type_ir = {
            "schema_version": "creo-ir/1.0",
            "units": "mm",
            "model_type": "invalid",
            "nodes": [{"id": "b1", "type": "box", "width_mm": 10, "depth_mm": 10, "height_mm": 10}],
        }
        with patch.object(server.general, "submit") as mock_submit:
            for doc, expected_code in (
                (bad_weights_ir, "IR_SCHEMA_VALIDATION_FAILED"),
                (bad_degree_ir, "IR_SCHEMA_VALIDATION_FAILED"),
                (bad_model_type_ir, "IR_INVALID_MODEL_TYPE"),
            ):
                with self.subTest(expected_code=expected_code):
                    res = asyncio.run(server.creo_execute_ir(doc))
                    self.assertTrue(getattr(res, "is_error", False))
                    body = json.loads(res.content[0].text)
                    self.assertEqual(body["error_code"], expected_code)
                    self.assertFalse(body["native_called"])
        mock_submit.assert_not_called()

    def test_missing_golden_fails_without_creating_file(self) -> None:
        missing_name = "ir/__nonexistent_golden_guard__"
        missing_file = GOLDEN_ROOT / f"{missing_name}.json"
        self.assertFalse(missing_file.exists())
        prior = os.environ.pop("UPDATE_GOLDEN", None)
        try:
            with self.assertRaises(AssertionError):
                assert_golden(self, missing_name, {"check": True})
            self.assertFalse(missing_file.exists())
        finally:
            if prior is not None:
                os.environ["UPDATE_GOLDEN"] = prior

    def test_z_golden_files_included_in_source_package_allowlist(self) -> None:
        if os.environ.get("UPDATE_GOLDEN") == "1":
            return
        packaged = {p.resolve() for p in pkg_tool.source_files(REPO_ROOT)}
        golden_files = sorted(GOLDEN_ROOT.rglob("*.json"))
        self.assertGreaterEqual(len(golden_files), 5)
        for path in golden_files:
            with self.subTest(golden=path.relative_to(REPO_ROOT).as_posix()):
                self.assertIn(path.resolve(), packaged)


if __name__ == "__main__":
    unittest.main()
