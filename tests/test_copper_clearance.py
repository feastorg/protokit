"""Copper clearance on the boards whose tracks and vias are on no net (#96).

KiCad 10's DRC skips a track or via against any item of its own net
(`testTrackClearances` in drc_test_provider_copper_clearance.cpp, 10.0.4), and items on
no net share net 0. On a board with no netlist DRC therefore measures no clearance from a
track or via to a pad, another track or another via, and no hole clearance from a track
or via to a hole, or from a track or via to a board copper graphic (a connected item on
net 0 too). It still checks pad pairs (it waives only pads of one defined net), pad
copper against a via's hole (`testPadAgainstItem`), and tracks and vias against copper
text and footprint copper graphics.

This test checks what DRC skips, on every board, drawn or generated, with a track or via
on no net; checks/no-net-clearance.json lists them. It joins copper that touches on a
shared copper layer into groups (a track end on a pad or a via, two track ends meeting, a
corner track covering a gap, overlapping pads), and measures every pair with a track or
via in it between two groups: copper to copper against the board's netclass clearance,
and copper to a hole against its hole clearance. The boards' `.kicad_dru` clearance rules
match only pairs of pads, so they do not apply here.

The record accepts the gaps under the clearance as families: the gap rounded to
0.0001 mm, the items' kinds and the footprints in their groups, with an exact pair count
and a reason. A new pair fails, as does a family whose count changes, and a pair whose
gap narrows fails once the narrowing changes its rounded gap (so by up to 0.0001 mm it
may not). The record also holds each board's number of groups and how many groups hold
each number of items. New copper that touches two groups merges them, which changes both;
added copper alone (a lone via, a stray track) changes them too. What slips through is a
change that leaves both exactly as they were, such as a short between two groups together
with new and split copper that rebuilds the same group sizes. With no netlist, nothing
says which groups are meant to stay apart.

The loader refuses arc tracks, zones, board copper graphics (gr_* shapes on a copper
layer outside a footprint), non-round drills, drill offsets, pad shapes other than circle,
oval, rect, roundrect and trapezoid, and a board with more than one netclass. It does not
model roundrect chamfers, pad or footprint local clearances, `remove_unused_layers` (a
pad or via counts as copper on every layer it names), per-layer padstacks or the board's
`min_clearance` (0 on every listed board); none of these boards uses them in a way that
changes a gap."""

import json
import math
import runpy
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from pkidl.footprint import board_xy
from pkidl.sexpr import find, find_all, parse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_mask_bridges import faces, pad_shape  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TOUCH = 1e-6  # mm: copper this close is one conductor (board coordinates are whole nm)


def copper(board):
    """Every copper item and hole: (items, holes). An item is a dict with its kind, uuid,
    copper sides, shape (convex core points, radius) and a label; a hole is a centre and
    radius, with the index of the item it plates (None for a non-plated hole)."""
    items, holes = [], []
    for fp in find_all(board, "footprint"):
        lib = str(fp[1])
        ref = find(fp, "property")
        ref = str(ref[2]) if ref is not None and str(ref[1]) == "Reference" else ""
        for pad in find_all(fp, "pad"):
            at = find(pad, "at")
            centre = board_xy(fp, float(at[1]), float(at[2]))
            side, _ = faces(str(x) for x in find(pad, "layers")[1:])
            drill = find(pad, "drill")
            plated = str(pad[2]) != "np_thru_hole"
            if plated and side:
                items.append({"kind": "pad", "uuid": str(find(pad, "uuid")[1]), "copper": side,
                              "shape": pad_shape(pad, fp), "lib": lib,
                              "label": f"{lib} {ref} pad {pad[1]}"})
            if drill is not None:
                assert find(drill, "offset") is None, f"{lib} pad {pad[1]}: drill offsets are not modelled"
                assert len(drill) == 2, f"{lib} pad {pad[1]}: only round holes are modelled"
                holes.append((centre, float(drill[1]) / 2, len(items) - 1 if plated and side else None))
    for seg in find_all(board, "segment"):
        s, e = find(seg, "start"), find(seg, "end")
        side, _ = faces(str(x) for x in (find(seg, "layers") or find(seg, "layer"))[1:])
        items.append({"kind": "track", "uuid": str(find(seg, "uuid")[1]), "copper": side,
                      "shape": ([(float(s[1]), float(s[2])), (float(e[1]), float(e[2]))],
                                float(find(seg, "width")[1]) / 2),
                      "label": "track"})
    for via in find_all(board, "via"):
        at = find(via, "at")
        c = (float(at[1]), float(at[2]))
        items.append({"kind": "via", "uuid": str(find(via, "uuid")[1]), "copper": {"F", "B"},
                      "shape": ([c], float(find(via, "size")[1]) / 2), "label": "via"})
        holes.append((c, float(find(via, "drill")[1]) / 2, len(items) - 1))
    assert not find_all(board, "arc"), "arc tracks are not modelled"
    assert not find_all(board, "zone"), "zones are not modelled"
    # DRC skips a board copper graphic against no-net tracks and vias too (it counts as a
    # connected item on net 0), and this test does not model one.
    for kind in ("gr_line", "gr_rect", "gr_circle", "gr_arc", "gr_poly", "gr_curve"):
        for shape in find_all(board, kind):
            layers = find(shape, "layer") or find(shape, "layers")
            assert not any(str(x).endswith(".Cu") for x in layers[1:]), \
                f"{kind} on {[str(x) for x in layers[1:]]}: board copper graphics are not modelled"
    for it in items:
        pts, r = it["shape"]
        it["box"] = (min(p[0] for p in pts) - r, min(p[1] for p in pts) - r,
                     max(p[0] for p in pts) + r, max(p[1] for p in pts) + r)
    return items, holes


