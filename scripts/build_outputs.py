"""Build every released item's fab outputs: gerbers and drill files, one zip per board.

    python3 scripts/build_outputs.py          # into build/outputs/
    python3 scripts/build_outputs.py --list   # the boards, as JSON for docs.yml

Every board (.kicad_pcb) in an item folder whose item.yaml does not say
`release: false`, outside the folders its `unreleased` names, is exported with kicad-cli
($KICAD_CLI overrides the command):
gerbers of LAYERS, the same set for every board (all are two-layer), and Excellon drill
files with plated and unplated holes apart. Copper zones are refilled first, and
silkscreen is clipped where the mask opens. A board's own plot settings are not used:
some select copper and silkscreen only. A board missing a required gerber, or whose
outline gerber draws nothing, is refused, as are two boards with the same file name.
Each board's files are zipped as build/outputs/<board>.zip, with fixed timestamps so
the same files make the same zip, and build/outputs/MANIFEST.txt lists each zip and
what is in it.

--list builds nothing and prints the same boards, each with whether the docs make it an
interactive BOM: a widget's parts are soldered from one, and a prototyping board has none.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import load  # noqa: E402
from kicad_check import TIMEOUT, kicad_cli  # noqa: E402

OUTPUTS = Path("build") / "outputs"
LAYERS = ["F.Cu", "B.Cu", "F.Paste", "B.Paste", "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "Edge.Cuts"]
# The gerbers a fab cannot do without, by their X2 file function: a board may name its
# layers (grid-smt's copper is "Front" and "Back"), and its file names follow.
REQUIRED = ["Copper,L1,Top", "Copper,L2,Bot", "Soldermask,Top", "Soldermask,Bot", "Paste,Top", "Paste,Bot",
            "Legend,Top", "Legend,Bot", "Profile"]
FILE_FUNCTION = re.compile(r"%TF\.FileFunction,([^*]*)\*%")
STAMP = (1980, 1, 1, 0, 0, 0)  # zip's earliest date: the same files make the same zip


def released(root: Path) -> list[tuple[Path, dict]]:
    """Every board in a released item's folder, with its item."""
    items, errors = load(root)
    if errors:
        raise SystemExit("item.yaml errors; run `just check`:\n" + "\n".join(errors))
    found = []
    for d, item in items:
        if not item.get("release", True):
            continue
        held = set(item.get("unreleased", []))
        for f in sorted(d.rglob("*.kicad_pcb")):
            if not any(part.startswith(".") for part in f.relative_to(root).parts) \
                    and f.relative_to(d).parts[0] not in held:
                found.append((f, item))
    return found


def boards(root: Path) -> list[Path]:
    return [board for board, _ in released(root)]


def listing(root: Path) -> list[dict]:
    """The boards as bread-infra's kibot-docs.yml takes them."""
    return [{"path": board.relative_to(root).as_posix(), "ibom": item["kind"] == "widget"}
            for board, item in released(root)]


def run(args: list[str], what: str) -> None:
    try:
        r = subprocess.run(kicad_cli() + args, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{what}: kicad-cli took more than {TIMEOUT} s") from None
    if r.returncode != 0:
        raise RuntimeError(f"{what}: kicad-cli failed ({r.returncode}): {r.stderr.strip()[-500:]}")


def export(board: Path, out: Path) -> list[Path]:
    """The board's gerbers and drill files, written into *out*."""
    run(["pcb", "export", "gerbers", "--no-protel-ext", "--check-zones", "--subtract-soldermask",
         "--layers", ",".join(LAYERS), "-o", f"{out}/", str(board)], f"{board.name}: gerbers")
    run(["pcb", "export", "drill", "--excellon-separate-th", "-o", f"{out}/", str(board)], f"{board.name}: drill")
    files = sorted(p for p in out.iterdir() if p.is_file())
    functions = {}
    for f in files:
        if f.suffix == ".gbr":
            m = FILE_FUNCTION.search(f.read_text(errors="replace"))
            if m:
                functions[m.group(1)] = f
    found = {r: next((f for fn, f in functions.items() if fn.startswith(r)), None) for r in REQUIRED}
    missing = [r for r, f in found.items() if f is None]
    if missing or not any(f.suffix == ".drl" for f in files):
        raise RuntimeError(f"{board.name}: kicad-cli wrote no {'; '.join(missing) or 'drill files'}: "
                           f"{sorted(f.name for f in files)}")
    if "D01*" not in found["Profile"].read_text(errors="replace"):
        raise RuntimeError(f"{board.name}: the board outline (Edge.Cuts) draws nothing")
    return files


def write_zip(path: Path, files: list[Path]) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            info = zipfile.ZipInfo(f.name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes())


def main(root: Path = Path("."), argv: list[str] | None = None) -> int:
    if argv == ["--list"]:
        print(json.dumps(listing(root)))
        return 0
    if argv:
        raise SystemExit(f"usage: build_outputs.py [--list], not {' '.join(argv)}")
    out = root / OUTPUTS
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    manifest = []
    found = boards(root)
    stems = [b.stem for b in found]
    clash = sorted({s for s in stems if stems.count(s) > 1})
    if clash:
        raise SystemExit(f"two boards would make the same zip: {', '.join(clash)}")
    for board in found:
        with tempfile.TemporaryDirectory() as t:
            files = export(board, Path(t))
            write_zip(out / f"{board.stem}.zip", files)
        manifest.append(f"{board.stem}.zip  ({board.relative_to(root).as_posix()})")
        manifest += [f"  {f.name}" for f in files]
    (out / "MANIFEST.txt").write_text("\n".join(manifest) + "\n")
    print(f"{sum(1 for line in manifest if not line.startswith(' '))} boards built into {OUTPUTS}")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
