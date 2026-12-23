"""What the solder mask bridge rules of the no-netlist boards hide (#86).

classic-stripboard, project-board-altbier and project-board-olimex-smt have no netlist,
so KiCad reads every pad, track and via as its own net and reports a solder mask bridge
wherever copper meets another item's mask opening. Each board's `.kicad_dru` ignores
`bridged_mask` for the items its drawn connections use. A bridge between items the copper
already joins is no defect; one between items it keeps apart is. DRC no longer tells the
two apart, so this test finds every pair KiCad 10 would check for a bridge, as
drc_test_provider_solder_mask.cpp does (mask opening to mask opening within the web plus
both openings' expansion; copper to an opening within the opening's expansion), and
holds each such pair to touching copper, apart from the fine-pitch lands and the short
track ends a board lists. Nothing guards new copper that touches named copper (an
open-mask track joining two strips, a track under mask joining two bus pads): it passes
DRC and this test, and touching no-net copper raises no clearance error either."""

import math
import unittest
from collections import defaultdict
from pathlib import Path

from pkidl.footprint import board_xy
from pkidl.sexpr import find, find_all, parse

BOARDS = Path(__file__).resolve().parent.parent / "boards"
# Per board: the fine-pitch lands whose neighbouring pads leave less than the mask web
# (pairs, by library id), and the track ends drawn short of the pad they run to, inside
# its opening (0.013-0.050 mm of copper gap, in the boards since their import). The
# short ends are listed so a new one fails; closing them moves copper, which #86 does
# not.
CASES = {
    "classic-stripboard/32x48/classic-stripboard_32x48.kicad_pcb": ({}, set()),
    # The TSSOP-20's and the Micro-B's neighbouring lands, 0.25 mm apart, leave less
    # than the board's 0.25 mm mask web: 18 and 4 pairs.
    "project-board-altbier/project-board-altbier.kicad_pcb": ({
        "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm": 18,
        "KMLib_Proto:Micro-B_TH_AnnularPad": 4,
    }, {
        "KMLib_Proto:Micro-B_TH_AnnularPad pad 6 (137.870, 126.640) / track (137.045, 129.310)",
    }),
    "project-board-olimex-smt/project-board-olimex-smt.kicad_pcb": ({}, {
        "KMLib_Proto:LQFP_0.8mm_32-64 pad 17 (155.635, 61.053) / track (155.635, 56.426)",
        "KMLib_Proto:LQFP_0.8mm_32-64 pad 18 (156.435, 61.053) / track (156.435, 56.413)",
        "KMLib_Proto:LQFP_0.8mm_32-64 pad 33 (169.535, 59.753) / track (170.988, 59.753)",
        "KMLib_Proto:SD_Card_Socket_TFC-WPAPR-08_TH_AnnularPad pad 1 (113.737, 42.478) / track (113.737, 43.423)",
        "KMLib_Proto:SD_Card_Socket_TFC-WPAPR-08_TH_AnnularPad pad 5 (117.255, 45.264) / track (118.134, 43.344)",
        "KMLib_Proto:SOT89-3_TH_AnnularPad pad 1 (207.355, 70.833) / track (210.083, 71.872)",
        "KMLib_Proto:SOT89-3_TH_AnnularPad pad 1 (207.355, 80.993) / track (210.083, 82.032)",
        "KMLib_Proto:SOT89-3_TH_AnnularPad pad 3 (207.355, 75.913) / track (210.083, 74.874)",
        "KMLib_Proto:SOT89-3_TH_AnnularPad pad 3 (207.355, 86.073) / track (210.083, 85.034)",
        "KMLib_Proto:TQFP_0.50mm_32-100_TH_AnnularPad pad 100 (146.395, 45.433) / track (145.658, 47.872)",
        "KMLib_Proto:TQFP_0.50mm_32-100_TH_AnnularPad pad 2 (143.855, 51.783) / track (144.871, 51.783)",
        "KMLib_Proto:TQFP_0.50mm_32-100_TH_AnnularPad pad 22 (143.855, 77.183) / track (145.887, 76.193)",
        "KMLib_Proto:TQFP_0.50mm_32-100_TH_AnnularPad pad 22 (143.855, 77.183) / track (146.014, 76.040)",
    }),
}


