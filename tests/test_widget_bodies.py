"""What the widgets' courtyard rules stop DRC seeing. A rule in a widget's .kicad_dru that
ignores `courtyard_clearance` names its pair of footprints by reference; kicad-cli reports
no marker position for a courtyard overlap, so no exclusion key can be derived for one.
DRC would then pass any overlap of that pair, so this test holds the parts apart instead:
each body is the bounding box of its footprint's fabrication outline (KiCad draws the
package body there), the pair's bodies keep `MIN_GAP`, and neither part has an SMD pad
under the other's body.

A rule's comment may set its own floor with a line `# body gap: <mm>mm` (pin headers whose
bodies abut on the 2.54 mm grid, 0 mm), or say `# one site`: two alternative footprints
on one site, of which one is fitted, whose bodies share a centre instead, or whose second
body's centre (by reference, in sort order) sits where `# one site, offset <dx>mm <dy>mm`
puts it from the first's, in board coordinates (alternatives of different depths at one
board edge, as the D-sub widget's DA-15 and DE-15 are). A footprint with
no fabrication outline fails, unless all its pads are non-plated holes (a break-line
hole): a hole has no body, and DRC's hole clearance still holds it to the copper. A rule
file whose `(rule` count differs from the rules it parses fails too."""

import fnmatch
import math
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from pkidl.footprint import board_xy
from pkidl.sexpr import find, find_all, parse

WIDGETS = Path(__file__).resolve().parent.parent / "widgets"
MIN_GAP = 0.05  # mm between two bodies a rule lets overlap in courtyard
ONE_SITE = 0.05  # mm between the centres of two alternatives on one site

NAME = re.compile(r"[AB]\.Reference == '([^']+)'")


def forms(text: str) -> list[tuple[str, list]]:
    """The top-level s-expressions of a rule file, each with the `#` comment lines just
    before it. A `#` outside a string comments to the end of its line, as KiCad reads it."""
    out, comments, buf, depth, quoted = [], [], [], 0, False
    for line in text.splitlines():
        if depth == 0 and line.strip().startswith("#"):
            comments.append(line.strip())
            continue
        i = 0
        while i < len(line):
            ch = line[i]
            if quoted:
                buf.append(ch)
                if ch == "\\":
                    i += 1
                    buf.append(line[i] if i < len(line) else "")
                elif ch == '"':
                    quoted = False
            elif ch == "#":
                break
            else:
                if ch == '"':
                    quoted = True
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                if depth > 0 or ch == ")":
                    buf.append(ch)
                if depth == 0 and buf:
                    out.append(("\n".join(comments), parse("".join(buf))))
                    buf, comments = [], []
            i += 1
        if depth > 0:
            buf.append("\n")
        elif not line.strip():
            comments = []
    if depth or quoted:
        raise ValueError("unbalanced rule file")
    return out


def rules(dru: Path) -> list[dict]:
    """The courtyard rules of a rule file: the condition each names, and its floor. A rule
    with `courtyard_clearance` among any of its constraints counts, however it is laid
    out; every `(rule` in the file must parse as one."""
    text = dru.read_text()
    parsed = [(c, f) for c, f in forms(text) if isinstance(f, list) and f and f[0] == "rule"]
    stripped = "\n".join(l for l in text.splitlines() if not l.strip().startswith("#"))
    if len(re.findall(r"\(\s*rule\b", stripped)) != len(parsed):
        raise ValueError(f"{dru}: {len(parsed)} rules parsed of the file's `(rule`")
    out = []
    for comment, rule in parsed:
        if not any(c[1] == "courtyard_clearance" for c in find_all(rule, "constraint")):
            continue
        conds = find_all(rule, "condition")
        if len(conds) != 1:
            # KiCad applies a rule's last condition; this test reads one
            raise ValueError(f"{dru}: rule {rule[1]!r} has {len(conds)} conditions, not one")
        gap = re.search(r"^# body gap: ([\d.]+)mm$", comment, re.M)
        offset = re.search(r"^# one site, offset (-?[\d.]+)mm (-?[\d.]+)mm$", comment, re.M)
        out.append({"name": str(rule[1]), "cond": str(conds[0][1]),
                    "one_site": "# one site" in comment,
                    "offset": (float(offset.group(1)), float(offset.group(2))) if offset else (0.0, 0.0),
                    "min": float(gap.group(1)) if gap else MIN_GAP})
    return out


def footprints(pcb: Path) -> dict:
    out = {}
    for fp in find_all(parse(pcb.read_text()), "footprint"):
        out[str(next(p[2] for p in find_all(fp, "property") if p[1] == "Reference"))] = fp
    return out


