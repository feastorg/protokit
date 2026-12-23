"""The generated classic protoboards, as #14 accepted them. DRC only fails a count that
rises, so a board that loses its mask openings or moves its labels onto copper would
pass it: these tests read each board board.py writes, as generate.py writes it."""

import re
import runpy
import tempfile
import unittest
from pathlib import Path

BOARD_PY = Path(__file__).resolve().parent.parent / "boards" / "classic-protoboard" / "board.py"
EDGE_PAD_IN, EDGE_PAD_HALF = 2.0, 3.048 / 2  # an edge pad's centre in from its edge, half its length
GRID_PAD_HALF = 1.0  # half a grid hole's copper


def blocks(text: str, head: str, indent: str = "\t") -> list[str]:
    """Each `(head ...)` item at *indent*, as its text."""
    out = []
    for m in re.finditer(r"\n" + indent + r"\(" + head + r"\b", text):
        start, depth = m.start() + 1 + len(indent), 0  # at the item's "("
        for j in range(start, len(text)):
            depth += {"(": 1, ")": -1}.get(text[j], 0)
            if depth == 0:
                out.append(text[start:j + 1])
                break
    return out


def at(block: str) -> tuple[float, ...]:
    return tuple(float(v) for v in re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block).groups() if v)


def font(block: str) -> tuple[float, float]:
    """A text's font size and stroke."""
    return (float(re.search(r"\(size ([\d.]+) [\d.]+\)", block).group(1)),
            float(re.search(r"\(thickness ([\d.]+)\)", block).group(1)))


class ClassicProtoboardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        made = runpy.run_path(str(BOARD_PY))
        cls.tmp = tempfile.TemporaryDirectory()
        cls.boards = {size: b.write(Path(cls.tmp.name) / f"{b.name}.kicad_pcb").read_text()
                      for size, b in made["boards"].items()}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def each(self) -> list[tuple]:
        """Each board, with its size, its outline's width and height, and its grid."""
        out = []
        for size, text in self.boards.items():
            rows, cols = map(int, size.split("x"))
            edge = [tuple(map(float, p)) for b in blocks(text, "gr_line") if '(layer "Edge.Cuts")' in b
                    for p in re.findall(r"\((?:start|end) ([-\d.]+) ([-\d.]+)\)", b)]
            vias = [at(v) for v in blocks(text, "via")]
            out.append((size, text, rows, cols, max(x for x, _ in edge), max(y for _, y in edge),
                        sorted({x for x, _ in vias}), sorted({y for _, y in vias})))
        return out

    def texts(self, text: str, pattern: str, layer: str) -> list[str]:
        return [b for b in blocks(text, "gr_text") if re.match(pattern, b) and f'(layer "{layer}")' in b]

    def test_the_four_sizes(self):
        self.assertEqual(sorted(self.boards), ["10x24", "14x20", "18x24", "6x28"])

    def test_every_grid_hole_is_plated_and_open_on_both_faces(self):
        for size, text, rows, cols, *_ in self.each():
            with self.subTest(size=size):
                vias = blocks(text, "via")
                self.assertEqual(len(vias), rows * cols)
                for v in vias:
                    self.assertIn("(size 2)", v)
                    self.assertIn("(drill 1)", v)
                    self.assertRegex(v, r"\(tenting\s*\(front no\)\s*\(back no\)\s*\)")

    def test_mask_openings_equal_the_copper(self):
        # Mask expansion stays 0, as KiCad advises and fabs expect: no board, footprint
        # or pad sets another.
        for size, text, *_ in self.each():
            with self.subTest(size=size):
                self.assertRegex(text, r"\(pad_to_mask_clearance 0\)")
                self.assertNotRegex(text, r"\(solder_mask_margin")

    def test_edge_pads_open_on_their_face_at_each_inner_row(self):
        for size, text, rows, _, width, _, _, ys in self.each():
            with self.subTest(size=size):
                footprints = [b for b in blocks(text, "footprint") if "Oblong_EdgePad" in b]
                for copper, mask in (("F.Cu", "F.Mask"), ("B.Cu", "B.Mask")):
                    on = [b for b in footprints if f'\n\t\t(layer "{copper}")' in b]
                    self.assertEqual(sorted((x, y) for x, y, *_ in map(at, on)),
                                     sorted((x, y) for y in ys[1:-1] for x in (EDGE_PAD_IN, width - EDGE_PAD_IN)))
                    for b in on:
                        pads = blocks(b, "pad", "\t\t")
                        self.assertEqual(len(pads), 1)
                        self.assertRegex(pads[0], rf'\(layers "{copper}" "{mask}"')

    def test_four_m2_holes_open_with_a_courtyard_and_their_reference_hidden(self):
        for size, text, _, _, width, height, *_ in self.each():
            with self.subTest(size=size):
                holes = [b for b in blocks(text, "footprint") if "MountingHole_2.2mm_M2" in b]
                self.assertEqual(sorted(at(h)[:2] for h in holes),
                                 sorted((x, y) for x in (2.6, width - 2.6) for y in (2.6, height - 2.6)))
                for h in holes:
                    # under KiCad's name, so DRC compares it with KiCad's library
                    self.assertIn('(footprint "MountingHole:MountingHole_2.2mm_M2"', h)
                    self.assertRegex(h, r'np_thru_hole circle\s*\(at 0 0\)\s*\(size 2.2 2.2\)\s*\(drill 2.2\)\s*'
                                        r'\(layers "\*\.Cu" "\*\.Mask"\)')
                    self.assertRegex(h, r'(?s)\(property "Reference" "H\d"(?:(?!\(property).)*\(hide yes\)')
                    self.assertRegex(h, r'(?s)\(end 2.45 0\)(?:(?!\(fp_).)*\(layer "F.CrtYd"\)')  # courtyard

    def test_row_numbers_sit_between_the_edge_pads_and_the_grid(self):
        for size, text, rows, _, width, _, xs, ys in self.each():
            with self.subTest(size=size):
                pad_inner = EDGE_PAD_IN + EDGE_PAD_HALF  # the edge pad's inner end, in from its edge
                for layer in ("F.SilkS", "B.SilkS"):
                    numbers = self.texts(text, r'\(gr_text "\d\d"', layer)
                    left = sorted((at(b)[1], b) for b in numbers if at(b)[0] < width / 2)
                    right = sorted((at(b)[1], b) for b in numbers if at(b)[0] > width / 2)
                    for side in (left, right):
                        self.assertEqual([y for y, _ in side], ys[1:-1])
                        self.assertEqual([re.match(r'\(gr_text "(\d\d)"', b).group(1) for _, b in side],
                                         [f"{r:02d}" for r in range(1, rows - 1)])
                    for (_, b), lo, hi in [(n, pad_inner, xs[0] - GRID_PAD_HALF) for n in left] + \
                                          [(n, xs[-1] + GRID_PAD_HALF, width - pad_inner) for n in right]:
                        x, _, angle = at(b)
                        size_mm, stroke = font(b)
                        self.assertIn(angle, (90.0, 270.0))
                        self.assertGreaterEqual(size_mm, 0.8)  # the boards' smallest text
                        self.assertGreater(x - (size_mm + stroke) / 2, lo)
                        self.assertLess(x + (size_mm + stroke) / 2, hi)

    def test_column_letters_sit_between_the_board_edge_and_the_grid(self):
        for size, text, _, cols, _, height, xs, ys in self.each():
            with self.subTest(size=size):
                for layer in ("F.SilkS", "B.SilkS"):
                    letters = self.texts(text, r'\(gr_text "[A-Z]"', layer)
                    self.assertEqual(sorted(at(b)[:2] for b in letters),
                                     sorted((x, y) for x in xs for y in (1.53, height - 1.53)))
                    for b in letters:
                        _, y, *angle = at(b)
                        size_mm, stroke = font(b)
                        self.assertEqual(angle, [])  # upright
                        self.assertGreaterEqual(size_mm, 0.8)
                        lo, hi = (0.0, ys[0] - GRID_PAD_HALF) if y < height / 2 else (ys[-1] + GRID_PAD_HALF, height)
                        self.assertGreater(y - (size_mm + stroke) / 2, lo)
                        self.assertLess(y + (size_mm + stroke) / 2, hi)

    def test_the_logo_artwork_is_centred(self):
        # From the placed footprint's own silkscreen, not from board.py's arithmetic.
        for size, text, _, _, width, height, *_ in self.each():
            with self.subTest(size=size):
                logo = next(b for b in blocks(text, "footprint") if "FAST-Logo" in b)
                x0, y0, *_ = at(logo)
                pts = [tuple(map(float, p)) for item in blocks(logo, r"fp_\w+", "\t\t")
                       if '(layer "F.SilkS")' in item
                       for p in re.findall(r"\((?:xy|start|mid|end|center) ([-\d.]+) ([-\d.]+)\)", item)]
                self.assertGreater(len(pts), 100)
                xs, ys = [x for x, _ in pts], [y for _, y in pts]
                self.assertAlmostEqual(x0 + (min(xs) + max(xs)) / 2, width / 2, places=3)
                self.assertAlmostEqual(y0 + (min(ys) + max(ys)) / 2, height / 2, places=3)


if __name__ == "__main__":
    unittest.main()
