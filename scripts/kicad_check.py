"""ERC and DRC every item's KiCad projects, against a recorded baseline.

    python3 scripts/kicad_check.py           # check every project against the baseline
    python3 scripts/kicad_check.py --write   # record the baseline from scratch

Every board (.kicad_pcb) in an item folder gets a DRC, and every schematic (.kicad_sch)
an ERC, with kicad-cli; $KICAD_CLI overrides the command. Each run is counted by
severity and violation type. checks/kicad-baseline.json holds the counts the
projects are allowed. A type the baseline lacks fails at any count; a count above the
baseline fails once it is more than max(2, 2%) above it, the margin KiCad's own
run-to-run variation needs.

KiCad's counts vary a little between runs of the same file, on another machine more than
on one (matrix 18x24's clearance: 500, then 501 three times), and depend on KiCad's
version: the baseline belongs to the version CI runs. So the baseline records the highest
count of three runs, a count must clear the margin to fail, and it must do so in all
three runs.

A project the baseline lacks is measured and fails the check. Every run writes
build/kicad-baseline.new.json, the baseline with what it measured added; committing
that file from CI's artifact is how a new project gets its baseline.
"""

import argparse
import json
import math
import os
import shlex
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import item_dirs  # noqa: E402

BASELINE = Path("checks") / "kicad-baseline.json"
NEW_BASELINE = Path("build") / "kicad-baseline.new.json"
RUNS = 3


def projects(root: Path) -> dict[str, Path]:
    """Every board and schematic in an item folder, by "<path>:drc" or "<path>:erc"."""
    found = {}
    for d in item_dirs(root):
        for f in sorted(d.rglob("*")):
            if any(part.startswith(".") for part in f.relative_to(root).parts):
                continue
            rel = f.relative_to(root).as_posix()
            if f.suffix == ".kicad_pcb":
                found[f"{rel}:drc"] = f
            elif f.suffix == ".kicad_sch":
                found[f"{rel}:erc"] = f
    return found


def kicad_cli() -> list[str]:
    return shlex.split(os.environ.get("KICAD_CLI", "kicad-cli"))


def measure(key: str, path: Path) -> dict[str, int]:
    """One ERC or DRC run of *path*: its violations counted by "severity:type"."""
    check = key.rsplit(":", 1)[1]
    with tempfile.TemporaryDirectory() as t:
        report = Path(t) / "report.json"
        cmd = kicad_cli() + (["pcb", "drc"] if check == "drc" else ["sch", "erc"])
        cmd += ["--format", "json", "--severity-all", "-o", str(report), str(path)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not report.is_file():
            raise RuntimeError(f"{key}: kicad-cli failed ({r.returncode}): {r.stderr.strip()[-500:]}")
        data = json.loads(report.read_text())
    violations = list(data.get("violations", []))
    for sheet in data.get("sheets", []):
        violations += sheet.get("violations", [])
    counts = Counter(f"{v['severity']}:{v['type']}" for v in violations)
    if check == "drc":
        counts["unconnected"] = len(data.get("unconnected_items", []))
    return dict(sorted(counts.items()))


def highest(runs: list[dict[str, int]]) -> dict[str, int]:
    keys = sorted({k for r in runs for k in r})
    return {k: max(r.get(k, 0) for r in runs) for k in keys}


def allowed(base: int) -> int:
    """The highest count a type with *base* in the baseline may reach: a type the baseline
    lacks may not appear at all."""
    return base + max(2, math.ceil(base * 0.02)) if base else 0


def over(baseline: dict[str, int], counts: dict[str, int]) -> dict[str, tuple[int, int]]:
    """Each count above what the baseline allows, as (baseline, count)."""
    return {k: (baseline.get(k, 0), n) for k, n in counts.items() if n > allowed(baseline.get(k, 0))}


def check_project(key, baseline, run, runs=RUNS):
    """(problems, measured) for one project: what stays over the baseline in *runs* runs."""
    first = run()
    found = over(baseline, first)
    measured = [first]
    while found and len(measured) < runs:
        measured.append(run())
        found = {k: v for k, v in found.items() if over(baseline, measured[-1]).get(k)}
    lowest = {k: min(m.get(k, 0) for m in measured) for k in found}
    return [f"{key}: {k} is {lowest[k]} in every one of {len(measured)} runs, the baseline has "
            f"{found[k][0]} and allows {allowed(found[k][0])}" for k in sorted(found)]


def main(argv: list[str], root: Path = Path("."), run_one=measure) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--write", action="store_true", help="record the baseline from scratch")
    args = p.parse_args(argv)
    found = projects(root)
    path = root / BASELINE
    baseline = {} if args.write or not path.is_file() else json.loads(path.read_text())
    new, problems = dict(baseline), []

    for key in sorted(set(baseline) - set(found)):
        problems.append(f"{key}: in the baseline, but no such project")
        new.pop(key)
    for key, f in found.items():
        if key not in baseline:
            new[key] = highest([run_one(key, f) for _ in range(RUNS)])
            if not args.write:
                problems.append(f"{key}: not in the baseline; measured into {NEW_BASELINE}")
            continue
        problems += check_project(key, baseline[key], lambda f=f, key=key: run_one(key, f))

    text = json.dumps(dict(sorted(new.items())), indent=1, sort_keys=True) + "\n"
    (root / NEW_BASELINE).parent.mkdir(parents=True, exist_ok=True)
    (root / NEW_BASELINE).write_text(text)
    if args.write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    for line in problems:
        print(line, file=sys.stderr)
    print(f"{len(found)} projects checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
