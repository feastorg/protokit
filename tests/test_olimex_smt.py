"""project-board-olimex-smt's fine-pitch sites. project-board-olimex-smt.kicad_dru lowers
the clearance between two pads of the TQFP, the LQFP and the SD socket to the package's
own gap, matched by library id: KiCad 10 has no condition for "the same footprint". A
second copy placed 0.20-0.254 mm from the first would pass DRC, so this test holds the
board to one site of each. The rule file also ignores silk-to-mask for 20 board outlines
named by start and end point, and this test holds each name to one front silkscreen line."""

import re
import unittest
from pathlib import Path

BOARD = (Path(__file__).resolve().parent.parent / "boards" / "project-board-olimex-smt"
         / "project-board-olimex-smt.kicad_pcb")
RULES = BOARD.with_suffix(".kicad_dru")
ONE_SITE = (
    "KMLib_Proto:TQFP_0.50mm_32-100_TH_AnnularPad",
    "KMLib_Proto:LQFP_0.8mm_32-64",
    "KMLib_Proto:SD_Card_Socket_TFC-WPAPR-08_TH_AnnularPad",
)


def count(text: str, lib_id: str) -> int:
    return text.count(f'(footprint "{lib_id}"\n')


class OlimexSmtTest(unittest.TestCase):
    def test_one_site_per_package_the_rule_file_matches_by_library_id(self):
        text = BOARD.read_text()
        for lib_id in ONE_SITE:
            self.assertEqual(count(text, lib_id), 1, lib_id)

    def test_each_outline_the_silk_rule_names_is_one_front_silk_line(self):
        # The rule ignores silk-to-mask for board shapes named by start and end point. Every
        # board shape on a silkscreen layer that starts at a named point counts, whatever its
        # kind, so a second shape there (KiCad snaps new shapes to such points) fails, and the
        # one there must be the named F.SilkS line with the named end.
        rule = RULES.read_text().split('(rule "GND and VDD outlines along the rotated pads"')[1].split("(rule ")[0]
        named = re.findall(r"A\.Start_X == ([\d.]+)mm && A\.Start_Y == ([\d.]+)mm && "
                           r"A\.End_X == ([\d.]+)mm && A\.End_Y == ([\d.]+)mm", rule)
        self.assertEqual(len(named), 20)
        self.assertEqual(len(named), rule.count("A.Start_X"))
        shapes = []
        for kind, body in re.findall(r"\n\t\((gr_\w+)\n(.*?)\n\t\)", BOARD.read_text(), re.S):
            start = re.search(r"\(start ([-\d.]+) ([-\d.]+)\)", body)
            end = re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", body)
            layer = re.search(r'\(layer "([^"]+)"\)', body)
            if start and layer and layer.group(1).endswith(".SilkS"):
                shapes.append((kind, tuple(map(float, start.groups())),
                               tuple(map(float, end.groups())) if end else None, layer.group(1)))
        for x, y, ex, ey in named:
            at = [(kind, end, layer) for kind, start, end, layer in shapes if start == (float(x), float(y))]
            self.assertEqual(at, [("gr_line", (float(ex), float(ey)), "F.SilkS")], (x, y))

if __name__ == "__main__":
    unittest.main()
