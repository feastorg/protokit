"""Write the board files of every item generated with pkidl, and the library tables.

    uv run python scripts/generate.py
    uv run python scripts/generate.py --drawn-tables   # rewrite the drawn items' library tables

An item whose item.yaml says `source: pkidl` holds a board.py that defines `boards`, each
board by the folder it is written to, and <item>.kicad_pro, the design rules its boards
share. Each board is written as <item>/<folder>/<board>.kicad_pcb, with a copy of those
rules as <board>.kicad_pro beside it, and an fp-lib-table naming the libraries the board
links to (lib_table). The written files are not committed: the item's
.gitignore keeps them out. A folder holding a board that board.py no longer makes stops
the run, so that no stale board is checked or released; remove it by hand.

A drawn item commits its tables: each drawn board's fp-lib-table (lib_table), and the
sym-lib-table of each drawn item's schematic (sym_table). pkidl writes no schematic.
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
KMLIB_SYMBOLS = Path("lib") / "KiCad-Master-Lib" / "kmlib-local" / "symbols"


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


def sym_table(sch: Path, root: Path) -> str | None:
    """The sym-lib-table of *sch*'s project: each library its symbols come from, so that
    ERC checks every symbol against its library. A library kept in the project folder as
    <name>.kicad_sym is found through ${KIPRJMOD}, KiCad-Master-Lib's through the lib/
    submodule relative to ${KIPRJMOD}, the rest in KiCad's own symbol libraries. None for a
    schematic with no symbol from a library."""
    libs = sorted(set(re.findall(r'\(lib_id "([^":]+):', sch.read_text())))
    if not libs:
        return None
    rel = Path(os.path.relpath(root.resolve() / KMLIB_SYMBOLS, sch.parent.resolve())).as_posix()

    def row(n):
        if (sch.parent / f"{n}.kicad_sym").is_file():
            uri, descr = f"${{KIPRJMOD}}/{n}.kicad_sym", "the project's own library"
        elif n.startswith("KMLib_"):
            uri, descr = f"${{KIPRJMOD}}/{rel}/{n}.kicad_sym", "KiCad-Master-Lib, the lib/ submodule"
        else:
            uri, descr = f"${{KICAD10_SYMBOL_DIR}}/{n}.kicad_sym", "KiCad's own library"
        return f'\t(lib (name "{n}")(type "KiCad")(uri "{uri}")(options "")(descr "{descr}"))\n'

    return "(sym_lib_table\n\t(version 7)\n" + "".join(row(n) for n in libs) + ")\n"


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
    """Write the fp-lib-table of each drawn board (lib_table) and the sym-lib-table of each
    drawn item's schematic (sym_table), which are committed. A widget keeps its own
    fp-lib-table: it still links to the libraries it was imported with."""
    items, errors = load(root)
    if errors:
        raise SystemExit("item.yaml errors; run `just check`:\n" + "\n".join(errors))
    drawn = [(d, item) for d, item in items if item.get("source") != "pkidl"]
    hierarchical = [sch.relative_to(root).as_posix() for d, _ in drawn for sch in sorted(d.rglob("*.kicad_sch"))
                    if re.search(r"^\s*\(sheet\s", sch.read_text(), re.MULTILINE)]
    if hierarchical:
        raise SystemExit("schematics with sub-sheets, whose symbols the project's table would also "
                         "have to name; not supported:\n" + "\n".join(hierarchical))
    written = []
    for d, item in drawn:
        for sch in sorted(d.rglob("*.kicad_sch")):
            table = sym_table(sch, root)
            if table:
                (sch.parent / "sym-lib-table").write_text(table)
                written.append(sch.parent / "sym-lib-table")
            else:
                (sch.parent / "sym-lib-table").unlink(missing_ok=True)
        if item["kind"] != "board":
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
