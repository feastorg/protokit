"""classic-stripboard's holes, each on a strip (#92).

Every hole of the stripboard is a via joined to its strip on F.Cu only, so DRC would
report each as `via_dangling`. classic-stripboard_32x48.kicad_dru ignores that for the
hole vias, by size. A hole moved off every strip touches nothing, and KiCad reports no
no-net via that touches nothing, with or without the rule, so this test holds each hole
via to a strip: its centre lies on the copper of a strip track."""

import math
import unittest
from pathlib import Path

from pkidl.sexpr import find, find_all, parse

BOARD = (Path(__file__).resolve().parent.parent / "boards" / "classic-stripboard" / "32x48"
         / "classic-stripboard_32x48.kicad_pcb")
HOLE = (1.524, 0.9144)  # the rule's via diameter and drill
STRIP = 0.75  # a strip track's width


def distance(p, a, b):
    """From point p to segment ab."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    n = vx * vx + vy * vy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / n))
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)


class ClassicStripboardTest(unittest.TestCase):
    def test_every_hole_via_sits_on_a_strip(self):
        board = parse(BOARD.read_text())
        strips = []
        for seg in find_all(board, "segment"):
            layers = [str(x) for x in (find(seg, "layers") or find(seg, "layer"))[1:]]
            if float(find(seg, "width")[1]) == STRIP and "F.Cu" in layers:
                s, e = find(seg, "start"), find(seg, "end")
                strips.append(((float(s[1]), float(s[2])), (float(e[1]), float(e[2]))))
        holes = [via for via in find_all(board, "via")
                 if (float(find(via, "size")[1]), float(find(via, "drill")[1])) == HOLE]
        self.assertEqual(len(holes), 32 * 48)
        off = []
        for via in holes:
            p = (float(find(via, "at")[1]), float(find(via, "at")[2]))
            if not any(distance(p, a, b) <= STRIP / 2 for a, b in strips):
                off.append(p)
        self.assertEqual(off, [], "hole vias on no strip")


if __name__ == "__main__":
    unittest.main()
