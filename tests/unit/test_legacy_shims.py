"""DEV-134: console entry point and root compatibility shim deprecation warnings."""

from __future__ import annotations

import importlib
import runpy
import sys
import tomllib
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SHIMS = ("airfoil", "profile_checks", "schema", "capabilities", "seeds", "bridge", "server")
SCRIPT_ONLY_SHIMS = ("seeds", "bridge", "server")


class ConsoleEntryTests(unittest.TestCase):
    def test_pyproject_exposes_creo_mechdog_script(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(
            project["project"]["scripts"]["creo-mechdog"], "creo_mechdog.__main__:main"
        )

    def test_console_entry_reports_main_module_as_runtime_entry(self):
        module = importlib.import_module("creo_mechdog.__main__")
        self.assertTrue(callable(module.main))
        with patch.object(module, "_server_main") as server_main:
            module.main()
        server_main.assert_called_once()
        self.assertEqual(Path(server_main.call_args.kwargs["entry_file"]), Path(module.__file__))


class ShimWarningTests(unittest.TestCase):
    def test_importing_each_shim_warns_once_and_keeps_exports(self):
        for name in SHIMS:
            with self.subTest(shim=name):
                sys.modules.pop(name, None)
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always", DeprecationWarning)
                    legacy = importlib.import_module(name)
                    implementation = importlib.import_module(f"creo_mechdog.{name}")
                messages = [
                    str(item.message)
                    for item in caught
                    if issubclass(item.category, DeprecationWarning)
                ]
                self.assertEqual(len(messages), 1, messages)
                self.assertIn(f"creo_mechdog.{name}", messages[0])
                if name not in SCRIPT_ONLY_SHIMS:
                    self.assertEqual(Path(legacy.__file__).resolve(), ROOT / f"{name}.py")
                    public = {key for key in vars(implementation) if not key.startswith("_")}
                    self.assertEqual(set(legacy.__all__), public)

    def test_running_shims_as_scripts_emits_no_deprecation_warning(self):
        targets = {
            "seeds": ("creo_mechdog.seeds", "main", lambda: 0),
            "bridge": ("creo_mechdog.bridge", "main", lambda: None),
            "server": ("creo_mechdog.server", "main", lambda: None),
        }
        for name, (module_name, attribute, replacement) in targets.items():
            with self.subTest(shim=name):
                module = importlib.import_module(module_name)
                with patch.object(module, attribute, replacement):
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always", DeprecationWarning)
                        try:
                            runpy.run_path(str(ROOT / f"{name}.py"), run_name="__main__")
                        except SystemExit as exit_signal:
                            self.assertEqual(exit_signal.code, 0)
                messages = [
                    str(item.message)
                    for item in caught
                    if issubclass(item.category, DeprecationWarning)
                ]
                self.assertEqual(messages, [])


if __name__ == "__main__":
    unittest.main()
