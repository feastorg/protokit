"""What the widgets' rule files stop DRC seeing. led-0805-5x, input-button-rail and
input-button-led-smd ignore courtyard overlaps between named pairs of footprints, whose
library courtyards overlap only in their 0.25 mm assembly margins: KiCad reports no position
for a courtyard marker, so no exclusion can name one. DRC would then pass any overlap of
those pairs, so this test holds the parts' bodies apart instead, each body read from its
footprint's fabrication outline (KiCad draws the package body there), and every break-line
hole clear of the LEDs beside it."""

import math
import unittest
from pathlib import Path

from pkidl.footprint import board_xy
from pkidl.sexpr import find, find_all, parse

WIDGETS = Path(__file__).resolve().parent.parent / "widgets"
H1 = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"
H2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
R0805 = "Resistor_SMD:R_0805_2012Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
LED0805 = "LED_SMD:LED_0805_2012Metric"
B3F = "Button_Switch_THT:SW_TH_Tactile_Omron_B3F-100x"
BREAK = "Panelization:BreakLine_5h_D0.5mm_P0.85mm"

# The pairs each rule file ignores, and the gap their bodies keep. Pin headers abut as the
# bodies of a longer header do (0 mm); every other pair keeps 0.05 mm.
IGNORED = {
    "input-button-rail": [({H2}, {R0805, C0805}, 0.05)],
    "input-button-led-smd": [({H1}, {R0805, C0805}, 0.05), ({H1}, {H1}, 0.0), ({B3F}, {LED0805}, 0.05)],
}
HOLE_CLEAR = 0.3  # each break-line hole's edge to every LED pad and body, mm


def footprints(name: str) -> list:
    board = parse((WIDGETS / name / f"{name}.kicad_pcb").read_text())
    return find_all(board, "footprint")


def ref(fp) -> str:
    return next(p[2] for p in find_all(fp, "property") if p[1] == "Reference")


def side(fp) -> str:
    return str(find(fp, "layer")[1])[0]


def body(fp) -> tuple[float, float, float, float]:
    """The bounding box of the footprint's fabrication outline, on the board."""
    pts = []
    for kind in ("fp_line", "fp_rect", "fp_poly", "fp_arc", "fp_circle"):
        for g in find_all(fp, kind):
            if not str(find(g, "layer")[1]).endswith(".Fab"):
                continue
            nodes = [find(g, k) for k in ("start", "end", "mid")]
            pts += [(float(n[1]), float(n[2])) for n in nodes if n is not None]
            if kind == "fp_poly":
                pts += [(float(xy[1]), float(xy[2])) for xy in find_all(find(g, "pts"), "xy")]
            if kind == "fp_circle":
                c, e = find(g, "center"), find(g, "end")
                r = math.hypot(float(e[1]) - float(c[1]), float(e[2]) - float(c[2]))
                pts += [(float(c[1]) + dx, float(c[2]) + dy) for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r))]
    xy = [board_xy(fp, x, y) for x, y in pts]
    return min(p[0] for p in xy), min(p[1] for p in xy), max(p[0] for p in xy), max(p[1] for p in xy)


def gap(a, b) -> float:
    """Distance between two boxes; negative where they overlap."""
    gx = max(a[0] - b[2], b[0] - a[2])
    gy = max(a[1] - b[3], b[1] - a[3])
    return math.hypot(gx, gy) if gx > 0 and gy > 0 else max(gx, gy)


def pad_boxes(fp):
    out = []
    for p in find_all(fp, "pad"):
        at, size = find(p, "at"), find(p, "size")
        x, y = board_xy(fp, float(at[1]), float(at[2]))
        w, h = float(size[1]) / 2, float(size[2]) / 2
        turned = round((float(at[3]) if len(at) > 3 else 0) / 90) % 2
        if turned:
            w, h = h, w
        out.append((x - w, y - h, x + w, y + h))
    return out


class WidgetBodiesTest(unittest.TestCase):
    def test_bodies_of_the_pairs_the_rule_files_ignore_keep_apart(self):
        for name, rules in IGNORED.items():
            fps = footprints(name)
            checked = 0
            for a in fps:
                for b in fps:
                    if a is b or side(a) != side(b):
                        continue
                    for left, right, least in rules:
                        if str(a[1]) in left and str(b[1]) in right:
                            checked += 1
                            g = gap(body(a), body(b))
                            self.assertGreaterEqual(round(g, 6), least, f"{name}: {ref(a)} and {ref(b)} {g:.3f} mm")
            self.assertGreater(checked, 0, name)

    def test_break_line_holes_clear_the_leds(self):
        fps = footprints("led-0805-5x")
        leds = [fp for fp in fps if str(fp[1]) == LED0805]
        lines = [fp for fp in fps if str(fp[1]) == BREAK]
        self.assertEqual((len(leds), len(lines)), (5, 4))
        for line in lines:
            for pad in find_all(line, "pad"):
                at = find(pad, "at")
                x, y = board_xy(line, float(at[1]), float(at[2]))
                r = float(find(pad, "drill")[1]) / 2
                hole = (x - r, y - r, x + r, y + r)
                for led in leds:
                    for box in [body(led), *pad_boxes(led)]:
                        # a box gap from the hole's bounding box understates a circle's clearance
                        self.assertGreaterEqual(gap(hole, box), HOLE_CLEAR, f"{ref(led)} at ({x}, {y})")


if __name__ == "__main__":
    unittest.main()
