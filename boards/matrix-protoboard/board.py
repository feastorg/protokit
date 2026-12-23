"""Matrix protoboards: a grid of plated holes on the 0.1-inch pitch with a spiked pad
between every two neighbouring holes and at the centre of every four, so that a drop of
solder joins neighbours into tracks. Each size comes in two pad sets:

- two-sided: every hole ringed 1.4 mm and every pad on both faces;
- one-sided: the pads and 1.4 mm rings on the front only; on the back each hole has a
  1.1 mm ring in a 2.2 mm mask opening, in a copper plane (no net) that a drop of solder
  joins it to: a ground plane under the whole board.

Both are lettered and numbered on the front, lettered on the back, with an edge pad on
the front at the end of each inner row and an M2 hole in each corner. The unit cell is a
reference sheet of the pattern, three holes square in each pad set; it is not released.

The footprints are KiCad-Master-Lib's, read from its submodule at lib/KiCad-Master-Lib.
`just generate` writes each board into its folder here.
"""

import math
import re
from pathlib import Path
from string import ascii_uppercase

from pkidl import Board
from pkidl.footprint import Placement, place
from pkidl.sexpr import Sym, dumps

KMLIB = Path(__file__).resolve().parents[2] / "lib" / "KiCad-Master-Lib" / "kmlib-local" / "footprints"


def kml(lib: str, name: str) -> tuple[str, Path]:
    return f"{lib}:{name}", KMLIB / f"{lib}.pretty" / f"{name}.kicad_mod"


