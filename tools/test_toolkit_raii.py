"""DEV-133 offline check of the shared Toolkit RAII guards.

Compiles tests/native/test_toolkit_raii.cpp against the installed SDK
declarations with substituted allocation/free calls and runs it. It does not
connect Creo, build a worker or create geometry.
Run from the editable installation:
    .venv\\Scripts\\python.exe tools\\test_toolkit_raii.py
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from creo_mechdog.build_support import compiler_setup_script, validate_local_path
from creo_mechdog.paths import SOURCE_PATHS


def main() -> int:
    root = SOURCE_PATHS.resource_root
    settings = json.loads((root / "config.json").read_text(encoding="utf-8-sig"))
    sdk = Path(settings["creo_root"]) / "Common Files/protoolkit/includes"
    directory = root / "build/toolkit_raii_test"
    directory.mkdir(parents=True, exist_ok=True)
    source = root / "tests/native/test_toolkit_raii.cpp"
    stamp = str(time.time_ns())
    executable = directory / f"toolkit_raii_test_{stamp}.exe"
    for path in (sdk, directory, root / "native", source):
        validate_local_path(str(path), "Toolkit RAII test path")
    batch = directory / f"build_{stamp}.cmd"
    batch.write_text(
        "@echo off\n"
        + compiler_setup_script(settings)
        + "\ncl /nologo /std:c++17 /EHsc /W3 /utf-8 "
        + "/DPRO_MACHINE=36 /DPRO_OS=4 /DPRO_USE_VAR_ARGS "
        + f'/I "{sdk}" /I "{root / "native"}" '
        + f'/Fo:"{directory / f"toolkit_raii_test_{stamp}.obj"}" '
        + f'/Fe:"{executable}" "{source}"\n'
        + "exit /b %errorlevel%\n",
        encoding="utf-8",
    )
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    with (directory / "build.log").open("wb") as log:
        built = subprocess.run(
            ["cmd.exe", "/d", "/c", str(batch)],
            cwd=directory,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=120,
            creationflags=flags,
        )
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "build_exit_code": built.returncode,
        "source_sha256": {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (source, root / "native/toolkit_raii.h")
        },
        "toolkit_calls": "substituted; no Creo connection",
        "success": False,
    }
    if built.returncode == 0:
        result = subprocess.run(
            [str(executable)], capture_output=True, timeout=30, creationflags=flags
        )
        report.update(
            exit_code=result.returncode,
            stdout=result.stdout.decode("utf-8", errors="replace"),
            stderr=result.stderr.decode("utf-8", errors="replace"),
            success=result.returncode == 0,
        )
    else:
        report["build_log_tail"] = (directory / "build.log").read_text(
            encoding="utf-8", errors="replace"
        )[-4000:]
    (directory / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
