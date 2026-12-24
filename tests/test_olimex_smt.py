"""project-board-olimex-smt's fine-pitch sites. project-board-olimex-smt.kicad_dru lowers
the clearance between two pads of the TQFP, the LQFP and the SD socket to the package's
own gap, matched by library id: KiCad 10 has no condition for "the same footprint". A
second copy placed 0.20-0.254 mm from the first would pass DRC, so this test holds the
board to one site of each. The rule file also ignores silk-to-mask for 20 board outlines
named by start point, and this test holds each name to one front silkscreen line."""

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
        # The rule ignores silk-to-mask for board lines named by start point; a name that
        # matches no line, or more than one, would hide more or less than the rule says.
        rule = RULES.read_text().split('(rule "GND and VDD outlines along the rotated pads"')[1]
        named = re.findall(r"A\.Start_X == ([\d.]+)mm && A\.Start_Y == ([\d.]+)mm", rule.split("(rule ")[0])
        self.assertEqual(len(named), 20)
        lines = re.findall(r'\n\t\(gr_line\n\t\t\(start ([\d.]+) ([\d.]+)\)\n.*?\(layer "([^"]+)"\)',
                           BOARD.read_text(), re.S)
        for x, y in named:
            self.assertEqual([layer for lx, ly, layer in lines if (float(lx), float(ly)) == (float(x), float(y))],
                             ["F.SilkS"], (x, y))


if __name__ == "__main__":
    unittest.main()
