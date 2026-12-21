"""Unit tests for v0.90.0 cross-software modeling gap closures (BUG-312, FEAT-183..186)."""

from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from pydantic import ValidationError

from creo_mechdog import model_queries, plan_mirror, recipe_loader, schema, sketch_primitives
from creo_mechdog.rotation_admission import determinant, orthogonality_residual

ROOT = Path(__file__).resolve().parents[2]
DUMMY_MODEL_ID = "0123456789abcdef0123456789abcdef"


def _mul_row_vec(v: list[float], m: list[list[float]]) -> list[float]:
    return [sum(v[k] * m[k][j] for k in range(3)) for j in range(3)]


def _rodrigues_vec(v: list[float], axis: list[float], angle_deg: float) -> list[float]:
    norm = math.sqrt(sum(c * c for c in axis))
    k = [c / norm for c in axis]
    ang = math.radians(angle_deg)
    c, s = math.cos(ang), math.sin(ang)
    kd = sum(k[i] * v[i] for i in range(3))
    kc = [
        k[1] * v[2] - k[2] * v[1],
        k[2] * v[0] - k[0] * v[2],
        k[0] * v[1] - k[1] * v[0],
    ]
    return [v[i] * c + kc[i] * s + k[i] * kd * (1.0 - c) for i in range(3)]


