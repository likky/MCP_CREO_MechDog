"""BUG-303: the closure verdict must judge the auto-welded geometry.

A 3-decimal TXT profile whose arc misses its neighbour's endpoint by a few
1e-4 mm used to be rejected by the closure gate even though
``endpoint_welding.prepare_operations`` welds such sub-micrometre seams closed
before the native build (AUTO_MICRO_GAP_SNAP_MM). The verdict preview now
mirrors those exact scales, so both endpoint-form and angle-form arcs pass by
default and seams wider than the auto-weld bound still refuse.
"""

from __future__ import annotations

import copy
import math
import unittest

from creo_mechdog import endpoint_welding
from creo_mechdog.schema import validate_operations
from creo_mechdog.static_preflight import select_profile_check_entities

C = [10.0, 9.293]
R = 5.0
P_START = [5.05, 10.0]
P_END = [5.0, 9.293]


def _line(name, a, b):
    return {"type": "line", "name": name, "start": a, "end": b}


def _arc_endpoint_form(name="a4"):
    return {
        "type": "arc",
        "name": name,
        "center": C,
        "radius": R,
        "start": P_START,
        "end": P_END,
        "dir": 1,
    }


def _arc_angle_form(name="a4"):
    sa = math.degrees(math.atan2(P_START[1] - C[1], P_START[0] - C[0]))
    ea = math.degrees(math.atan2(P_END[1] - C[1], P_END[0] - C[0]))
    return {
        "type": "arc",
        "name": name,
        "center": C,
        "radius": R,
        "start_angle": sa,
        "end_angle": ea,
        "dir": 1,
    }


def _plan(arc, line_end=None, sketch_extra=None):
    seam = list(line_end or P_START)
    sketch = {
        "op": "sketch",
        "label": "s1",
        "entities": [
            _line("l3", [5.05, 12.0], seam),
            arc,
            _line("l4", P_END, [5.05, 12.0]),
        ],
    }
    if sketch_extra:
        sketch.update(sketch_extra)
    return [
        sketch,
        {"op": "extrude", "label": "e1", "sketch": "s1", "depth": 2.0},
    ]


class Bug303ArcClosureAutoweldTests(unittest.TestCase):
    def test_default_three_decimal_endpoint_form_seam_passes(self) -> None:
        ops = validate_operations(_plan(_arc_endpoint_form()))
        sketch = next(op for op in ops if op["op"] == "sketch")
        self.assertEqual(len(sketch["entities"]), 3)

    def test_default_three_decimal_angle_form_seam_passes(self) -> None:
        ops = validate_operations(_plan(_arc_angle_form()))
        sketch = next(op for op in ops if op["op"] == "sketch")
        self.assertEqual(len(sketch["entities"]), 3)

    def test_seam_wider_than_auto_weld_bound_still_refused(self) -> None:
        # 2e-3 mm > AUTO_MICRO_GAP_SNAP_MM (1e-3): the default path must keep
        # refusing instead of silently moving millimetre-scale geometry.
        with self.assertRaises(ValueError) as ctx:
            validate_operations(_plan(_arc_endpoint_form(), line_end=[5.052, 10.0]))
        self.assertIn("open contour", str(ctx.exception))

    def test_verdict_preview_matches_prepare_operations(self) -> None:
        # BUG-303 root cause: the verdict preview used to snap with a 5e-7 stub
        # while prepare_operations welds up to AUTO_MICRO_GAP_SNAP_MM. Both
        # must produce the same closed geometry.
        validated = validate_operations(_plan(_arc_endpoint_form()))
        sketch = copy.deepcopy(next(op for op in validated if op["op"] == "sketch"))

        checked, _audit = select_profile_check_entities(copy.deepcopy(sketch))
        welded = endpoint_welding.prepare_operations([copy.deepcopy(sketch)])[0]

        def seam(entities):
            l3 = next(e for e in entities if e["name"] == "l3")
            a4 = next(e for e in entities if e["name"] == "a4")
            start = a4.get("start")
            if start is None:
                cx, cy = a4["center"]
                r = a4["radius"]
                start = [
                    cx + r * math.cos(math.radians(a4["start_angle"])),
                    cy + r * math.sin(math.radians(a4["start_angle"])),
                ]
            return math.dist(tuple(l3["end"]), tuple(start))

        self.assertLessEqual(seam(checked), 1e-9)
        self.assertLessEqual(seam(welded["entities"]), 1e-9)
        # The weld receipt reports the moved pair instead of hiding it.
        receipt = welded.get("snap_endpoint_receipt") or {}
        self.assertTrue(receipt.get("applied"))
        self.assertEqual(receipt.get("applied_by"), "python_default_microgap")

    def test_angle_form_reseat_receipt_explains_the_noop(self) -> None:
        ops = validate_operations(
            _plan(
                _arc_angle_form(),
                sketch_extra={"arc_reseat": "fit_endpoints", "max_arc_reseat_mm": 0.001},
            )
        )
        sketch = next(op for op in ops if op["op"] == "sketch")
        receipt = sketch.get("arc_reseat_receipt") or {}
        self.assertEqual(receipt.get("reason"), "no_requested_endpoints")

    def test_explicit_weld_parameters_still_work(self) -> None:
        ops = validate_operations(
            _plan(
                _arc_endpoint_form(),
                sketch_extra={
                    "snap_endpoints": True,
                    "endpoint_policy": "weld",
                    "max_endpoint_move_mm": 0.001,
                    "closure_tolerance_mm": 0.001,
                },
            )
        )
        self.assertEqual(len(ops), 2)


if __name__ == "__main__":
    unittest.main()