def body(fp):
    """The bounding box of the footprint's fabrication outline on the board, or None."""
    pts = []
    for kind in ("fp_line", "fp_rect", "fp_poly", "fp_arc", "fp_circle"):
        for g in find_all(fp, kind):
            if not str(find(g, "layer")[1]).endswith(".Fab"):
                continue
            if kind == "fp_circle":
                c, e = find(g, "center"), find(g, "end")
                r = math.hypot(float(e[1]) - float(c[1]), float(e[2]) - float(c[2]))
                pts += [(float(c[1]) + dx, float(c[2]) + dy) for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r))]
                continue
            pts += [(float(n[1]), float(n[2])) for n in (find(g, k) for k in ("start", "end", "mid")) if n is not None]
            if kind == "fp_poly":
                pts += [(float(xy[1]), float(xy[2])) for xy in find_all(find(g, "pts"), "xy")]
    if not pts:
        return None
    xy = [board_xy(fp, x, y) for x, y in pts]
    return min(p[0] for p in xy), min(p[1] for p in xy), max(p[0] for p in xy), max(p[1] for p in xy)


def gap(a, b) -> float:
    """Distance between two boxes; negative where they overlap."""
    gx = max(a[0] - b[2], b[0] - a[2])
    gy = max(a[1] - b[3], b[1] - a[3])
    return math.hypot(gx, gy) if gx > 0 and gy > 0 else max(gx, gy)


def holes_only(fp) -> bool:
    """Whether every pad of the footprint is a bare non-plated hole."""
    pads = find_all(fp, "pad")
    return bool(pads) and all(str(p[2]) == "np_thru_hole" for p in pads)


def smd_pads(fp):
    out = []
    for p in find_all(fp, "pad"):
        if str(p[2]) != "smd":
            continue
        at, size = find(p, "at"), find(p, "size")
        x, y = board_xy(fp, float(at[1]), float(at[2]))
        w, h = float(size[1]) / 2, float(size[2]) / 2
        if round((float(at[3]) if len(at) > 3 else 0) / 90) % 2:
            w, h = h, w
        out.append((x - w, y - h, x + w, y + h))
    return out


def matches(cond: str, a: str, b: str) -> bool:
    """Whether a rule's condition holds for footprints *a* and *b*. The condition may use
    only `A.Reference == '...'`, `B.Reference == '...'`, `&&`, `||` and parentheses;
    KiCad matches a reference with `*` as a wildcard."""
    expr = NAME.sub(lambda m: f"fnmatch.fnmatchcase({m.group(0)[0].lower()}, {m.group(1)!r})", cond)
    expr = expr.replace("&&", " and ").replace("||", " or ")
    if re.sub(r"fnmatch\.fnmatchcase\([ab], '[^']*'\)|and|or|[()\s]", "", expr):
        raise ValueError(f"condition beyond references: {cond}")
    return eval(expr, {"fnmatch": fnmatch, "a": a, "b": b})


def pairs(rule: dict, fps: dict):
    """The footprint pairs a rule's condition matches, each once."""
    refs = sorted(fps)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if matches(rule["cond"], a, b) or matches(rule["cond"], b, a):
                yield a, b


def problems(widget: Path) -> list[str]:
    dru = widget / f"{widget.name}.kicad_dru"
    if not dru.is_file():
        return []
    found, fps = [], footprints(widget / f"{widget.name}.kicad_pcb")
    for rule in rules(dru):
        matched = list(pairs(rule, fps))
        if not matched:
            found.append(f"{widget.name}: rule {rule['name']!r} names no pair on the board")
        for a, b in matched:
            fa, fb = fps[a], fps[b]
            if str(find(fa, "layer")[1]) != str(find(fb, "layer")[1]):
                continue
            ba, bb = body(fa), body(fb)
            for x, fx, bx in ((a, fa, ba), (b, fb, bb)):
                if bx is None and not holes_only(fx):
                    found.append(f"{widget.name}: {x} has no fabrication outline to check")
            if ba is None or bb is None:
                continue
            if rule["one_site"]:
                ca = ((ba[0] + ba[2]) / 2, (ba[1] + ba[3]) / 2)
                cb = ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
                want = (ca[0] + rule["offset"][0], ca[1] + rule["offset"][1])
                if math.dist(cb, want) > ONE_SITE:
                    found.append(f"{widget.name}: {a} and {b} are one site but {b}'s centre is "
                                 f"({cb[0] - ca[0]:.3f}, {cb[1] - ca[1]:.3f}) mm from {a}'s")
                continue
            g = gap(ba, bb)
            if round(g, 6) < rule["min"]:
                found.append(f"{widget.name}: {a} and {b} bodies {g:.3f} mm apart, the rule allows {rule['min']} mm")
            for x, y, box in ((a, b, bb), (b, a, ba)):
                if any(gap(pad, box) < 0 for pad in smd_pads(fps[x])):
                    found.append(f"{widget.name}: an SMD pad of {x} lies under {y}'s body")
    return found