def rotate(points, angle, x0, y0):
    """Points in a pad's frame to the board (y down, counter-clockwise degrees)."""
    r = math.radians(angle)
    return [(x0 + x * math.cos(r) + y * math.sin(r), y0 - x * math.sin(r) + y * math.cos(r))
            for x, y in points]


def pad_shape(pad, fp):
    """A pad's copper as a convex core (points) grown by a radius."""
    at, size = find(pad, "at"), find(pad, "size")
    x0, y0 = board_xy(fp, float(at[1]), float(at[2]))
    angle = float(at[3]) if len(at) > 3 else 0.0
    w, h = float(size[1]) / 2, float(size[2]) / 2
    kind = str(pad[3])
    if kind == "circle":
        return [(x0, y0)], w
    if kind == "oval":
        core = [(-(w - h), 0), (w - h, 0)] if w >= h else [(0, -(h - w)), (0, h - w)]
        return rotate(core, angle, x0, y0), min(w, h)
    r = 0.0
    if kind == "roundrect":
        r = float(find(pad, "roundrect_rratio")[1]) * 2 * min(w, h)
    dx = dy = 0.0
    if kind == "trapezoid":
        delta = find(pad, "rect_delta")
        dx, dy = float(delta[1]) / 2, float(delta[2]) / 2
    if kind not in ("rect", "roundrect", "trapezoid"):
        raise ValueError(f"pad shape {kind}")
    w, h = w - r, h - r
    core = [(-w - dy, h + dx), (-w + dy, -h - dx), (w - dy, -h + dx), (w + dy, h - dx)]
    return rotate(core, angle, x0, y0), r


def seg_dist(a, b, c, d):
    """Distance between segments ab and cd (either may be a point)."""
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])

    if a != b and c != d:
        d1, d2, d3, d4 = cross(a, b, c), cross(a, b, d), cross(c, d, a), cross(c, d, b)
        if d1 * d2 < 0 and d3 * d4 < 0:
            return 0.0

    def point(p, s, e):
        vx, vy = e[0] - s[0], e[1] - s[1]
        n = vx * vx + vy * vy
        t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - s[0]) * vx + (p[1] - s[1]) * vy) / n))
        return math.hypot(p[0] - s[0] - t * vx, p[1] - s[1] - t * vy)

    return min(point(a, c, d), point(b, c, d), point(c, a, b), point(d, a, b))


