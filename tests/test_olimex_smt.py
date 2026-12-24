"""project-board-olimex-smt's fine-pitch sites. project-board-olimex-smt.kicad_dru lowers
the clearance between two pads of the TQFP, the LQFP and the SD socket to the package's
own gap, matched by library id: KiCad 10 has no condition for "the same footprint". A
second copy placed 0.20-0.254 mm from the first would pass DRC, so this test holds the
board to one site of each. The rule file also ignores silk-to-mask for 20 board outlines
named by start and end point, and this test holds each name to one front silkscreen line.
DRC checks no track clearance on this no-net board (#96), so this test also holds the
tracks past the SSOP strips' widened holes to their gap."""

import re
import sys
import unittest
from pathlib import Path

from pkidl.sexpr import find, find_all, parse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_mask_bridges import gap, items  # noqa: E402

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

    def test_tracks_past_the_ssop_holes_keep_their_gap(self):
        # The SSOP strips' holes 1-4 have 1.4 mm pads (a 0.20 mm ring, KiCad-Master-Lib #71),
        # which leave a 1.14 mm band to the next strip's holes. Two 0.2032 mm tracks share
        # each band, so the three gaps are 0.2445 mm, under the board's 0.254 mm clearance.
        # The leftmost strip's band ends at a column of 1.524 mm vias at x = 104.63474
        # instead, 1.1033 mm wide, so its gaps are 0.2323 mm. Every item on this board is on
        # no net, and KiCad 10 skips track clearance between items of one net, so DRC does
        # not check these gaps (#96). This test does: each hole 1-4, and each track joined to
        # holes 1-3, keeps the gap to all copper it is not joined to.
        board = parse(BOARD.read_text())
        everything, _ = items(board)
        sites = sorted((float(find(fp, "at")[1]), float(find(fp, "at")[2]))
                       for fp in find_all(board, "footprint")
                       if str(fp[1]) == "KMLib_Proto:SSOP_0.65mm_TH_AnnularPad")
        self.assertEqual(len(sites), 23)
        for x, y in sites:
            least = 0.232 if x == sites[0][0] else 0.244
            # hole 1's copper reaches y + 18.73; the box reaches past it by more than the gap
            box = (x - 2.6, y + 4.0, x + 1.2, y + 19.1)
            near = [it for it in everything
                    if it.box[0] < box[2] and it.box[2] > box[0] and it.box[1] < box[3] and it.box[3] > box[1]]
            group = list(range(len(near)))

            def root(i):
                while group[i] != i:
                    group[i] = group[group[i]]
                    i = group[i]
                return i

            for i, a in enumerate(near):
                for j in range(i + 1, len(near)):
                    if a.copper & near[j].copper and gap(a.shape, near[j].shape) <= 1e-9:
                        group[root(i)] = root(j)
            holes = {n: i for i, it in enumerate(near)
                     if it.lib == "KMLib_Proto:SSOP_0.65mm_TH_AnnularPad" and it.copper == {"F", "B"}
                     and abs(it.shape[0][0][0] - x) < 1e-6 and (n := it.number) in ("1", "2", "3", "4")}
            self.assertEqual(sorted(holes), ["1", "2", "3", "4"], (x, y))
            chains = {root(holes[n]) for n in "123"}
            subjects = [holes[n] for n in "1234"] + [i for i, it in enumerate(near)
                                                      if it.lib is None and len(it.shape[0]) == 2
                                                      and root(i) in chains]
            for i in subjects:
                for j, b in enumerate(near):
                    if root(i) == root(j) or not near[i].copper & b.copper:
                        continue
                    g = gap(near[i].shape, b.shape)
                    self.assertGreaterEqual(g, least, (x, y, where_(near[i]), where_(b), round(g, 4)))


def where_(it):
    return (it.lib, it.number, [tuple(round(c, 4) for c in p) for p in it.shape[0]])


if __name__ == "__main__":
    unittest.main()
