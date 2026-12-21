"""Write the board files of every item generated with pkidl, and the boards' fp-lib-tables.

    uv run python scripts/generate.py
    uv run python scripts/generate.py --drawn-tables   # rewrite the drawn boards' fp-lib-tables

An item whose item.yaml says `source: pkidl` holds a board.py that defines `boards`, each
board by the folder it is written to, and <item>.kicad_pro, the design rules its boards
share. Each board is written as <item>/<folder>/<board>.kicad_pcb, with a copy of those
rules as <board>.kicad_pro beside it, and an fp-lib-table naming the libraries the board
links to (lib_table). The written files are not committed: the item's
.gitignore keeps them out. A folder holding a board that board.py no longer makes stops
the run, so that no stale board is checked or released; remove it by hand.
"""

import json
import os
import re
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import load  # noqa: E402

KMLIB = Path("lib") / "KiCad-Master-Lib" / "kmlib-local" / "footprints"


def lib_table(pcb: Path, root: Path) -> str | None:
    """The fp-lib-table of *pcb*'s project: each library the board links to, so that DRC
    checks every footprint against its library. KiCad-Master-Lib's are found through the
    lib/ submodule relative to ${KIPRJMOD}, the rest in KiCad's own footprint libraries.
    A `protokit:` one-off has no library and is left out. None for a board that links to
    no library."""
    libs = sorted(set(re.findall(r'\(footprint "([^":]+):', pcb.read_text())) - {"protokit"})
    if not libs:
        return None
    rel = Path(os.path.relpath(root.resolve() / KMLIB, pcb.parent.resolve())).as_posix()

    def row(n):
        if n.startswith("KMLib_"):
            uri, descr = f"${{KIPRJMOD}}/{rel}/{n}.pretty", "KiCad-Master-Lib, the lib/ submodule"
        else:
            uri, descr = f"${{KICAD10_FOOTPRINT_DIR}}/{n}.pretty", "KiCad's own library"
        return f'\t(lib (name "{n}")(type "KiCad")(uri "{uri}")(options "")(descr "{descr}"))\n'

    return "(fp_lib_table\n\t(version 7)\n" + "".join(row(n) for n in libs) + ")\n"


def generate(root: Path) -> list[Path]:
    items, errors = load(root)
    if errors:
        raise SystemExit("item.yaml errors; run `just check`:\n" + "\n".join(errors))
    written = []
    for d, item in items:
        if item.get("source") != "pkidl":
            continue
        boards = runpy.run_path(str(d / "board.py")).get("boards")
        if not isinstance(boards, dict) or not boards:
            raise SystemExit(f"{d / 'board.py'}: defines no `boards`, each board by its folder")
        unknown = sorted(set(item.get("unreleased", [])) - boards.keys())
        if unknown:
            raise SystemExit(f"{d / 'item.yaml'}: unreleased names {', '.join(unknown)}, "
                             "which board.py does not make")
        stale = sorted(p.relative_to(root).as_posix() for p in d.glob("*/*.kicad_pcb")
                       if p.parent.name not in boards
                       or p.name != f"{boards[p.parent.name].name}.kicad_pcb")
        if stale:
            raise SystemExit("boards board.py no longer makes; remove them:\n" + "\n".join(stale))
        project = json.loads((d / f"{item['name']}.kicad_pro").read_text())
        for folder, board in boards.items():
            out = d / folder
            out.mkdir(exist_ok=True)
            pcb = board.write(out / f"{board.name}.kicad_pcb")
            written.append(pcb)
            table = lib_table(pcb, root)
            if table:
                (out / "fp-lib-table").write_text(table)
            else:
                (out / "fp-lib-table").unlink(missing_ok=True)
            project["meta"]["filename"] = f"{board.name}.kicad_pro"
            (out / f"{board.name}.kicad_pro").write_text(json.dumps(project, indent=2) + "\n")
    return written


def drawn_tables(root: Path) -> list[Path]:
    """Write the fp-lib-table of each drawn board, which is committed (lib_table)."""
    items, errors = load(root)
    if errors:
        raise SystemExit("item.yaml errors; run `just check`:\n" + "\n".join(errors))
    written = []
    for d, item in items:
        if item["kind"] != "board" or item.get("source") == "pkidl":
            continue
        for pcb in sorted(d.rglob("*.kicad_pcb")):
            table = lib_table(pcb, root)
            if table:
                (pcb.parent / "fp-lib-table").write_text(table)
                written.append(pcb.parent / "fp-lib-table")
            else:
                (pcb.parent / "fp-lib-table").unlink(missing_ok=True)
    return written


def main(root: Path = Path("."), argv: list[str] | None = None) -> int:
    run = drawn_tables if argv == ["--drawn-tables"] else generate
    if argv not in (None, [], ["--drawn-tables"]):
        raise SystemExit(f"usage: generate.py [--drawn-tables], not {' '.join(argv)}")
    for p in run(root):
        print(f"wrote {p.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
