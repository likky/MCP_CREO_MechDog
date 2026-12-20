"""Unit tests for v0.94.0 Rover P17 feedback fixes (BUG-323..325, FEAT-195..198)."""

from __future__ import annotations

import unittest

from creo_mechdog import capabilities, creo_startup, endpoint_welding
from creo_mechdog.plan_mirror import adapt_feature_mirrors
from creo_mechdog.schema import validate_operations
from creo_mechdog.sketch_primitives import expand_helical_sweep


class TestV094Fixes(unittest.TestCase):
    def test_bug323_helical_sweep_accepts_constant_normal_and_pivot(self) -> None:
        profile = [
            {"type": "circle", "name": "c1", "center": [0.0, 0.0], "radius": 1.0},
        ]
        op = {
            "op": "helical_sweep",
            "label": "n11",
            "trajectory": "n9",
            "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
            "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
            "profile": profile,
        }
        validated = validate_operations([op])
        self.assertEqual(len(validated), 1)
        swp = validated[0]
        self.assertEqual(swp["op"], "sweep")
        self.assertEqual(swp["constant_normal_direction"], {"kind": "datum_plane", "axis": "z"})
        self.assertEqual(
            swp["profile_frame"], {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]}
        )

        # Mutual exclusion check
        with self.assertRaises(Exception):
            validate_operations(
                [
                    {
                        **op,
                        "pivot_direction": {"kind": "datum_plane", "axis": "z"},
                    }
                ]
            )

        # Direct expand_helical_sweep passthrough with synthesized helix
        expanded = expand_helical_sweep(
            {
                "op": "helical_sweep",
                "label": "hlx_cn",
                "radius": 24.0,
                "pitch": 100.0,
                "turns": 0.125,
                "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
                "profile": profile,
            }
        )
        swp_ops = [e for e in expanded if e.get("op") == "sweep"]
        self.assertEqual(len(swp_ops), 1)
        self.assertEqual(
            swp_ops[0]["constant_normal_direction"], {"kind": "datum_plane", "axis": "z"}
        )

    def test_bug324_feature_state_clean_orphan_bodies_default(self) -> None:
        ops = validate_operations([{"op": "feature_state", "action": "delete", "targets": ["b2"]}])
        self.assertTrue(ops[0]["clean_orphan_bodies"])
        ops_false = validate_operations(
            [
                {
                    "op": "feature_state",
                    "action": "delete",
                    "targets": ["b2"],
                    "clean_orphan_bodies": False,
                }
            ]
        )
        self.assertFalse(ops_false[0]["clean_orphan_bodies"])

    def test_bug325_stale_session_guidance_mentions_ambiguity(self) -> None:
        diag = creo_startup._stale_session_diagnosis(
            {"connected": False, "toolkit_code": -4},
            {"available": True, "processes": [{"pid": 1234, "matches": True}]},
        )
        self.assertIsNotNone(diag)
        steps_text = " ".join(diag["next_steps"])
        self.assertIn("-36", steps_text)
        self.assertIn("force_new_session=true", steps_text)

    def test_feat195_same_plan_mirror_sweep_and_full_circle_axis_pattern(self) -> None:
        ops = [
            {
                "op": "curve_from_points",
                "label": "n9",
                "points": [[0.0, 24.0, 12.5], [10.0, 22.0, 6.25], [17.0, 17.0, 0.0]],
            },
            {
                "op": "sweep",
                "label": "n11",
                "trajectory": "n9",
                "constant_normal_direction": {"kind": "datum_plane", "axis": "z"},
                "profile_frame": {"u_axis": [1.0, 0.0, 0.0], "v_axis": [0.0, 1.0, 0.0]},
                "profile": [
                    {"type": "line", "name": "l1", "start": [0.0, 0.0], "end": [2.0, 0.0]},
                    {"type": "line", "name": "l2", "start": [2.0, 0.0], "end": [2.0, 2.0]},
                    {"type": "line", "name": "l3", "start": [2.0, 2.0], "end": [0.0, 2.0]},
                    {"type": "line", "name": "l4", "start": [0.0, 2.0], "end": [0.0, 0.0]},
                ],
            },
            {
                "op": "axis_pattern",
                "label": "n12",
                "leader": "n11",
                "axis": {"kind": "datum_axis_feature", "label": "ax_z"},
                "count": 10,
                "full_circle": True,
            },
            {
                "op": "mirror",
                "label": "n13",
                "plane": {"kind": "datum_plane", "axis": "z"},
                "references": [{"kind": "feature", "label": "n12"}],
            },
        ]
        expanded, adaptations = adapt_feature_mirrors(ops)
        self.assertEqual(len(adaptations), 1)
        self.assertEqual(adaptations[0]["source_op"], "axis_pattern")
        self.assertEqual(adaptations[0]["mirrored_pattern"], "n13")
        mir_curves = [
            o for o in expanded if o.get("op") == "curve_from_points" and o["label"] != "n9"
        ]
        self.assertEqual(len(mir_curves), 1)
        self.assertEqual(mir_curves[0]["points"][0], [0.0, 24.0, -12.5])
        mir_sweeps = [o for o in expanded if o.get("op") == "sweep" and o["label"] != "n11"]
        self.assertEqual(len(mir_sweeps), 1)
        self.assertEqual(mir_sweeps[0]["profile_frame"]["u_axis"], [1.0, 0.0, 0.0])
        self.assertEqual(mir_sweeps[0]["profile_frame"]["v_axis"], [0.0, -1.0, 0.0])
        mir_pats = [o for o in expanded if o.get("op") == "axis_pattern" and o["label"] == "n13"]
        self.assertEqual(len(mir_pats), 1)
        self.assertEqual(mir_pats[0]["leader"], mir_sweeps[0]["label"])

    def test_feat197_degenerate_segment_repair_p17_n5_segment(self) -> None:
        # Exact TXT P17 n5 near-zero segment l7 (length 0.000175 mm)
        sketch_op = {
            "op": "sketch",
            "label": "n5",
            "plane": "XZ",
            "entities": [
                {"type": "line", "name": "l1", "start": [-5.0, 6.0], "end": [-20.999301, 10.5]},
                {
                    "type": "line",
                    "name": "l2",
                    "start": [-20.999301, 10.5],
                    "end": [-20.999301, -10.499651],
                },
                {
                    "type": "line",
                    "name": "l7",
                    "start": [-20.999301, -10.499651],
                    "end": [-20.999476, -10.499651],
                },
                {
                    "type": "line",
                    "name": "l3",
                    "start": [-20.999476, -10.499651],
                    "end": [-5.0, -6.0],
                },
                {"type": "line", "name": "l4", "start": [-5.0, -6.0], "end": [-5.0, 6.0]},
            ],
        }
        import copy

        prepared = endpoint_welding.prepare_operations([copy.deepcopy(sketch_op)])
        names = [e["name"] for e in prepared[0]["entities"]]
        self.assertNotIn("l7", names)
        self.assertEqual(len(names), 4)
        self.assertTrue(prepared[0]["degenerate_segment_repair"]["applied"])
        # Adjacent endpoints of l2 and l3 must now be strictly identical
        l2 = next(e for e in prepared[0]["entities"] if e["name"] == "l2")
        l3 = next(e for e in prepared[0]["entities"] if e["name"] == "l3")
        self.assertEqual(l2["end"], l3["start"])

        # policy="reject" must not silently remove degenerate segments
        rej_op = {**sketch_op, "endpoint_policy": "reject"}
        repaired_rej, removed_rej = endpoint_welding._repair_degenerate_segments(
            rej_op["entities"], 0.0
        )
        self.assertEqual(len(removed_rej), 0)
        self.assertEqual(len(repaired_rej), 5)

    def test_feat198_unusable_reason_attached(self) -> None:
        fams = {
            "extrude": {"enabled": True, "runtime_ready": True},
            "surface_loft": {"enabled": True, "runtime_ready": False},
            "loft": {"enabled": True, "runtime_ready": False},
        }
        out = capabilities._attach_usable_now(fams)
        self.assertTrue(out["extrude"]["usable_now"])
        self.assertNotIn("unusable_reason", out["extrude"])
        self.assertFalse(out["surface_loft"]["usable_now"])
        self.assertIn("unusable_reason", out["surface_loft"])
        self.assertFalse(out["loft"]["usable_now"])
        self.assertIn("unusable_reason", out["loft"])


if __name__ == "__main__":
    unittest.main()
