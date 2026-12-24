"""The generated matrix protoboards, as #21 accepted them. DRC only fails a count that
rises, so a board that loses its one-sided rings, its back plane or its pads between
the holes would pass it: these tests read each board board.py writes."""

import json
import math
import re
import runpy
import tempfile
import unittest
from pathlib import Path

BOARD_PY = Path(__file__).resolve().parent.parent / "boards" / "matrix-protoboard" / "board.py"
PITCH = 2.54
EDGE_PAD_IN, EDGE_PAD_HALF = 2.4, 3.048 / 2  # an edge pad's centre in from its edge, half its length
RING_HALF = 0.7  # half a hole's front ring
SIZES = {"6x28": (80, 20), "10x24": (70, 30), "14x20": (60, 40), "18x24": (70, 50)}
SETS = {  # the footprints of each pad set: hole, pad between two holes, pad at a centre of four
    "twoside": ("Matrix_TH_0.8mm", "Matrix_PadBetween_Spiked", "Matrix_CenterPad_Spiked"),
    "oneside": ("Matrix_TH_0.8mm_ThinBack", "Matrix_PadBetween_Spiked_OneSide", "Matrix_CenterPad_Spiked_OneSide"),
}


def blocks(text: str, head: str, indent: str = "\t") -> list[str]:
    """Each `(head ...)` item at *indent*, as its text."""
    out = []
    for m in re.finditer(r"\n" + indent + r"\(" + head + r"\b", text):
        start, depth = m.start() + 1 + len(indent), 0
        for j in range(start, len(text)):
            depth += {"(": 1, ")": -1}.get(text[j], 0)
            if depth == 0:
                out.append(text[start:j + 1])
                break
    return out


def at(block: str) -> tuple[float, ...]:
    return tuple(float(v) for v in re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block).groups() if v)


def placed(text: str, name: str) -> list[str]:
    return [b for b in blocks(text, "footprint") if re.match(rf'\(footprint "KMLib_Proto:{name}"', b)]


def font_size(block: str) -> float:
    return float(re.search(r"\(size ([\d.]+) [\d.]+\)", block).group(1))


class MatrixProtoboardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        made = runpy.run_path(str(BOARD_PY))
        cls.tmp = tempfile.TemporaryDirectory()
        cls.boards = {folder: b.write(Path(cls.tmp.name) / f"{b.name}.kicad_pcb").read_text()
                      for folder, b in made["boards"].items()}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def each(self):
        """Each size's board in each pad set: folder, text, pad set, rows, cols, width, height, grid."""
        for size, (width, height) in SIZES.items():
            rows, cols = map(int, size.split("x"))
            x0, y0 = (width - (cols - 1) * PITCH) / 2, (height - (rows - 1) * PITCH) / 2
            xs = [round(x0 + c * PITCH, 4) for c in range(cols)]
            ys = [round(y0 + r * PITCH, 4) for r in range(rows)]
            for side in SETS:
                folder = f"{size}-{side}"
                yield folder, self.boards[folder], side, rows, cols, width, height, xs, ys

    def test_each_size_in_both_pad_sets_and_the_unit_cell(self):
        self.assertEqual(sorted(self.boards), sorted([f"{s}-{p}" for s in SIZES for p in SETS] + ["unitcell"]))

    def test_the_outline_is_the_size(self):
        for folder, text, _, _, _, width, height, *_ in self.each():
            with self.subTest(folder):
                pts = [tuple(map(float, p)) for b in blocks(text, "gr_line") if '(layer "Edge.Cuts")' in b
                       for p in re.findall(r"\((?:start|end) ([-\d.]+) ([-\d.]+)\)", b)]
                self.assertEqual((min(pts), max(pts)), ((0.0, 0.0), (float(width), float(height))))

    def test_a_hole_at_every_grid_point_a_pad_between_every_two_and_at_every_centre(self):
        for folder, text, side, rows, cols, _, _, xs, ys in self.each():
            with self.subTest(folder):
                hole, between, centre = SETS[side]
                where = lambda name: sorted((round(p[0], 4), round(p[1], 4), p[2] if len(p) > 2 else 0.0)
                                            for p in map(at, placed(text, name)))
                self.assertEqual(where(hole), sorted((x, y, 0.0) for x in xs for y in ys))
                h = PITCH / 2
                self.assertEqual(where(between), sorted(
                    [(round(x + h, 4), y, 0.0) for x in xs[:-1] for y in ys] +
                    [(x, round(y + h, 4), 90.0) for x in xs for y in ys[:-1]]))
                self.assertEqual(where(centre), sorted((round(x + h, 4), round(y + h, 4), 0.0)
                                                       for x in xs[:-1] for y in ys[:-1]))
                other = SETS["oneside" if side == "twoside" else "twoside"]
                for name in other:
                    self.assertEqual(placed(text, name), [], name)

    def test_two_sided_holes_and_pads_have_copper_on_both_faces(self):
        folders = [folder for folder, _, side, *_ in self.each() if side == "twoside"] + ["unitcell"]
        for folder in folders:
            text = self.boards[folder]
            with self.subTest(folder):
                hole = SETS["twoside"][0]
                for name in SETS["twoside"]:
                    self.assertTrue(placed(text, name), name)
                    for fp in placed(text, name):
                        pads = blocks(fp, "pad", "\t\t")
                        for pad in pads:
                            self.assertNotIn("(padstack", pad)
                        if name == hole:
                            self.assertEqual(len(pads), 1)
                            self.assertRegex(pads[0], r'\(layers "\*\.Cu"')
                            continue
                        # no hole joins the faces, so each face has its own pad, the same shape (#92)
                        self.assertEqual(sorted(re.search(r"\(layers ([^)]*)\)", p).group(1) for p in pads),
                                         ['"B.Cu" "B.Mask"', '"F.Cu" "F.Mask"'], name)
                        self.assertTrue(all(p.startswith('(pad "1" smd ') for p in pads), name)
                        self.assertEqual(len({re.sub(r'\(layers [^)]*\)|\(uuid "[^"]*"\)', "", p)
                                              for p in pads}), 1, name)

    def test_one_sided_holes_ring_the_back_thinly_in_a_wide_mask_opening(self):
        for folder, text, side, rows, cols, *_ in self.each():
            if side != "oneside":
                continue
            with self.subTest(folder):
                holes = placed(text, "Matrix_TH_0.8mm_ThinBack")
                self.assertEqual(len(holes), rows * cols)
                for fp in holes:
                    pads = blocks(fp, "pad", "\t\t")
                    plated = [p for p in pads if "thru_hole" in p]
                    self.assertEqual(len(plated), 1)  # one pad: KiCad 10 makes two stacked ones copper on both faces
                    self.assertRegex(plated[0], r'\(size 1\.4 1\.4\)\s*\(drill 0\.8\)\s*\(layers "\*\.Cu" "\*\.Mask"\)')
                    self.assertRegex(plated[0], r'(?s)\(padstack\s*\(mode front_inner_back\).*\(layer "B\.Cu"\s*'
                                                r'\(shape circle\)\s*\(size 1\.1 1\.1\)')
                    self.assertTrue(any(re.search(r'smd circle\s*\(at 0 0[ \d.]*\)\s*\(size 2\.2 2\.2\)\s*\(layers "B\.Mask"\)', p)
                                        for p in pads))

    def test_one_sided_pads_have_copper_on_the_front_only(self):
        for folder, text, side, *_ in self.each():
            if side != "oneside":
                continue
            with self.subTest(folder):
                for name in SETS["oneside"][1:]:
                    self.assertTrue(placed(text, name), name)
                    for fp in placed(text, name):
                        for pad in blocks(fp, "pad", "\t\t"):
                            self.assertRegex(pad, r'\(layers "F\.Cu" "F\.Mask"\)')

    def test_the_one_sided_back_is_a_plane_that_keeps_its_islands(self):
        for folder, text, side, _, _, width, height, *_ in self.each():
            with self.subTest(folder):
                zones = blocks(text, "zone")
                if side == "twoside":
                    self.assertEqual(zones, [])
                    continue
                self.assertEqual(len(zones), 1)
                z = zones[0]
                self.assertRegex(z, r'\(net ""\)')  # no net: nothing to join, so islands must stay
                self.assertIn('(layer "B.Cu")', z)
                self.assertRegex(z, r"\(island_removal_mode 1\)")
                pts = {tuple(map(float, p)) for p in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", z)}
                self.assertEqual(pts, {(0, 0), (width, 0), (width, height), (0, height)})
                # 0.2 mm from each back ring, as the hand-drawn plane, and clear of the edge
                self.assertRegex(z, r"\(connect_pads yes\s*\(clearance 0\.2\)")

    def test_copper_keeps_clear_of_the_board_edge(self):
        rules = json.loads((BOARD_PY.parent / "matrix-protoboard.kicad_pro").read_text())
        self.assertGreaterEqual(rules["board"]["design_settings"]["rules"]["min_copper_edge_clearance"], 0.3)

    def test_every_footprint_reference_is_hidden(self):
        for folder, text in self.boards.items():
            with self.subTest(folder):
                for fp in blocks(text, "footprint"):
                    ref = re.search(r'(?s)\(property "Reference".*?\n\t\t\)', fp).group(0)
                    self.assertIn("(hide yes)", ref)

    def test_mask_openings_equal_the_copper(self):
        for folder, text in self.boards.items():
            with self.subTest(folder):
                self.assertRegex(text, r"\(pad_to_mask_clearance 0\)")
                self.assertNotRegex(text, r"\(solder_mask_margin")

    def test_edge_pads_on_the_front_at_each_inner_row_and_m2_holes_at_the_corners(self):
        for folder, text, _, _, _, width, height, _, ys in self.each():
            with self.subTest(folder):
                pads = placed(text, "Oblong_EdgePad_SMD_3.0x1.5mm")
                self.assertTrue(all('\n\t\t(layer "F.Cu")' in p for p in pads))
                self.assertEqual(sorted((round(x, 4), round(y, 4)) for x, y, *_ in map(at, pads)),
                                 sorted((x, y) for y in ys[1:-1] for x in (EDGE_PAD_IN, width - EDGE_PAD_IN)))
                holes = [b for b in blocks(text, "footprint") if "MountingHole_2.2mm_M2" in b]
                self.assertEqual(sorted(at(h)[:2] for h in holes),
                                 sorted((x, y) for x in (2.6, width - 2.6) for y in (2.6, height - 2.6)))
                for h in holes:  # under KiCad's name, so DRC compares it with KiCad's library
                    self.assertIn('(footprint "MountingHole:MountingHole_2.2mm_M2"', h)

    def test_row_numbers_sit_between_the_edge_pads_and_the_grid_on_the_front(self):
        for folder, text, _, rows, _, width, _, xs, ys in self.each():
            with self.subTest(folder):
                numbers = [b for b in blocks(text, "gr_text") if re.match(r'\(gr_text "\d\d"', b)]
                self.assertTrue(all('(layer "F.SilkS")' in b for b in numbers))
                for lo, hi, side in ((EDGE_PAD_IN + EDGE_PAD_HALF, xs[0] - RING_HALF, lambda x: x < width / 2),
                                     (xs[-1] + RING_HALF, width - EDGE_PAD_IN - EDGE_PAD_HALF, lambda x: x > width / 2)):
                    mine = sorted((at(b)[1], b) for b in numbers if side(at(b)[0]))
                    self.assertEqual([round(y, 4) for y, _ in mine], ys[1:-1])
                    self.assertEqual([re.match(r'\(gr_text "(\d\d)"', b).group(1) for _, b in mine],
                                     [f"{r:02d}" for r in range(1, rows - 1)])
                    for _, b in mine:
                        self.assertGreaterEqual(font_size(b), 0.8)
                        self.assertGreater(at(b)[0] - font_size(b) / 2, lo)
                        self.assertLess(at(b)[0] + font_size(b) / 2, hi)

    def test_column_letters_on_both_faces_between_the_edge_and_the_grid(self):
        for folder, text, _, _, _, _, height, xs, _ in self.each():
            with self.subTest(folder):
                for layer in ("F.SilkS", "B.SilkS"):
                    letters = [b for b in blocks(text, "gr_text") if re.match(r'\(gr_text "[A-Z]"', b)
                               and f'(layer "{layer}")' in b]
                    self.assertEqual(sorted((round(x, 4), y) for x, y in (at(b)[:2] for b in letters)),
                                     sorted((x, y) for x in xs for y in (1.53, height - 1.53)))

    def test_the_back_notes_are_readable_and_say_which_pad_set(self):
        for folder, text, side, rows, cols, _, _, xs, _ in self.each():
            with self.subTest(folder):
                notes = [b for b in blocks(text, "gr_text") if '(layer "B.SilkS")' in b
                         and not re.match(r'\(gr_text "[A-Z]"', b)]
                said = [re.match(r'\(gr_text "([^"]*)"', b).group(1) for b in notes]
                self.assertIn(f"{cols}x{rows}, 2.54 mm", said)
                self.assertIn("Two-sided" if side == "twoside" else "One-sided, GND", said)
                for b in notes:
                    self.assertGreaterEqual(font_size(b), 0.8)
                    self.assertLess(at(b)[0] + font_size(b) / 2, xs[0] - RING_HALF)

    def test_the_oshw_logo_is_on_the_back(self):
        for folder, text, *_ in self.each():
            with self.subTest(folder):
                logo = [b for b in blocks(text, "footprint") if b.startswith('(footprint "KMLib_Aesthetic:OSHW_Logo_4mm"')]
                self.assertEqual(len(logo), 1)
                self.assertIn('\n\t\t(layer "B.Cu")', logo[0])
                # Its artwork centred 2.12 mm in from the right edge at half the height: the
                # placed (flipped) artwork's centre, turned by the footprint's angle as KiCad
                # turns a child, from the footprint's position.
                x0, y0, rot = at(logo[0])
                pts = [tuple(map(float, p)) for item in blocks(logo[0], "fp_poly", "\t\t")
                       if '(layer "B.SilkS")' in item for p in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", item)]
                cx = (min(x for x, _ in pts) + max(x for x, _ in pts)) / 2
                cy = (min(y for _, y in pts) + max(y for _, y in pts)) / 2
                a = math.radians(rot)
                width, height = SIZES[folder.split("-")[0]]
                self.assertAlmostEqual(x0 + cx * math.cos(a) + cy * math.sin(a), width - 2.12, places=3)
                self.assertAlmostEqual(y0 - cx * math.sin(a) + cy * math.cos(a), height / 2, places=3)


if __name__ == "__main__":
    unittest.main()