EDGE_PAD = kml("KMLib_Proto", "Oblong_EdgePad_SMD_3.0x1.5mm")
LOGO = kml("KMLib_Aesthetic", "OSHW_Logo_4mm")
PADS = {  # hole, pad between two holes, pad at the centre of four
    "two-sided": (kml("KMLib_Proto", "Matrix_TH_0.8mm"), kml("KMLib_Proto", "Matrix_PadBetween_Spiked"),
                  kml("KMLib_Proto", "Matrix_CenterPad_Spiked")),
    "one-sided": (kml("KMLib_Proto", "Matrix_TH_0.8mm_ThinBack"), kml("KMLib_Proto", "Matrix_PadBetween_Spiked_OneSide"),
                  kml("KMLib_Proto", "Matrix_CenterPad_Spiked_OneSide")),
}
# KiCad's MountingHole_2.2mm_M2, with its reference hidden, as on the classic boards.
HOLE = ("MountingHole:MountingHole_2.2mm_M2", """\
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
CORNER = 2.6  # a mounting hole's centre, in from both edges at a corner
EDGE_PAD_IN = 2.4  # an edge pad's centre, in from its edge
EDGE_PAD_HALF = 3.048 / 2  # half the edge pad's length, across the edge
HOLE_PAD_HALF = 0.7  # half a hole's front ring
LETTERS_IN = 1.53  # the column letters' centres, in from the top and bottom edges
TEXT = 0.8  # the boards' smallest text: row numbers and the back's notes
NOTE_PITCH = 1.3  # between the back's lines of notes, centre to centre
LOGO_IN = 2.12  # the back logo's centre, in from the right edge
PLANE_GAP = 0.2  # the one-sided back plane's gap to each back ring


def placed_centre(footprint: Path, layer: str, rot: float, back: bool) -> tuple[float, float]:
    """Where the centre of a footprint's *layer* artwork lands, from the footprint's
    position, when it is placed at *rot* on the front or *back*."""
    # The footprint's children as placed: flipped if on the back, not yet turned.
    text = dumps(place(footprint, Placement("x:x", "X", "", 0, 0, rot=rot, back=back)))
    pts = []
    for poly in re.findall(r"\(fp_poly(.*?)\(layer \"" + re.escape(layer) + '"', text, re.S):
        pts += [(float(x), float(y)) for x, y in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", poly)]
    if not pts:
        raise ValueError(f"{footprint.name}: no {layer} artwork")
    cx = (min(x for x, _ in pts) + max(x for x, _ in pts)) / 2
    cy = (min(y for _, y in pts) + max(y for _, y in pts)) / 2
    a = math.radians(rot)  # KiCad turns a child at (x, y) by rot, counterclockwise on screen
    return cx * math.cos(a) + cy * math.sin(a), -cx * math.sin(a) + cy * math.cos(a)


def grid(b: Board, pads: str, xs: list[float], ys: list[float]) -> None:
    """The holes at xs x ys, a pad between each two neighbours and at each centre of four."""
    hole, between, centre = PADS[pads]
    n = 0

    def fp(which: tuple[str, Path], x: float, y: float, rot: float = 0) -> None:
        nonlocal n
        n += 1
        b.footprint(place(which[1], Placement(which[0], f"M{n}", "", x, y, rot=rot, board_only=True)))

    for y in ys:
        for x in xs:
            fp(hole, x, y)
    for y in ys:  # between two holes in a row
        for x in xs[:-1]:
            fp(between, x + PITCH / 2, y)
    for x in xs:  # between two holes in a column
        for y in ys[:-1]:
            fp(between, x, y + PITCH / 2, 90)
    for y in ys[:-1]:
        for x in xs[:-1]:
            fp(centre, x + PITCH / 2, y + PITCH / 2)


def protoboard(pads: str, rows: int, cols: int, width: float, height: float) -> Board:
    side = {"two-sided": "twoside", "one-sided": "oneside"}[pads]
    b = Board(name=f"matrix-protoboard_{rows}x{cols}_{side}")
    b.outline_rounded_rect(0, 0, width, height, 0)
    x0 = (width - (cols - 1) * PITCH) / 2
    y0 = (height - (rows - 1) * PITCH) / 2
    xs = [x0 + c * PITCH for c in range(cols)]
    ys = [y0 + r * PITCH for r in range(rows)]
    grid(b, pads, xs, ys)

    def fp(which: tuple[str, Path | str], ref: str, x: float, y: float, rot: float = 0,
           back: bool = False) -> None:
        lib_id, footprint = which
        b.footprint(place(footprint, Placement(lib_id, ref, "", x, y, rot=rot, back=back, board_only=True)))

    for i, (x, y) in enumerate([(CORNER, CORNER), (width - CORNER, CORNER),
                                (CORNER, height - CORNER), (width - CORNER, height - CORNER)]):
        fp(HOLE, f"H{i + 1}", x, y)

    inner = ys[1:-1]  # the first and last rows run past the mounting holes
    for i, (x, y) in enumerate((x, y) for y in inner for x in (EDGE_PAD_IN, width - EDGE_PAD_IN)):
        fp(EDGE_PAD, f"EP{i + 1}", x, y)

    # The back: the OSHW logo in the right margin, the notes in the left one.
    cx, cy = placed_centre(LOGO[1], "B.SilkS", 270, back=True)
    fp(LOGO, "LOGO1", width - LOGO_IN - cx, height / 2 - cy, rot=270, back=True)
    notes = ["Matrix protoboard", f"{cols}x{rows}, {PITCH} mm",
             "Two-sided" if pads == "two-sided" else "One-sided, GND"]
    first = (x0 - HOLE_PAD_HALF) / 2 - (len(notes) - 1) * NOTE_PITCH / 2
    for i, note in enumerate(notes):
        b.text(note, (first + i * NOTE_PITCH, height / 2), layer="B.SilkS", size=TEXT, angle=90)

    # A row number sits midway between the edge pad and the grid's outer hole.
    number_in = (EDGE_PAD_IN + EDGE_PAD_HALF + x0 - HOLE_PAD_HALF) / 2
    for r, y in enumerate(inner, start=1):
        b.text(f"{r:02d}", (number_in, y), size=TEXT, angle=270)
        b.text(f"{r:02d}", (width - number_in, y), size=TEXT, angle=90)
    for silk in ("F.SilkS", "B.SilkS"):
        for c, x in enumerate(xs):
            for y in (LETTERS_IN, height - LETTERS_IN):
                b.text(ascii_uppercase[c % 26], (x, y), layer=silk)

    if pads == "one-sided":
        # The plane: no net, so it keeps its islands; pkidl's pour would remove them. It
        # keeps 0.2 mm from each back ring, as the hand-drawn plane did, and the family's
        # copper-to-edge clearance from the outline.
        b.zone("", "B.Cu", [(0, 0), (width, 0), (width, height), (0, height)],
               clearance=PLANE_GAP, min_thickness=0.15, solid=True)
        fill = next(c for c in b.items[-1] if isinstance(c, list) and c[0] == Sym("fill"))
        mode = next(c for c in fill if isinstance(c, list) and c[0] == Sym("island_removal_mode"))
        mode[1] = Sym("1")
    return b


def unit_cell() -> Board:
    """Three holes square of each pad set, side by side, on a board of their own."""
    b = Board(name="matrix-protoboard-unitcell")
    side = 3 * PITCH  # each patch's span, a pitch past its outer holes
    gap = PITCH
    b.outline_rounded_rect(0, 0, 2 * side + gap, side + 2 * PITCH, 0)
    for i, pads in enumerate(("two-sided", "one-sided")):
        left = i * (side + gap)
        grid(b, pads, [left + PITCH * (c + 0.5) for c in range(3)], [PITCH * (r + 1.5) for r in range(3)])
        b.text(pads.capitalize(), (left + side / 2, PITCH / 2), size=TEXT)
    return b


SIZES = [(6, 28, 80, 20), (10, 24, 70, 30), (14, 20, 60, 40), (18, 24, 70, 50)]
# Each board, by the folder it is written to.
boards = {f"{rows}x{cols}-{side}": protoboard(pads, rows, cols, w, h)
          for rows, cols, w, h in SIZES
          for pads, side in (("two-sided", "twoside"), ("one-sided", "oneside"))}
boards["unitcell"] = unit_cell()
