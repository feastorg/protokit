# AltbierProto

Solderable breadboard with some SMD component pads.

- The THT holes are at 2.54mm pitch
- The TSSOP/SSOP-20 SMD for CH552T and similar chips also supports the 16, 14 and 8 pin 4.4mm wide varieties of this chip package type
- The SOIC/SOP-16 SMD for CH552G and similar chips also supports the 14 and 8 pin 3.9mm wide varieties of this chip package type
- The USB SMD connector is designed to fit a USB Micro package by Jing Ext which is a Micro B Female USB 2 5 SMD and is available via [LCSC.COM](https://lcsc.com/product-detail/USB-Connectors_Jing-Extension-of-the-Electronic-Co-C77238_C77238.html)
- There are six each of the SMD package sizes 1206, 0805, and 0603 which are all tied to THT holes for easy interconnections

## Checks

The board is drawn, not generated, and has no netlist: every pad and track is
on no net, and KiCad's DRC treats any two such items as different nets. Where
a track and a pad share a solder mask opening, DRC reports a
`solder_mask_bridge`: a track leaving a pad inside the pad's own opening, a
track ending at a pad's edge, and the bus strips that run through a row of
pads. Those joins are drawn on purpose.

The TSSOP-20 and Micro-B USB pads are 0.4 mm wide at 0.65 mm pitch. With the
board's 0.051 mm pad-to-mask clearance, the mask web between neighbouring
pads is 0.148 mm, under the board's 0.25 mm minimum web width, so DRC reports
those pad pairs as `solder_mask_bridge` too.

The mask is left as drawn. `project-board-altbier.kicad_dru` ignores these
bridges between the tracks and the pads of the footprints they join, and
`tests/test_mask_bridges.py` holds what DRC then no longer sees: every track
inside a pad's opening touches the pad, or a track that does, and only the
TSSOP-20's and the Micro-B's own lands share a web under the minimum. A bridge
to an item outside the named tracks and pads still fails DRC. New copper that
touches named copper, such as a track under mask joining two bus pads of one
footprint, passes DRC and that test; `tests/test_copper_clearance.py` catches
it as a change in the board's connected copper groups, which it holds by count
and by size. A short slips through only together with other copper changes
that rebuild exactly the same group sizes.

DRC measures no gap from a track on this board to a pad or another track:
every item is on no net, and KiCad 10 skips a track against the items of its
own net.
`tests/test_copper_clearance.py` measures those gaps against the board's
0.2 mm clearance, and `checks/no-net-clearance.json` accepts the 27 track pairs
under it, as the original design draws them: the tracks fanning out from the
TSSOP-20 lands to the bus strips (0.14 to 0.18 mm) and the tracks from the
Micro-B lands 4 and 5 (0.1813 mm). All are above JLCPCB's 0.10 mm minimum
track spacing and its pad-to-track clearance, "Min. 0.1 mm (stay well above if
possible)". The battery header's F.Cu track from pad 2 used to leave the top rail
at x = 141.48 and pass pad 1's corner at 0.094 mm; the rail now runs on to
x = 139.65 and the track drops straight to pad 2, 0.48 mm from pad 1 (#96).

## Acknowlegement

Based on: [github.com/gowenrw/AltbierProto](https://github.com/gowenrw/AltbierProto)
