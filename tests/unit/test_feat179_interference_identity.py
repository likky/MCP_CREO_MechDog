"""FEAT-179: check_interference pairs carry the managed business identity.

Repro (2026-12-17 gripper feedback): the native interference report only names
each side by its Creo copy name ("c_<token>_<n>") plus a ``component_path``, so
callers had to page ``component_bounds`` and join by ``feature_id`` to learn
which business instances collide. The projection must attach
``label``/``source_model_id``/``source_revision``/``label_state`` for top-level
components, report only top ownership for nested paths, never misbind, and keep
every field readable through the compact job projection.
"""

import unittest

from creo_mechdog import component_identity, job_projection

MODEL = {"model_id": "m" * 32, "model_name": "grp_asm_gripper"}

ALIASES = {
    "i002": {
        "op": "assemble_component",
        "feature_id": 43,
        "source_model_id": "s" * 32,
        "source_revision": 2,
    },
    "i003": {
        "op": "assemble_component",
        "feature_id": 46,
        "source_model_id": "t" * 32,
        "source_revision": 1,
    },
}


def pair(path_1, path_2=(46,), name_1="C_CDDABB2A10624613_1", name_2="C_CDDABB2A10624613_2"):
    return {
        "part_1": {"component_path": list(path_1), "model_name": name_1},
        "part_2": {"component_path": list(path_2), "model_name": name_2},
        "volume_mm3": 45.055,
    }


class InterferenceIdentityTests(unittest.TestCase):
    def test_single_binding_is_decorated_and_native_fields_survive(self):
        original = [pair((43,))]
        decorated = component_identity.decorate_interference_parts(MODEL, original, ALIASES)
        side = decorated[0]["part_1"]
        self.assertEqual(side["label"], "i002")
        self.assertEqual(side["source_model_id"], "s" * 32)
        self.assertEqual(side["source_revision"], 2)
        self.assertEqual(side["label_state"], "single")
        self.assertEqual(side["component_path"], [43])
        self.assertEqual(side["model_name"], "C_CDDABB2A10624613_1")
        self.assertEqual(decorated[0]["volume_mm3"], 45.055)
        # The input is never mutated.
        self.assertNotIn("label", original[0]["part_1"])

    def test_unbound_side_stays_unlabeled(self):
        decorated = component_identity.decorate_interference_parts(MODEL, [pair((99,))], ALIASES)
        side = decorated[0]["part_1"]
        self.assertIsNone(side["label"])
        self.assertIsNone(side["source_model_id"])
        self.assertEqual(side["label_state"], "unlabeled")

    def test_multi_binding_never_picks_a_label(self):
        aliases = {
            **ALIASES,
            "i013": {
                "op": "assemble_component",
                "feature_id": 43,
                "source_model_id": "u" * 32,
                "source_revision": 4,
            },
        }
        decorated = component_identity.decorate_interference_parts(MODEL, [pair((43,))], aliases)
        side = decorated[0]["part_1"]
        self.assertIsNone(side["label"])
        self.assertIsNone(side["source_model_id"])
        self.assertEqual(side["label_state"], "multi")

    def test_nested_path_reports_top_ownership_only(self):
        decorated = component_identity.decorate_interference_parts(MODEL, [pair((43, 7))], ALIASES)
        side = decorated[0]["part_1"]
        self.assertIsNone(side["label"])
        self.assertEqual(side["label_state"], "nested_path")
        self.assertEqual(side["top_component_label"], "i002")
        self.assertEqual(side["top_source_model_id"], "s" * 32)
        self.assertEqual(side["component_path"], [43, 7])
        self.assertEqual(side["model_name"], "C_CDDABB2A10624613_1")

    def test_aliases_resolve_from_the_model_record(self):
        model = {**MODEL, "aliases": dict(ALIASES)}
        decorated = component_identity.decorate_interference_parts(model, [pair((46,))])
        side = decorated[0]["part_1"]
        self.assertEqual(side["label"], "i003")
        self.assertEqual(side["source_model_id"], "t" * 32)
        self.assertEqual(side["label_state"], "single")

    def test_compact_projection_keeps_identity_fields(self):
        decorated = component_identity.decorate_interference_parts(MODEL, [pair((43,))], ALIASES)
        operation = {
            "op": "check_interference",
            "method": "pro_fit_exact",
            "has_interference": True,
            "interference_count": 1,
            "interferences": decorated,
        }
        projected = job_projection.compact_operation(operation)
        side = projected["interferences"][0]["part_1"]
        self.assertEqual(side["label"], "i002")
        self.assertEqual(side["source_model_id"], "s" * 32)
        self.assertEqual(side["label_state"], "single")
        self.assertEqual(side["component_path"], [43])


if __name__ == "__main__":
    unittest.main()
