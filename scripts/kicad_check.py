"""ERC and DRC every item's KiCad projects, against a recorded baseline.

    python3 scripts/kicad_check.py           # check every project against the baseline
    python3 scripts/kicad_check.py --write   # record the baseline from scratch

Every board (.kicad_pcb) in an item folder gets a DRC, and every schematic (.kicad_sch)
an ERC, with kicad-cli; $KICAD_CLI overrides the command. Each run is counted by
severity and violation type, and compared with checks/kicad-baseline.json, which holds
the KiCad version it was measured with and the counts each project is allowed:

- A violation type the baseline lacks fails at any count.
- A count fails once it is more than max(2, 2%) above the baseline in each of three runs.
- KiCad's DRC reports at most 199 violations of a type (499 for clearance), and
  overshoots that ceiling by a varying few from run to run; ERC has no such limit. A DRC
  type whose baseline count is at the ceiling cannot show new violations, so it is not
  guarded: every run lists such types. A guarded count may not reach its ceiling.
- KiCad's counts depend on its version, so a kicad-cli of another version than the
  baseline's is refused.
- A violation that is not a defect is excluded in the project's .kicad_pro, with its
  reason as the exclusion's comment (drc_exclusions or erc_exclusions). It is counted as
  `excluded:<type>`, not under its severity, so excluding something changes the baseline
  and every run lists it. An exclusion without a reason (`unexplained_exclusions`), or
  one that matches no violation (`stale_exclusions`), fails whatever the baseline says.

A project the baseline lacks is measured three times and fails the check. Every run
writes build/kicad-baseline.new.json: the baseline as this run measured it, each project
at the highest count of its runs here. Committing that file from CI's artifact records a
new project, or a change that is meant; a count that fell below its baseline is listed,
so the baseline can be tightened the same way.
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
# KiCad's DRC reports at most this many violations of a type, and overshoots it by a few.
# ERC has no such limit.
CEILING = 199
CEILINGS = {"error:clearance": 499}
# Counts that fail above 0, whatever the baseline holds.
STRICT = ("stale_exclusions", "unexplained_exclusions")
TIMEOUT = 600  # seconds for one kicad-cli run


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


def kicad_version() -> str:
    r = subprocess.run(kicad_cli() + ["version"], capture_output=True, text=True, timeout=TIMEOUT)
    if r.returncode != 0:
        raise RuntimeError(f"kicad-cli version failed ({r.returncode}): {r.stderr.strip()[-500:]}")
    return r.stdout.strip()


def measure(key: str, path: Path) -> dict[str, int]:
    """One ERC or DRC run of *path*: its violations counted by "severity:type", the ones its
    project excludes by "excluded:type", and its exclusions that match nothing or give no
    reason (STRICT)."""
    check = key.rsplit(":", 1)[1]
    with tempfile.TemporaryDirectory() as t:
        report = Path(t) / "report.json"
        # DRC refills the zones first, as the fab outputs are plotted (build_outputs.py).
        cmd = kicad_cli() + (["pcb", "drc", "--refill-zones"] if check == "drc" else ["sch", "erc"])
        cmd += ["--format", "json", "--severity-all", "-o", str(report), str(path)]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"{key}: kicad-cli took more than {TIMEOUT} s") from None
        if r.returncode != 0 or not report.is_file():
            raise RuntimeError(f"{key}: kicad-cli failed ({r.returncode}): {r.stderr.strip()[-500:]}")
        data = json.loads(report.read_text())
    violations = list(data.get("violations", []))
    for sheet in data.get("sheets", []):
        violations += sheet.get("violations", [])
    if check == "drc":
        violations += [dict(v, type="unconnected_items") for v in data.get("unconnected_items", [])]
    live = [v for v in violations if not v.get("excluded")]
    # ERC also lists an exclusion that matches nothing, as excluded, beside the live
    # violation it was meant for; DRC drops it.
    shadowed = {(v["type"], items(v)) for v in live}
    excluded = [v for v in violations if v.get("excluded") and (v["type"], items(v)) not in shadowed]
    counts = Counter(f"{v['severity']}:{v['type']}" for v in live if v["type"] != "unconnected_items")
    counts.update(f"excluded:{v['type']}" for v in excluded)
    if check == "drc":
        counts["unconnected"] = sum(1 for v in live if v["type"] == "unconnected_items")
    recorded = exclusions(check, path)
    if len(recorded) > len(excluded):
        counts["stale_exclusions"] = len(recorded) - len(excluded)
    unexplained = sum(1 for _, reason in recorded if not reason.strip())
    if unexplained:
        counts["unexplained_exclusions"] = unexplained
    return dict(sorted(counts.items()))


def items(v: dict) -> tuple[str, ...]:
    return tuple(sorted(i.get("uuid", "") for i in v.get("items", [])))


def exclusions(check: str, path: Path) -> list[tuple[str, str]]:
    """The exclusions *path*'s .kicad_pro records for *check*, as (key, reason): KiCad writes
    each as a [key, comment] pair, and reads a bare key as one without a comment."""
    project = path.with_suffix(".kicad_pro")
    if not project.is_file():
        return []
    data = json.loads(project.read_text())
    found = (data.get("board", {}).get("design_settings", {}).get("drc_exclusions", [])
             if check == "drc" else data.get("erc", {}).get("erc_exclusions", []))
    return [(e[0], e[1] if len(e) > 1 else "") if isinstance(e, list) else (e, "") for e in found]


def highest(runs: list[dict[str, int]]) -> dict[str, int]:
    keys = sorted({k for r in runs for k in r})
    return {k: max(r.get(k, 0) for r in runs) for k in keys}


def ceiling(key: str, k: str) -> int | None:
    """KiCad's report limit for violation type *k* in project *key*: DRC types only."""
    if not key.endswith(":drc") or k == "unconnected" or k in STRICT:
        return None
    return CEILINGS.get(k, CEILING)