def inside(p, poly):
    if len(poly) < 3:
        return False
    signs = [(q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
             for q, r in zip(poly, poly[1:] + poly[:1])]
    return all(s >= 0 for s in signs) or all(s <= 0 for s in signs)


def gap(a, b):
    """Copper-to-copper distance between two shapes; 0 or less where they touch."""
    (pa, ra), (pb, rb) = a, b
    ea = list(zip(pa, pa[1:] + pa[:1])) if len(pa) > 2 else [(pa[0], pa[-1])]
    eb = list(zip(pb, pb[1:] + pb[:1])) if len(pb) > 2 else [(pb[0], pb[-1])]
    d = min(seg_dist(s, e, t, u) for s, e in ea for t, u in eb)
    if inside(pa[0], pb) or inside(pb[0], pa):
        d = 0.0
    return d - ra - rb


class Item:
    def __init__(self, shape, copper, openings, expansion, fp=None, number=None, lib=None):
        self.shape, self.copper, self.openings = shape, copper, openings
        self.expansion, self.fp, self.number, self.lib = expansion, fp, number, lib
        pts, r = shape
        self.box = (min(p[0] for p in pts) - r, min(p[1] for p in pts) - r,
                    max(p[0] for p in pts) + r, max(p[1] for p in pts) + r)


def faces(layers):
    copper, mask = set(), set()
    for layer in layers:
        side, _, kind = layer.partition(".")
        for s in ("F", "B") if side == "*" else (side,):
            if kind == "Cu":
                copper.add(s)
            elif kind == "Mask":
                mask.add(s)
    return copper, mask


def items(board):
    setup = find(board, "setup")
    expansion = float(find(setup, "pad_to_mask_clearance")[1])
    web = find(setup, "solder_mask_min_width")
    web = float(web[1]) if web is not None else 0.0
    board_tent = {s: str(find(find(setup, "tenting"), k)[1]) == "yes"
                  for s, k in (("F", "front"), ("B", "back"))} if find(setup, "tenting") else {"F": False, "B": False}
    out = []
    for n, fp in enumerate(find_all(board, "footprint")):
        lib = str(fp[1])
        for pad in find_all(fp, "pad"):
            copper, mask = faces(str(x) for x in find(pad, "layers")[1:])
            if str(pad[2]) == "np_thru_hole" or not copper:
                continue
            margin = find(pad, "solder_mask_margin")
            out.append(Item(pad_shape(pad, fp), copper, mask,
                            float(margin[1]) if margin is not None else expansion,
                            fp=n, number=str(pad[1]), lib=lib))
    for seg in find_all(board, "segment"):
        layers = find(seg, "layers") or find(seg, "layer")
        copper, mask = faces(str(x) for x in layers[1:])
        s, e = find(seg, "start"), find(seg, "end")
        margin = find(seg, "solder_mask_margin")
        out.append(Item(([(float(s[1]), float(s[2])), (float(e[1]), float(e[2]))],
                         float(find(seg, "width")[1]) / 2),
                        copper, mask, float(margin[1]) if margin is not None else 0.0))
    for via in find_all(board, "via"):
        at = find(via, "at")
        tent = find(via, "tenting")
        openings = set()
        for s, k in (("F", "front"), ("B", "back")):
            own = find(tent, k) if tent is not None else None
            if not (str(own[1]) == "yes" if own is not None else board_tent[s]):
                openings.add(s)
        out.append(Item(([(float(at[1]), float(at[2]))], float(find(via, "size")[1]) / 2),
                        {"F", "B"}, openings, expansion))
    assert not find_all(board, "arc"), "arc tracks are not modelled"
    return out, web


def bridges(path):
    """Every pair KiCad would check for a bridge whose copper does not touch:
    (library id or None, gap, the two items)."""
    found = []
    all_items, web = items(parse(path.read_text()))
    reach = max(i.expansion for i in all_items) * 2 + web
    for side in ("F", "B"):
        grid = defaultdict(list)
        on = [i for i in all_items if side in i.copper]
        cell = 2.0
        for k, it in enumerate(on):
            for gx in range(int((it.box[0] - reach) // cell), int((it.box[2] + reach) // cell) + 1):
                for gy in range(int((it.box[1] - reach) // cell), int((it.box[3] + reach) // cell) + 1):
                    grid[gx, gy].append(k)
        seen = set()
        for members in grid.values():
            for x in range(len(members)):
                for y in range(x + 1, len(members)):
                    pair = (members[x], members[y])
                    if pair in seen:
                        continue
                    seen.add(pair)
                    a, b = on[pair[0]], on[pair[1]]
                    if a.fp is not None and a.fp == b.fp and a.number == b.number and a.number:
                        continue  # one logical pad
                    oa, ob = side in a.openings, side in b.openings
                    if oa and ob:
                        limit = web + a.expansion + b.expansion
                    elif oa or ob:
                        limit = a.expansion if oa else b.expansion
                    else:
                        continue
                    d = gap(a.shape, b.shape)
                    if 1e-6 < d < limit:
                        lib = a.lib if a.fp is not None and a.fp == b.fp else None
                        found.append((lib, round(d, 4), a, b))
    return found


def where(it):
    pts, _ = it.shape
    if it.fp is None:
        kind = "via" if len(pts) == 1 else "track"
        return f"{kind} ({pts[0][0]:.3f}, {pts[0][1]:.3f})"
    x, y = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return f"{it.lib} pad {it.number} ({x:.3f}, {y:.3f})"


class MaskBridgesTest(unittest.TestCase):
    def test_every_hidden_bridge_joins_copper_that_already_touches(self):
        for rel, (lands, short) in CASES.items():
            with self.subTest(board=rel):
                counts = defaultdict(int)
                stray = set()
                for lib, d, a, b in bridges(BOARDS / rel):
                    if lib in lands:
                        counts[lib] += 1
                    else:
                        stray.add(" / ".join(sorted((where(a), where(b)), key=lambda s: s.startswith(("track", "via")))))
                self.assertEqual(sorted(stray - short), [], "copper apart inside a mask opening")
                self.assertEqual(sorted(short - stray), [], "a listed short track end has gone")
                self.assertEqual(dict(counts), lands)


if __name__ == "__main__":
    unittest.main()
