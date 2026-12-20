"""The generated classic protoboards, as #14 accepted them. DRC only fails a count that
rises, so a board that loses its grid's mask openings or moves its labels onto copper
would pass it: these tests read each written board instead."""

import re
import runpy
import tempfile
import unittest
from pathlib import Path

BOARD_PY = Path(__file__).resolve().parent.parent / "boards" / "classic-protoboard" / "board.py"


def blocks(text: str, head: str) -> list[str]:
    out = []
    for m in re.finditer(r"\n\t\(" + head + r"\b", text):
        start, depth = m.start() + 2, 0  # past the newline and the tab, at "("
        for j in range(start, len(text)):
            depth += {"(": 1, ")": -1}.get(text[j], 0)
            if depth == 0:
                out.append(text[start:j + 1])
                break
    return out


def half_height(block: str) -> float:
    """Half a text's height across its line, its stroke included."""
    size = float(re.search(r"\(size ([\d.]+) [\d.]+\)", block).group(1))
    return (size + float(re.search(r"\(thickness ([\d.]+)\)", block).group(1))) / 2


def at(block: str) -> tuple[float, ...]:
    return tuple(float(v) for v in re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block).groups() if v)


class ClassicProtoboardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        made = runpy.run_path(str(BOARD_PY))
        cls.artwork_centre = staticmethod(made["artwork_centre"])
        cls.kmlib = made["KMLIB"]
        cls.tmp = tempfile.TemporaryDirectory()
        cls.boards = {size: b.write(Path(cls.tmp.name) / f"{b.name}.kicad_pcb").read_text()
                      for size, b in made["boards"].items()}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def each(self):
        for size, text in self.boards.items():
            rows, cols = map(int, size.split("x"))
            edge_pts = [tuple(map(float, p)) for b in blocks(text, "gr_line") if '(layer "Edge.Cuts")' in b
                        for p in re.findall(r"\((?:start|end) ([-\d.]+) ([-\d.]+)\)", b)]
            width = max(x for x, _ in edge_pts)
            height = max(y for _, y in edge_pts)
            with self.subTest(size=size):
                yield text, rows, cols, width, height

    def test_the_four_sizes(self):
        self.assertEqual(sorted(self.boards), ["10x24", "14x20", "18x24", "6x28"])

    def test_every_grid_hole_is_plated_and_open_on_both_faces(self):
        for text, rows, cols, *_ in self.each():
            vias = blocks(text, "via")
            self.assertEqual(len(vias), rows * cols)
            for v in vias:
                self.assertIn("(size 2)", v)
                self.assertIn("(drill 1)", v)
                self.assertRegex(v, r"\(tenting\s*\(front no\)\s*\(back no\)\s*\)")

    def test_mask_openings_equal_the_copper(self):
        # The board's mask expansion stays 0, as KiCad advises and fabs expect.
        for text, *_ in self.each():
            self.assertRegex(text, r"\(pad_to_mask_clearance 0\)")

    def test_edge_pads_on_both_faces_two_mm_from_each_edge(self):
        for text, rows, _, width, *_ in self.each():
            pads = [b for b in blocks(text, "footprint") if "Oblong_EdgePad" in b]
            for layer in ("F.Cu", "B.Cu"):
                on = [at(b) for b in pads if f'\n\t\t(layer "{layer}")' in b]
                self.assertEqual(len(on), 2 * (rows - 2))
                self.assertEqual({x for x, *_ in on}, {2.0, round(width - 2.0, 6)})

    def test_four_m2_holes_with_their_reference_hidden(self):
        for text, *_ in self.each():
            holes = [b for b in blocks(text, "footprint") if "MountingHole_2.2mm_M2" in b]
            self.assertEqual(len(holes), 4)
            for h in holes:
                self.assertIn("(size 2.2 2.2)", h)
                self.assertRegex(h, r'(?s)\(property "Reference" "H\d"(?:(?!\(property).)*\(hide yes\)')

    def test_row_numbers_clear_the_edge_pads_and_the_grid(self):
        for text, rows, _, width, *_ in self.each():
            grid_x = min(at(v)[0] for v in blocks(text, "via"))
            for layer in ("F.SilkS", "B.SilkS"):
                numbers = [b for b in blocks(text, "gr_text")
                           if re.match(r'\(gr_text "\d\d"', b) and f'(layer "{layer}")' in b]
                self.assertEqual(len(numbers), 2 * (rows - 2))
                for b in numbers:
                    x, _, angle = at(b)
                    self.assertIn(angle, (90.0, 270.0))
                    left, half = min(x, width - x), half_height(b)  # in from the nearer edge
                    self.assertGreater(left - half, 2.0 + 3.048 / 2)  # the edge pad's inner end
                    self.assertLess(left + half, grid_x - 1.0)  # the outer hole's copper
                    self.assertGreaterEqual(2 * half - 0.15, 0.8)  # the boards' smallest text

    def test_column_letters_clear_the_grid(self):
        for text, rows, cols, width, height in self.each():
            grid_y = min(at(v)[1] for v in blocks(text, "via"))
            for layer in ("F.SilkS", "B.SilkS"):
                letters = [b for b in blocks(text, "gr_text")
                           if re.match(r'\(gr_text "[A-Z]"', b) and f'(layer "{layer}")' in b]
                self.assertEqual(len(letters), 2 * cols)
                for b in letters:
                    _, y, *_ = at(b)
                    self.assertLess(min(y, height - y) + half_height(b), grid_y - 1.0)

    def test_the_logo_artwork_is_centred(self):
        for text, _, _, width, height in self.each():
            logo = next(b for b in blocks(text, "footprint") if "FAST-Logo" in b)
            name = re.match(r'\(footprint "KMLib_Aesthetic:([^"]+)"', logo).group(1)
            cx, cy = self.artwork_centre(self.kmlib / "KMLib_Aesthetic.pretty" / f"{name}.kicad_mod")
            x, y, *_ = at(logo)
            self.assertAlmostEqual(x + cx, width / 2, places=3)
            self.assertAlmostEqual(y + cy, height / 2, places=3)


if __name__ == "__main__":
    unittest.main()