def _point_seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    n = vx * vx + vy * vy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / n))
    q = (a[0] + t * vx, a[1] + t * vy)
    return math.hypot(p[0] - q[0], p[1] - q[1]), q


def _edges(pts):
    return list(zip(pts, pts[1:] + pts[:1])) if len(pts) > 2 else [(pts[0], pts[-1])]


def _inside(p, poly):
    if len(poly) < 3:
        return False
    signs = [(q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
             for q, r in zip(poly, poly[1:] + poly[:1])]
    return all(s >= 0 for s in signs) or all(s <= 0 for s in signs)


def _cross(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def closest(a, b):
    """Edge-to-edge gap between two shapes (0 or less where they overlap) and the point
    midway between their nearest copper."""
    (pa, ra), (pb, rb) = a, b
    best = None
    for s, e in _edges(pa):
        for t, u in _edges(pb):
            if s != e and t != u and _cross(s, e, t) * _cross(s, e, u) < 0 \
                    and _cross(t, u, s) * _cross(t, u, e) < 0:
                return -ra - rb, s
            for p, (x, y), mine in ((s, (t, u), True), (e, (t, u), True),
                                    (t, (s, e), False), (u, (s, e), False)):
                d, q = _point_seg(p, x, y)
                if best is None or d < best[0]:
                    best = (d, p, q) if mine else (d, q, p)
    d, p, q = best
    if _inside(pa[0], pb) or _inside(pb[0], pa):
        return -ra - rb, pa[0]
    if d > 0:  # the nearest points of the two copper outlines, and the point between them
        ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d
        p, q = (p[0] + ux * ra, p[1] + uy * ra), (q[0] - ux * rb, q[1] - uy * rb)
    return d - ra - rb, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)


def _near(boxes, reach, cell=2.0):
    """Index pairs whose boxes come within reach of each other."""
    grid = defaultdict(list)
    for k, (x0, y0, x1, y1) in enumerate(boxes):
        for gx in range(int((x0 - reach) // cell), int((x1 + reach) // cell) + 1):
            for gy in range(int((y0 - reach) // cell), int((y1 + reach) // cell) + 1):
                grid[gx, gy].append(k)
    seen = set()
    for members in grid.values():
        for x in range(len(members)):
            for y in range(x + 1, len(members)):
                i, j = members[x], members[y]
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                a, b = boxes[i], boxes[j]
                if a[0] - reach <= b[2] and b[0] - reach <= a[2] and a[1] - reach <= b[3] \
                        and b[1] - reach <= a[3]:
                    yield i, j


def groups(items):
    """Each item's group: copper that touches on a shared copper layer is one."""
    parent = list(range(len(items)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in _near([it["box"] for it in items], TOUCH):
        a, b = items[i], items[j]
        if a["copper"] & b["copper"] and closest(a["shape"], b["shape"])[0] <= TOUCH:
            parent[root(i)] = root(j)
    return [root(i) for i in range(len(items))]


def sizes(group):
    """How many groups hold each number of items: {"items": groups}, by size."""
    count = Counter(Counter(group).values())
    return {str(n): count[n] for n in sorted(count)}


def gaps(items, holes, clearance, hole_clearance, group=None):
    """Every gap under the clearance between two groups with a track or via in the pair:
    (gap, kind, item a, item b or None for a non-plated hole, position), a before b by uuid."""
    group = group or groups(items)
    found = []
    for i, j in _near([it["box"] for it in items], clearance):
        a, b = items[i], items[j]
        if group[i] == group[j] or not a["copper"] & b["copper"] or "pad" == a["kind"] == b["kind"]:
            continue
        d, at = closest(a["shape"], b["shape"])
        if d < clearance - TOUCH:  # board coordinates are whole nm; a gap equal to the clearance passes
            found.append((d, "clearance", a, b, at))
    for c, r, owner in holes:
        hole = ([c], r)
        for i, it in enumerate(items):
            if it["kind"] == "pad" or (owner is not None and group[owner] == group[i]):
                continue
            x0, y0, x1, y1 = it["box"]
            if c[0] + r + hole_clearance < x0 or c[0] - r - hole_clearance > x1 \
                    or c[1] + r + hole_clearance < y0 or c[1] - r - hole_clearance > y1:
                continue
            d, at = closest(it["shape"], hole)
            if d < hole_clearance - TOUCH:
                found.append((d, "hole_clearance", it, items[owner] if owner is not None else None, at))
    out = []
    for d, kind, a, b, at in found:
        if b is not None and b["uuid"] < a["uuid"]:
            a, b = b, a
        out.append((round(d, 4), kind, a, b, (round(at[0], 4), round(at[1], 4))))
    return sorted(out, key=lambda f: (f[0], f[4]))


def rules(pro):
    """A board's netclass clearance and its hole clearance, from its .kicad_pro."""
    d = json.loads(Path(pro).read_text())
    classes = d["net_settings"]["classes"]
    assert [c["name"] for c in classes] == ["Default"], "one netclass expected"
    return classes[0]["clearance"], d["board"]["design_settings"]["rules"]["min_hole_clearance"]


RECORD = ROOT / "checks" / "no-net-clearance.json"


def boards():
    """Every board the repository holds or generates: (path from the root, board text,
    its .kicad_pro). A generated board is written by its board.py into a temporary
    folder, as generate.py would write it."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from catalog import load

    items, errors = load(ROOT)
    assert not errors, errors
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for d, item in items:
            if item.get("source") == "pkidl":
                pro = d / f"{item['name']}.kicad_pro"
                for folder, board in runpy.run_path(str(d / "board.py"))["boards"].items():
                    written = board.write(Path(tmp) / f"{board.name}.kicad_pcb")
                    out.append(((d / folder / written.name).relative_to(ROOT).as_posix(),
                                written.read_text(), pro))
            else:
                for pcb in sorted(d.rglob("*.kicad_pcb")):
                    out.append((pcb.relative_to(ROOT).as_posix(), pcb.read_text(),
                                pcb.with_suffix(".kicad_pro")))
    return out


def no_net_copper(board):
    """Whether any track or via is on no net, which DRC then measures against nothing."""
    return any(find(x, "net") is None or str(find(x, "net")[-1]) == ""
               for x in find_all(board, "segment") + find_all(board, "arc") + find_all(board, "via"))


def families(items, holes, clearance, hole_clearance):
    """The gaps under the clearance as families: (gap, the two items' kinds, the library
    ids of the footprints in the two groups) -> pairs; and each pair's items and position,
    for a failure message."""
    group = groups(items)
    libs = defaultdict(set)
    for k, it in enumerate(items):
        if it["kind"] == "pad":
            libs[group[k]].add(it["lib"])
    where = {id(it): k for k, it in enumerate(items)}
    count, detail = Counter(), defaultdict(list)
    for d, kind, a, b, at in gaps(items, holes, clearance, hole_clearance, group):
        kinds = tuple(sorted((a["kind"], b["kind"] if b else "hole")))
        fps = libs[group[where[id(a)]]] | (libs[group[where[id(b)]]] if b else set())
        key = (d, kind, kinds, tuple(sorted(fps)))
        count[key] += 1
        detail[key].append(f"{a['label']} {a['uuid']} / "
                           f"{(b['label'] + ' ' + b['uuid']) if b else 'non-plated hole'} at {at}")
    return count, detail


class NoNetClearanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        record = json.loads(RECORD.read_text())
        cls.record, cls.reasons = record["boards"], record["reasons"]
        cls.boards = {rel: (parse(text), pro) for rel, text, pro in boards()}

    def test_every_board_with_no_net_tracks_or_vias_is_recorded(self):
        found = sorted(rel for rel, (board, _) in self.boards.items() if no_net_copper(board))
        self.assertEqual(found, sorted(self.record))

    def test_gaps_under_the_clearance_are_the_accepted_families(self):
        for rel, entry in self.record.items():
            with self.subTest(board=rel):
                board, pro = self.boards[rel]
                items, holes = copper(board)
                group = groups(items)
                self.assertEqual(len(set(group)), entry["groups"],
                                 "connected copper groups: two groups that touch become one")
                self.assertEqual(sizes(group), entry["group_sizes"],
                                 "groups by number of items: copper that joins two groups changes them")
                count, detail = families(items, holes, *rules(pro))
                for f in entry["accepted"]:
                    self.assertIn(f["reason"], self.reasons, f)
                accepted = {(f["gap"], f["check"], tuple(sorted(f["items"])), tuple(sorted(f["footprints"]))):
                            f["pairs"] for f in entry["accepted"]}
                self.assertEqual(len(accepted), len(entry["accepted"]), "a family listed twice")
                wrong = []
                for key in sorted(set(count) | set(accepted)):
                    if count.get(key, 0) != accepted.get(key, 0):
                        wrong.append(f"{key[1]} {key[0]} mm, {' to '.join(key[2])}, {', '.join(key[3])}: "
                                     f"{count.get(key, 0)} pairs, {accepted.get(key, 0)} accepted\n    "
                                     + "\n    ".join(detail.get(key, [])[:5]))
                self.assertEqual(wrong, [], "\n" + "\n".join(wrong))


if __name__ == "__main__":
    unittest.main()
