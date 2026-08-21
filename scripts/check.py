"""Run the complete local and CI release gate."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*command: str) -> None:
    print(f"+ {shlex.join(command)}", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    run("uv", "lock", "--check")
    run("uv", "run", "ruff", "format", "--check", "src", "tests", "scripts")
    run("uv", "run", "ruff", "check", "src", "tests", "scripts")
    run("uv", "run", "mypy", "src")
    run(
        "uv",
        "run",
        "pytest",
        "--cov=sofapilot",
        "--cov-branch",
        "--cov-report=term-missing",
    )

    with tempfile.TemporaryDirectory(prefix="sofapilot-check-") as raw_directory:
        temporary = Path(raw_directory)
        demo_directory = temporary / "demo"
        run(sys.executable, "-m", "sofapilot", "demo", str(demo_directory))
        expected = {
            "straight-door": "found",
            "l-turn": "found",
            "impossible-turn": "no_path",
        }
        for slug, status in expected.items():
            report = json.loads(
                (demo_directory / f"{slug}.report.json").read_text(encoding="utf-8")
            )
            if report["result"]["status"] != status:
                raise RuntimeError(f"{slug}: expected {status}")

        run("uv", "build")
        wheel = ROOT / "dist" / "sofapilot-0.1.0-py3-none-any.whl"
        source = ROOT / "dist" / "sofapilot-0.1.0.tar.gz"
        if not wheel.is_file() or not source.is_file():
            raise RuntimeError("uv build did not create the v0.1.0 wheel and source archive")

        environment = temporary / "wheel-smoke"
        run("uv", "venv", "--python", sys.executable, str(environment))
        python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        console = environment / ("Scripts/sofapilot.exe" if os.name == "nt" else "bin/sofapilot")
        run("uv", "pip", "install", "--python", str(python), str(wheel))
        run(str(console), "--version")
        installed_report = temporary / "installed.report.json"
        run(
            str(console),
            "solve",
            str(ROOT / "examples" / "l-turn.scenario.json"),
            "--json",
            str(installed_report),
        )
        status = json.loads(installed_report.read_text(encoding="utf-8"))["result"]["status"]
        if status != "found":
            raise RuntimeError("installed wheel did not solve the L-turn example")

    print("SofaPilot release gate: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
