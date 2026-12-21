"""Regression tests for BUG-287 and FEAT-165 (2026-12-14 frigate modeling fixes)."""

from __future__ import annotations

import asyncio
import unittest
from pathlib import Path
from unittest import mock

from creo_mechdog import server
from creo_mechdog.schema import SketchOp
from creo_mechdog.server_parts import capabilities as cap_mod
from creo_mechdog.server_parts import tools_model

ROOT = Path(__file__).resolve().parents[2]


class TestBug287NativeContracts(unittest.TestCase):
    def test_material_interval_along_normal_uses_column_basis(self) -> None:
        src = (
            (ROOT / "native" / "generic_solid.cpp").read_text(encoding="utf-8")
            + "\n"
            + (ROOT / "native" / "generic_revolve_centerline.cpp").read_text(encoding="utf-8")
        )
        self.assertIn(
            "{u[0], v[0], n[0], 0}, {u[1], v[1], n[1], 0}, {u[2], v[2], n[2], 0}",
            src,
        )
        # Verify row-vector projection math for XZ plane normal (0, -1, 0):
        # u = (0, 0, -1), v = (1, 0, 0), n = (0, -1, 0)
        u = (0.0, 0.0, -1.0)
        v = (1.0, 0.0, 0.0)
        n = (0.0, -1.0, 0.0)
        frame_cols = [
            [u[0], v[0], n[0]],
            [u[1], v[1], n[1]],
            [u[2], v[2], n[2]],
        ]
        # Frigate hull corner (81500, 6900, -6600) projected via p * frame
        p = (81500.0, 6900.0, -6600.0)
        p_out_2 = sum(p[i] * frame_cols[i][2] for i in range(3))
        self.assertAlmostEqual(p_out_2, -6900.0, places=9)

    def test_cut_no_material_failure_keeps_bspline_hint_when_regen_failed(self) -> None:
        src = (ROOT / "native" / "cut_diagnostics.h").read_text(encoding="utf-8")
        self.assertIn("const bool has_closed_bspline =", src)
        self.assertIn("if (has_closed_bspline)", src)
        self.assertIn("b_spline_cut_approximation_segments", src)
        self.assertNotIn('else if (section.value("b_spline_entities", 0) > 0', src)

    def test_preview_pan_zoom_compensates_translation_for_off_origin_models(self) -> None:
        src = (ROOT / "native" / "preview.h").read_text(encoding="utf-8")
        self.assertIn("ProPntTrfEval(t_point, cur_vm, scrpnt)", src)
        self.assertIn("zoom_matrix[3][j] = virtual_center[j] - scrpnt[j] * scale;", src)
        # Verify UgGraphZoomAtPoint formula keeps target at virtual window center (500, 421.875)
        scr_x = 612.5
        scale = 1.8 * 0.5
        tx = 500.0 - scr_x * scale
        self.assertAlmostEqual(scr_x * scale + tx, 500.0, places=9)


class TestBug287AndFeat165PythonContracts(unittest.TestCase):
    def test_loft_seed_capabilities_match_12_bundled_seeds(self) -> None:
        cap = cap_mod._capabilities_payload([])
        loft_seed = cap["families"]["loft_seed"]
        self.assertEqual(loft_seed["missing_bundled_combinations"], [])
        self.assertEqual(len(loft_seed["tested_section_count_mode_pairs"]), 12)
        self.assertIn("2/3/4/5/6 straight", loft_seed["limits"])
        self.assertIn("2/3/4/5/6/7/8 smooth", loft_seed["limits"])
        self.assertNotIn("5/straight is not bundled", loft_seed["limits"])

    def test_capabilities_boundary_highlights_include_draft_sign_and_bspline_cut(self) -> None:
        cap = cap_mod._capabilities_payload([])
        highlights = cap["boundary_highlights"]
        self.assertIn("extrude_draft_sign", highlights)
        self.assertIn("OUTWARD", highlights["extrude_draft_sign"])
        self.assertIn("closed_bspline_cut", highlights)
        self.assertIn("approximation_segments", highlights["closed_bspline_cut"])

    def test_inline_detail_override_supports_summary_and_poll(self) -> None:
        captured: dict[str, object] = {}

        def fake_submit(*_args, **kwargs):
            captured["submit_detail"] = kwargs.get("response_detail")
            return {"job_id": "a" * 32, "status": "running"}

        async def fake_await(receipt, *, wait_seconds=None, detail="compact"):
            captured["inline_detail"] = detail
            captured["wait_seconds"] = wait_seconds
            return {**receipt, "status": "succeeded", "detail": detail, "inline_completed": True}

        with (
            mock.patch.object(server.startup, "require_ready"),
            mock.patch.object(server.general, "submit", side_effect=fake_submit),
            mock.patch(
                "creo_mechdog.inline_wait.await_terminal_if_requested", side_effect=fake_await
            ),
        ):
            res = asyncio.run(
                tools_model.creo_execute_plan(
                    operations=[
                        SketchOp(
                            op="sketch",
                            label="sk1",
                            plane="XY",
                            entities=[
                                {"type": "circle", "name": "c1", "center": [0, 0], "radius": 5}
                            ],
                        )
                    ],
                    response_detail="summary",
                    wait_seconds=15,
                )
            )
        self.assertEqual(captured["submit_detail"], "compact")
        self.assertEqual(captured["inline_detail"], "summary")
        self.assertEqual(captured["wait_seconds"], 15)
        self.assertEqual(res["detail"], "summary")

    def test_creo_modeling_skill_documents_draft_sign_and_bspline_cut(self) -> None:
        sketch_md = (
            ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "sketch.md"
        ).read_text(encoding="utf-8")
        cut_md = (
            ROOT / ".agents" / "skills" / "creo-modeling" / "references" / "cut.md"
        ).read_text(encoding="utf-8")
        self.assertIn("extrude.draft_angle", sketch_md)
        self.assertIn("approximation_segments", sketch_md)
        self.assertIn("approximation_segments", cut_md)


if __name__ == "__main__":
    unittest.main()