class Bug312AssemblyPatternTests(unittest.TestCase):
    def test_circular_preserves_rotation_matrix_and_composes_in_so3(self) -> None:
        base_r = [
            [0.0, 1.0, 0.0],
            [-1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
        op = {
            "op": "assembly_pattern",
            "label": "ring_pat",
            "source_model_id": DUMMY_MODEL_ID,
            "mode": "circular",
            "count": 4,
            "full_circle": True,
            "skip_instances": [2],
            "axis_origin": [10.0, 0.0, 0.0],
            "axis": [0.0, 1.0, 1.0],
            "translation": [50.0, 0.0, 0.0],
            "rotation_matrix": base_r,
        }
        ops = schema.validate_operations([op])
        self.assertEqual(len(ops), 3)
        self.assertEqual([o["label"] for o in ops], ["ring_pat_1", "ring_pat_3", "ring_pat_4"])
        local_pt = [1.5, -2.0, 3.25]
        p0 = _mul_row_vec(local_pt, base_r)
        p0 = [p0[0] + 50.0, p0[1], p0[2]]
        for idx, inst in zip((0, 2, 3), ops, strict=True):
            self.assertNotIn("rotation", inst)
            rm = inst["rotation_matrix"]
            self.assertLess(orthogonality_residual(rm), 1e-13)
            self.assertAlmostEqual(determinant(rm), 1.0, places=13)
            actual = [_mul_row_vec(local_pt, rm)[j] + inst["translation"][j] for j in range(3)]
            rel0 = [p0[j] - op["axis_origin"][j] for j in range(3)]
            rot_rel = _rodrigues_vec(rel0, op["axis"], 90.0 * idx)
            expected = [rot_rel[j] + op["axis_origin"][j] for j in range(3)]
            for j in range(3):
                self.assertAlmostEqual(actual[j], expected[j], places=10)

    def test_circular_total_angle_and_euler_base(self) -> None:
        ops = schema.validate_operations(
            [
                {
                    "op": "assembly_pattern",
                    "label": "fan_pat",
                    "source_model_id": DUMMY_MODEL_ID,
                    "mode": "circular",
                    "count": 3,
                    "total_angle_deg": 90.0,
                    "axis": [0.0, 0.0, 1.0],
                    "translation": [20.0, 0.0, 0.0],
                    "rotation": [25.0, -15.0, 10.0],
                }
            ]
        )
        self.assertEqual(len(ops), 3)
        for inst in ops:
            self.assertIn("rotation_matrix", inst)
            self.assertNotIn("rotation", inst)
            self.assertLess(orthogonality_residual(inst["rotation_matrix"]), 1e-13)
            self.assertAlmostEqual(determinant(inst["rotation_matrix"]), 1.0, places=13)
        self.assertAlmostEqual(ops[-1]["translation"][0], 0.0, places=10)
        self.assertAlmostEqual(ops[-1]["translation"][1], 20.0, places=10)

    def test_linear_preserves_rotation_matrix_and_skip_instances(self) -> None:
        col_r = [
            [0.0, -1.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
        ops = schema.validate_operations(
            [
                {
                    "op": "assembly_pattern",
                    "label": "lin_pat",
                    "source_model_id": DUMMY_MODEL_ID,
                    "mode": "linear",
                    "count": 4,
                    "skip_instances": [3],
                    "direction": [1.0, 0.0, 0.0],
                    "spacing": 25.0,
                    "rotation_matrix": col_r,
                    "rotation_convention": "column",
                }
            ]
        )
        self.assertEqual(len(ops), 3)
        for inst in ops:
            self.assertEqual(inst["rotation_matrix"], col_r)
            self.assertEqual(inst["rotation_convention"], "column")
            self.assertNotIn("rotation", inst)
        self.assertEqual(ops[2]["translation"], [75.0, 0.0, 0.0])

    def test_validation_rejects_bad_pattern_options(self) -> None:
        base = {
            "op": "assembly_pattern",
            "label": "bad_pat",
            "source_model_id": DUMMY_MODEL_ID,
            "mode": "circular",
            "count": 3,
            "axis": [0.0, 0.0, 1.0],
        }
        with self.assertRaises(ValidationError):
            schema.validate_operations([{**base, "full_circle": True, "increment_deg": 120.0}])
        with self.assertRaises(ValidationError):
            schema.validate_operations([{**base, "full_circle": True, "skip_instances": [1, 2, 3]}])
        with self.assertRaises(ValidationError):
            schema.validate_operations(
                [
                    {
                        "op": "assembly_pattern",
                        "label": "bad_lin",
                        "source_model_id": DUMMY_MODEL_ID,
                        "mode": "linear",
                        "count": 3,
                        "direction": [1.0, 0.0, 0.0],
                        "spacing": 10.0,
                        "full_circle": True,
                    }
                ]
            )


class Feat183Transform13AndChiralTests(unittest.TestCase):
    def test_transform_13_meters_and_mm_and_orthonormalize(self) -> None:
        # Rounded 6-decimal 45-degree Z rotation (residual ~1e-6 > 1e-7)
        c = 0.707107
        s = 0.707107
        ops_m = schema.validate_operations(
            [
                {
                    "op": "assemble_component",
                    "label": "comp_m",
                    "source_model_id": DUMMY_MODEL_ID,
                    "placement": "fixed",
                    "transform_13": [
                        c,
                        s,
                        0.0,
                        -s,
                        c,
                        0.0,
                        0.0,
                        0.0,
                        1.0,
                        0.05,
                        -0.02,
                        0.125,
                        1.0,
                    ],
                    "rotation_input": "orthonormalize",
                }
            ]
        )
        comp = ops_m[0]
        self.assertNotIn("transform_13", comp)
        self.assertNotIn("transform_13_length_unit", comp)
        self.assertEqual(comp["translation"], [50.0, -20.0, 125.0])
        self.assertTrue(comp["orthonormalized"]["applied"])
        self.assertLess(orthogonality_residual(comp["rotation_matrix"]), 1e-13)

        ops_mm = schema.validate_operations(
            [
                {
                    "op": "assemble_component",
                    "label": "comp_mm",
                    "source_model_id": DUMMY_MODEL_ID,
                    "placement": "fixed",
                    "transform_13": [
                        1.0,
                        0.0,
                        0.0,
                        0.0,
                        1.0,
                        0.0,
                        0.0,
                        0.0,
                        1.0,
                        12.0,
                        34.0,
                        56.0,
                        1.0,
                    ],
                    "transform_13_length_unit": "mm",
                }
            ]
        )
        self.assertEqual(ops_mm[0]["translation"], [12.0, 34.0, 56.0])

    def test_transform_13_conflicts_and_scale_rejection(self) -> None:
        t13 = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0.1, 0, 0, 1]
        with self.assertRaises(ValidationError):
            schema.validate_operations(
                [
                    {
                        "op": "assemble_component",
                        "label": "bad_scale",
                        "source_model_id": DUMMY_MODEL_ID,
                        "placement": "fixed",
                        "transform_13": [*t13[:12], 1.01],
                    }
                ]
            )
        with self.assertRaises(ValidationError):
            schema.validate_operations(
                [
                    {
                        "op": "assemble_component",
                        "label": "bad_mix",
                        "source_model_id": DUMMY_MODEL_ID,
                        "placement": "fixed",
                        "transform_13": t13,
                        "rotation": [0, 0, 90],
                    }
                ]
            )
        with self.assertRaises(ValidationError):
            schema.validate_operations(
                [
                    {
                        "op": "assemble_component",
                        "label": "bad_def",
                        "source_model_id": DUMMY_MODEL_ID,
                        "placement": "default",
                        "transform_13": t13,
                    }
                ]
            )

    def test_chiral_mirror_transform_diagnostic(self) -> None:
        mirror_mat = [[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        for mode in ("as_given", "orthonormalize"):
            with self.subTest(mode=mode):
                with self.assertRaises(ValidationError) as ctx:
                    schema.validate_operations(
                        [
                            {
                                "op": "assemble_component",
                                "label": "chiral",
                                "source_model_id": DUMMY_MODEL_ID,
                                "placement": "fixed",
                                "rotation_matrix": mirror_mat,
                                "rotation_input": mode,
                            }
                        ]
                    )
                self.assertIn("CHIRAL_MIRROR_TRANSFORM", str(ctx.exception))


class Feat184ArcSlotStartOffsetAxisPatternRevolveMirrorTests(unittest.TestCase):
    def test_arc_slot_expansion_and_closure(self) -> None:
        for d, a0, a1 in ((1, 0.0, 90.0), (-1, 90.0, 0.0)):
            with self.subTest(dir=d):
                ent = {
                    "type": "arc_slot",
                    "name": "cur_slot",
                    "center": [0.0, 0.0],
                    "arc_radius": 20.0,
                    "start_angle": a0,
                    "end_angle": a1,
                    "dir": d,
                    "slot_radius": 4.0,
                }
                arcs = sketch_primitives.expand_arc_slot(ent)
                self.assertEqual(len(arcs), 4)
                for i in range(4):
                    end_pt = arcs[i]["end"]
                    next_start = arcs[(i + 1) % 4]["start"]
                    self.assertLess(math.dist(end_pt, next_start), 1e-12)
                ops = schema.validate_operations(
                    [
                        {
                            "op": "sketch",
                            "label": "sk_as",
                            "plane": "XY",
                            "dimensioning": "coordinates",
                            "entities": [ent],
                        }
                    ]
                )
                self.assertEqual(len(ops[0]["entities"]), 4)
                # Mirroring arc_slot reflects angles & negates dir
                mir = plan_mirror._mirror_entity(ent, flip_u=True, flip_v=False)
                self.assertEqual(mir["dir"], -d)
                self.assertAlmostEqual(mir["start_angle"], (180.0 - a0) % 360.0)

        with self.assertRaises(ValidationError):
            schema.validate_operations(
                [
                    {
                        "op": "sketch",
                        "label": "sk_bad",
                        "plane": "XY",
                        "entities": [
                            {
                                "type": "arc_slot",
                                "name": "bad_as",
                                "center": [0.0, 0.0],
                                "arc_radius": 5.0,
                                "start_angle": 0.0,
                                "end_angle": 60.0,
                                "slot_radius": 5.0,
                            }
                        ],
                    }
                ]
            )

    def test_start_offset_adapter_all_plane_types(self) -> None:
        raw_ops = [
            {
                "op": "sketch",
                "label": "s_xy",
                "plane": "XY",
                "offset": 5.0,
                "dimensioning": "coordinates",
                "entities": [{"type": "circle", "name": "c1", "center": [0, 0], "radius": 5}],
            },
            {
                "op": "extrude",
                "label": "e_xy",
                "sketch": "s_xy",
                "start_offset": 10.0,
                "depth": 6.0,
            },
            {
                "op": "sketch",
                "label": "s_xz",
                "plane": "XZ",
                "offset": 2.0,
                "dimensioning": "coordinates",
                "entities": [{"type": "circle", "name": "c2", "center": [0, 0], "radius": 5}],
            },
            {
                "op": "extrude",
                "label": "e_xz",
                "sketch": "s_xz",
                "start_offset": 7.0,
                "depth": 4.0,
            },
            {
                "op": "sketch",
                "label": "s_an",
                "plane": {
                    "origin": [1.0, 2.0, 3.0],
                    "normal": [0.0, 0.0, 2.0],
                    "u_axis": [1.0, 0.0, 0.0],
                },
                "dimensioning": "coordinates",
                "entities": [{"type": "circle", "name": "c3", "center": [0, 0], "radius": 5}],
            },
            {
                "op": "extrude",
                "label": "e_an",
                "sketch": "s_an",
                "start_offset": 4.0,
                "depth": 3.0,
            },
        ]
        adapted, receipts = plan_mirror.adapt_start_offset_extrudes(raw_ops)
        self.assertEqual(len(receipts), 3)
        by_label = {op["label"]: op for op in adapted}
        self.assertAlmostEqual(by_label[by_label["e_xy"]["sketch"]]["offset"], 15.0)
        # XZ normal is [0, -1, 0], sketch.offset is +Y -> offset shifts from 2.0 to -5.0
        self.assertAlmostEqual(by_label[by_label["e_xz"]["sketch"]]["offset"], -5.0)
        self.assertEqual(by_label[by_label["e_an"]["sketch"]]["plane"]["origin"], [1.0, 2.0, 7.0])
        for label in ("e_xy", "e_xz", "e_an"):
            self.assertNotIn("start_offset", by_label[label])

        # Face-bound sketch must be rejected cleanly
        with self.assertRaises(ValueError):
            plan_mirror.adapt_start_offset_extrudes(
                [
                    {
                        "op": "sketch",
                        "label": "s_face",
                        "plane": {"reference": {"kind": "surface", "id": 5}},
                        "entities": [
                            {"type": "circle", "name": "c", "center": [0, 0], "radius": 2}
                        ],
                    },
                    {"op": "extrude", "label": "e_face", "sketch": "s_face", "start_offset": 3.0},
                ]
            )

    def test_axis_pattern_full_circle_and_total_angle(self) -> None:
        ops = schema.validate_operations(
            [
                {
                    "op": "axis_pattern",
                    "label": "ap_full",
                    "leader": "hole1",
                    "axis": {"kind": "axis", "id": 1},
                    "count": 6,
                    "full_circle": True,
                },
                {
                    "op": "axis_pattern",
                    "label": "ap_arc",
                    "leader": "hole1",
                    "axis": {"kind": "axis", "id": 1},
                    "count": 4,
                    "total_angle_deg": 90.0,
                },
            ]
        )
        self.assertAlmostEqual(ops[0]["increment_deg"], 60.0)
        self.assertAlmostEqual(ops[1]["increment_deg"], 30.0)
        self.assertNotIn("full_circle", ops[0])
        self.assertNotIn("total_angle_deg", ops[1])
        with self.assertRaises(ValidationError):
            schema.validate_operations(
                [
                    {
                        "op": "axis_pattern",
                        "label": "ap_bad",
                        "leader": "hole1",
                        "axis": {"kind": "axis", "id": 1},
                        "count": 4,
                        "full_circle": True,
                        "increment_deg": 90.0,
                    }
                ]
            )

    def test_same_plan_revolve_mirror_expansion(self) -> None:
        raw = [
            {
                "op": "sketch",
                "label": "rev_sk",
                "plane": "XZ",
                "dimensioning": "coordinates",
                "entities": [
                    {"type": "rectangle", "name": "r1", "min": [10.0, 2.0], "max": [16.0, 8.0]}
                ],
            },
            {
                "op": "revolve",
                "label": "rev_half",
                "sketch": "rev_sk",
                "angle": 90.0,
                "direction": "positive",
                "axis": {"kind": "sketch_points", "start_mm": [10.0, 0.0], "end_mm": [10.0, 10.0]},
                "thin": 1.0,
                "thin_side": "side_one",
            },
            {
                "op": "mirror",
                "label": "rev_mir",
                "plane": {"kind": "datum_plane", "axis": "x"},
                "references": [{"kind": "feature", "label": "rev_half"}],
            },
        ]
        expanded, receipts = plan_mirror.adapt_feature_mirrors(raw)
        self.assertEqual(len(receipts), 1)
        self.assertEqual(receipts[0]["source_op"], "revolve")
        mir_rev = next(op for op in expanded if op.get("label") == "rev_mir")
        self.assertEqual(mir_rev["direction"], "negative")
        self.assertEqual(mir_rev["thin_side"], "side_two")
        self.assertEqual(mir_rev["axis"]["start_mm"], [-10.0, 0.0])
        self.assertEqual(mir_rev["axis"]["end_mm"], [-10.0, 10.0])


class Feat185SurfaceTypeSummaryTests(unittest.TestCase):
    def test_surface_type_summary_part_and_assembly(self) -> None:
        part = {
            "model_id": DUMMY_MODEL_ID,
            "model_name": "p_test",
            "model_type": "part",
            "revision": 1,
            "status": "ready",
            "inspection": {
                "model_type": "part",
                "healthy": True,
                "has_solid": True,
                "total_surface_area_mm2": 150.0,
                "surfaces": [
                    {"id": 1, "type": "plane", "area_mm2": 50.0},
                    {"id": 2, "type": 34, "area_mm2": 30.0},
                    {"id": 3, "type": 36, "area_mm2": 70.0},
                    {"id": 4, "type": 37, "area_mm2": None},
                ],
                "edges": [],
                "features": [],
            },
        }
        compact = model_queries.inspect_page(part, detail="compact")
        self.assertEqual(
            compact["surface_type_summary"],
            {
                "cone": {"count": 1, "area_mm2": None, "measured_count": 0},
                "cylinder": {"count": 1, "area_mm2": 70.0},
                "plane": {"count": 2, "area_mm2": 80.0},
            },
        )
        full_surf = model_queries.inspect_page(part, detail="full", section="surfaces")
        self.assertEqual(full_surf["surface_type_summary"], compact["surface_type_summary"])
        full_whole = model_queries.inspect_page(part, detail="full")
        self.assertEqual(full_whole["surface_type_summary"], compact["surface_type_summary"])

        asm = {
            "model_id": DUMMY_MODEL_ID,
            "model_name": "a_test",
            "model_type": "assembly",
            "revision": 1,
            "status": "ready",
            "inspection": {"model_type": "assembly", "healthy": True, "components": []},
        }
        asm_compact = model_queries.inspect_page(asm, detail="compact")
        self.assertNotIn("surface_type_summary", asm_compact)


class Feat186RecipesAndSkillTests(unittest.TestCase):
    NEW_TOPICS = (
        "cross_software_assembly_poses",
        "helical_spring_and_fastener",
        "rib_slot_and_curve_array",
    )

    def test_14_recipes_load_and_new_examples_validate(self) -> None:
        listing = recipe_loader.list_recipes()
        self.assertGreaterEqual(listing["recipe_count"], 14)
        for topic in self.NEW_TOPICS:
            with self.subTest(topic=topic):
                rec = recipe_loader.get_recipe(topic)
                md = rec["content_markdown"]
                blocks = [json.loads(seg.split("```", 1)[0]) for seg in md.split("```json")[1:]]
                self.assertGreaterEqual(len(blocks), 1)
                for block in blocks:
                    ops = block["operations"] if isinstance(block, dict) else block
                    schema.validate_operations(ops)
                mirror_path = ROOT / "src" / "creo_mechdog" / "recipes" / f"{topic}.md"
                self.assertTrue(mirror_path.is_file(), str(mirror_path))

    def test_skill_docs_exist_and_linked(self) -> None:
        skill_dir = ROOT / ".agents" / "skills" / "creo-modeling"
        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        for ref in ("assembly.md", "spec_parsing.md", "features.md"):
            self.assertTrue((skill_dir / "references" / ref).is_file(), ref)
            self.assertIn(f"references/{ref}", skill_md)


if __name__ == "__main__":
    unittest.main()
