"""Write the board files of every item generated with pkidl.

    uv run python scripts/generate.py

An item whose item.yaml says `source: pkidl` holds a board.py that defines `boards`, each
board by the folder it is written to, and <item>.kicad_pro, the design rules its boards
share. Each board is written as <item>/<folder>/<board>.kicad_pcb, with a copy of those
rules as <board>.kicad_pro beside it. The written files are not committed: the item's
.gitignore keeps them out. A folder holding a board that board.py no longer makes stops
the run, so that no stale board is checked or released; remove it by hand.
"""

import json
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import load  # noqa: E402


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
            written.append(board.write(out / f"{board.name}.kicad_pcb"))
            project["meta"]["filename"] = f"{board.name}.kicad_pro"
            (out / f"{board.name}.kicad_pro").write_text(json.dumps(project, indent=2) + "\n")
    return written


def main(root: Path = Path(".")) -> int:
    for p in generate(root):
        print(f"wrote {p.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