def allowed(base: int, cap: int | None = None) -> int:
    """The highest count a type with *base* in the baseline may reach, below its ceiling
    *cap* if it has one: a type the baseline lacks may not appear at all."""
    limit = base + max(2, math.ceil(base * 0.02)) if base else 0
    return min(limit, cap - 1) if cap else limit


def unguarded(key: str, baseline: dict[str, int]) -> list[str]:
    """The types whose baseline count is at KiCad's report ceiling."""
    return sorted(k for k, n in baseline.items() if ceiling(key, k) and n >= ceiling(key, k))


def over(key: str, baseline: dict[str, int], counts: dict[str, int]) -> dict[str, tuple[int, int]]:
    """Each guarded count above what the baseline allows, as (baseline, count)."""
    ceilinged = set(unguarded(key, baseline))
    return {k: (baseline.get(k, 0), n) for k, n in counts.items()
            if k not in ceilinged and n > (0 if k in STRICT else allowed(baseline.get(k, 0), ceiling(key, k)))}


def check_project(key, baseline, run, runs=RUNS):
    """(problems, measured runs) for one project: what stays over the baseline in *runs* runs."""
    first = run()
    found = over(key, baseline, first)
    measured = [first]
    while found and len(measured) < runs:
        measured.append(run())
        found = {k: v for k, v in found.items() if over(key, baseline, measured[-1]).get(k)}
    lowest = {k: min(m.get(k, 0) for m in measured) for k in found}
    problems = [f"{key}: {k} is {lowest[k]} in every one of {len(measured)} runs, the baseline has "
                f"{found[k][0]} and allows {0 if k in STRICT else allowed(found[k][0], ceiling(key, k))}"
                for k in sorted(found)]
    return problems, measured


def main(argv: list[str], root: Path = Path("."), run_one=measure, version=kicad_version) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--write", action="store_true", help="record the baseline from scratch")
    args = p.parse_args(argv)
    found = projects(root)
    path = root / BASELINE
    stored = {} if args.write or not path.is_file() else json.loads(path.read_text())
    baseline = stored.get("projects", {})
    kicad = version()
    if stored and stored.get("kicad") != kicad:
        print(f"{BASELINE} was measured with KiCad {stored.get('kicad')}, and kicad-cli is {kicad}: "
              f"counts differ between versions, so record the baseline with that version",
              file=sys.stderr)
        return 1

    new, problems, notes = {}, [], []
    for key in sorted(set(baseline) - set(found)):
        problems.append(f"{key}: in the baseline, but no such project")
    for key, f in found.items():
        if key not in baseline:
            new[key] = highest([run_one(key, f) for _ in range(RUNS)])
            if not args.write:
                problems.append(f"{key}: not in the baseline; measured into {NEW_BASELINE}")
            continue
        found_problems, measured = check_project(key, baseline[key], lambda f=f, key=key: run_one(key, f))
        problems += found_problems
        new[key] = highest(measured)
        notes += [f"{key}: {k} {n}, each with its reason in the .kicad_pro"
                  for k, n in new[key].items() if k.startswith("excluded:")]
        ceilinged = unguarded(key, baseline[key])
        for k in sorted((set(baseline[key]) | set(new[key])) - set(ceilinged)):
            base, now = baseline[key].get(k, 0), new[key].get(k, 0)
            if now != base:
                notes.append(f"{key}: {k} {base} -> {now}" + (" (below the baseline)" if now < base else ""))
        for k in ceilinged:
            now = new[key].get(k, 0)
            if now < ceiling(key, k):
                notes.append(f"{key}: {k} was at KiCad's report ceiling ({baseline[key][k]}) and is now "
                             f"{now}, below it: commit the artifact to guard it")
            else:
                notes.append(f"{key}: {k} is at KiCad's report ceiling ({baseline[key][k]}) and is not guarded")

    text = json.dumps({"kicad": kicad, "projects": dict(sorted(new.items()))}, indent=1, sort_keys=True) + "\n"
    (root / NEW_BASELINE).parent.mkdir(parents=True, exist_ok=True)
    (root / NEW_BASELINE).write_text(text)
    if args.write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    for line in notes:
        print(line)
    for line in problems:
        print(line, file=sys.stderr)
    print(f"{len(found)} projects checked with KiCad {kicad}, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
