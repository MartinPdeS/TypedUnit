"""Run from the checkout root with mypy and Pyright available."""

import json
import subprocess
import sys

for checker, command, expected in [
    (
        "mypy",
        [
            sys.executable,
            "-m",
            "mypy",
            "--config-file",
            "typechecks/mypy.ini",
            "typechecks/plugin_invalid.py",
        ],
        4,
    ),
    ("pyright", ["pyright", "--pythonpath", sys.executable, "--outputjson"], 3),
]:
    run = subprocess.run(
        [*command, "typechecks/valid.py", "typechecks/invalid.py"], capture_output=True, text=True
    )
    if checker == "pyright":
        errors = [
            item["file"]
            for item in json.loads(run.stdout)["generalDiagnostics"]
            if item["severity"] == "error"
        ]
    else:
        errors = [line.split(":")[0] for line in run.stdout.splitlines() if ": error:" in line]
    if (
        run.returncode != 1
        or len(errors) != expected
        or sum(path.endswith("/invalid.py") for path in errors) != 3
        or (checker == "mypy" and not any(path.endswith("plugin_invalid.py") for path in errors))
    ):
        raise SystemExit(run.stdout + run.stderr)
    print(f"{checker} caught all {expected} expected errors")
