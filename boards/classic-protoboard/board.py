"""Classic protoboards: a grid of plated holes on the 0.1-inch pitch, lettered and
numbered on both faces, with an edge pad on both faces at the end of each inner row and
an M2 hole in each corner. One function; each size is a call.

The edge pad and the logo are KiCad-Master-Lib footprints, read from its submodule at
lib/KiCad-Master-Lib. `just generate` writes each size into its folder here.
"""

import re
from pathlib import Path
from string import ascii_uppercase

from pkidl import Board
from pkidl.footprint import Placement, place

KMLIB = Path(__file__).resolve().parents[2] / "lib" / "KiCad-Master-Lib" / "kmlib-local" / "footprints"
EDGE_PAD = ("KMLib_Proto:Oblong_EdgePad_SMD_3.0x1.5mm",
            KMLIB / "KMLib_Proto.pretty" / "Oblong_EdgePad_SMD_3.0x1.5mm.kicad_mod")
# KiCad's MountingHole_2.2mm_M2, with its reference hidden. Its library is protokit's
# own: under KiCad's name, DRC would compare it with KiCad's footprint and report the
# hidden reference as a difference.
HOLE = ("protokit:MountingHole_2.2mm_M2", """\
(footprint "MountingHole_2.2mm_M2" (layer "F.Cu")
  (descr "Mounting Hole 2.2mm, no annular, M2")
  (tags "mounting hole 2.2mm no annular m2")
  (property "Reference" "REF**" (at 0 -3.2 0) (layer "F.SilkS") (hide yes)
    (effects (font (size 1 1) (thickness 0.15))))
  (property "Value" "MountingHole_2.2mm_M2" (at 0 3.2 0) (layer "F.Fab") (hide yes)
    (effects (font (size 1 1) (thickness 0.15))))
  (attr exclude_from_pos_files exclude_from_bom)
  (fp_circle (center 0 0) (end 2.2 0) (stroke (width 0.15) (type solid)) (fill no) (layer "Cmts.User"))
  (fp_circle (center 0 0) (end 2.45 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
  (pad "" np_thru_hole circle (at 0 0) (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask")))
""")

PITCH = 2.54
HOLE_PAD, HOLE_DRILL = 2.0, 1.0  # each grid hole's copper and drill
CORNER = 2.6  # a mounting hole's centre, in from both edges at a corner
EDGE_PAD_IN = 2.0  # an edge pad's centre, in from its edge
EDGE_PAD_HALF = 3.048 / 2  # half the edge pad's length, across the edge
LETTERS_IN = 1.53  # the column letters' centres, in from the top and bottom edges
NUMBER_SIZE = 0.8  # the row numbers' height: the boards' smallest text


def artwork_centre(footprint: Path) -> tuple[float, float]:
    """The centre of a logo footprint's silkscreen artwork, from its origin: the logo is
    placed so that its artwork, not its origin, is at the board's centre."""
    pts = [(float(x), float(y)) for poly in re.findall(r'\(fp_poly(.*?)\(layer "F\.SilkS"\)',
                                                       footprint.read_text(), re.S)
           for x, y in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", poly)]
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def protoboard(name: str, rows: int, cols: int, width: float, height: float,
               logo: str) -> Board:
    b = Board(name=name)
    b.outline_rounded_rect(0, 0, width, height, 0)
    x0 = (width - (cols - 1) * PITCH) / 2
    y0 = (height - (rows - 1) * PITCH) / 2
    xs = [x0 + c * PITCH for c in range(cols)]
    ys = [y0 + r * PITCH for r in range(rows)]

    for x in xs:
        for y in ys:
            b.via((x, y), HOLE_PAD, HOLE_DRILL, "", tented=False)

    def fp(which: tuple[str, Path | str], ref: str, x: float, y: float, back: bool = False) -> None:
        lib_id, footprint = which
        b.footprint(place(footprint, Placement(lib_id, ref, "", x, y, back=back, board_only=True)))

    for i, (x, y) in enumerate([(CORNER, CORNER), (width - CORNER, CORNER),
                                (CORNER, height - CORNER), (width - CORNER, height - CORNER)]):
        fp(HOLE, f"H{i + 1}", x, y)

    inner = ys[1:-1]  # the first and last rows run past the mounting holes
    n = 0
    for back in (False, True):
        for y in inner:
            for x in (EDGE_PAD_IN, width - EDGE_PAD_IN):
                n += 1
                fp(EDGE_PAD, f"EP{n}", x, y, back=back)

    logo_path = KMLIB / "KMLib_Aesthetic.pretty" / f"{logo}.kicad_mod"
    cx, cy = artwork_centre(logo_path)
    fp((f"KMLib_Aesthetic:{logo}", logo_path), "LOGO1", width / 2 - cx, height / 2 - cy)

    # A row number sits midway between the edge pad and the grid's outer hole.
    number_in = (EDGE_PAD_IN + EDGE_PAD_HALF + xs[0] - HOLE_PAD / 2) / 2
    for silk in ("F.SilkS", "B.SilkS"):
        for c, x in enumerate(xs):
            for y in (LETTERS_IN, height - LETTERS_IN):
                b.text(ascii_uppercase[c % 26], (x, y), layer=silk)  # past Z: A, B again, as the originals
        for r, y in enumerate(inner, start=1):
            b.text(f"{r:02d}", (number_in, y), layer=silk, size=NUMBER_SIZE, angle=270)
            b.text(f"{r:02d}", (width - number_in, y), layer=silk, size=NUMBER_SIZE, angle=90)
    return b


# Each size, by the folder it is written to.
boards = {
    "6x28": protoboard("classic-protoboard_6x28", 6, 28, 80, 20, "FAST-Logo-Large"),
    "10x24": protoboard("classic-protoboard_10x24", 10, 24, 70, 30, "FAST-Logo-XLarge"),
    "14x20": protoboard("classic-protoboard_14x20", 14, 20, 60, 40, "FAST-Logo-XXXLarge"),
    "18x24": protoboard("classic-protoboard_18x24", 18, 24, 70, 50, "FAST-Logo-XXXLarge"),
}