class WidgetBodiesTest(unittest.TestCase):
    def test_pairs_the_courtyard_rules_ignore_keep_their_bodies_apart(self):
        checked = [w for w in sorted(WIDGETS.iterdir()) if (w / f"{w.name}.kicad_dru").is_file()
                   and any(rules(w / f"{w.name}.kicad_dru"))]
        self.assertTrue(checked)
        self.assertEqual([p for w in checked for p in problems(w)], [])

    def test_a_part_moved_toward_its_neighbour_fails(self):
        """D2 sits 1.43 mm from D1; 0.9 mm closer, their bodies overlap and D1's pads lie
        under D2's body."""
        name = "prog-attiny-isp-usb-header"
        with tempfile.TemporaryDirectory() as tmp:
            w = Path(tmp) / name
            shutil.copytree(WIDGETS / name, w)
            pcb = w / f"{name}.kicad_pcb"
            text = pcb.read_text()
            moved = text.replace("(at 153.422353 110.877344 -90)", "(at 154.322353 110.877344 -90)", 1)
            self.assertNotEqual(moved, text)
            self.assertEqual(problems(w), [])
            pcb.write_text(moved)
            found = problems(w)
        self.assertIn(f"{name}: D1 and D2 bodies -0.271 mm apart, the rule allows 0.05 mm", found)
        self.assertTrue(any("SMD pad of D1 lies under D2" in f for f in found), found)

    def test_alternatives_at_a_stated_offset_are_held_there(self):
        """J2 (DE-15) shares the D-sub widget's site with J1 (DA-15), its body centre
        8.615 mm deeper and level with J1's. J2 moved 3 mm along the edge, or 0.5 mm deeper,
        fails."""
        name = "conn-dsub-db9-da15-de15"
        for at in ("(at 152.9061 112.3186 270)", "(at 153.4061 109.3186 270)"):
            with self.subTest(moved_to=at), tempfile.TemporaryDirectory() as tmp:
                w = Path(tmp) / name
                shutil.copytree(WIDGETS / name, w)
                pcb = w / f"{name}.kicad_pcb"
                text = pcb.read_text()
                moved = text.replace("(at 152.9061 109.3186 270)", at, 1)
                self.assertNotEqual(moved, text)
                self.assertEqual(problems(w), [])
                pcb.write_text(moved)
                found = problems(w)
                self.assertTrue(any(f.startswith(f"{name}: J1 and J2 are one site") for f in found), found)

    def test_a_rule_laid_out_otherwise_is_still_checked(self):
        """The U1/J3 rule on one line, spaces for tabs, another constraint first and the
        severity last: KiCad still ignores the courtyard, so the test must still hold U1
        and J3 apart when J3 moves 4 mm onto U1."""
        name = "prog-attiny-isp"
        with tempfile.TemporaryDirectory() as tmp:
            w = Path(tmp) / name
            shutil.copytree(WIDGETS / name, w)
            dru, pcb = w / f"{name}.kicad_dru", w / f"{name}.kicad_pcb"
            text = dru.read_text()
            start = text.index('(rule "U1 and J3"')
            end = text.index("(min 0mm)))", start) + len("(min 0mm)))")
            cond = re.search(r'\(condition "[^"]*"\)', text[start:end]).group(0)
            dru.write_text(text[:start] + '(rule "U1 and J3"  (constraint clearance (min 0.1mm))'
                           f"    {cond}  (constraint courtyard_clearance (min 0mm)) (severity ignore))"
                           + text[end:])
            self.assertEqual(len(rules(dru)), 4)
            self.assertEqual(problems(w), [])
            board = pcb.read_text()
            moved = board.replace("(at 154.85735 104.3636 -90)", "(at 150.85735 104.3636 -90)", 1)
            self.assertNotEqual(moved, board)
            pcb.write_text(moved)
            found = problems(w)
        self.assertTrue(any(f.startswith(f"{name}: J3 and U1 bodies") for f in found), found)

    def test_a_rule_with_two_conditions_is_refused(self):
        """KiCad applies the last of a rule's conditions, so a second one would change the
        pairs ignored without this test seeing it."""
        with tempfile.TemporaryDirectory() as tmp:
            dru = Path(tmp) / "x.kicad_dru"
            dru.write_text('(version 1)\n(rule "x"\n\t(severity ignore)\n'
                           "\t(condition \"A.Reference == 'U1' && B.Reference == 'J3'\")\n"
                           "\t(condition \"A.Reference == 'U1' && B.Reference == 'J2'\")\n"
                           "\t(constraint courtyard_clearance (min 0mm)))\n")
            with self.assertRaisesRegex(ValueError, "2 conditions"):
                rules(dru)


if __name__ == "__main__":
    unittest.main()
