# SMT-PROTOBOARD

PCB prototype board with different SMT footprints

## Checks

The board is drawn, not generated, and has no netlist: every pad and track is
on no net, and KiCad's DRC treats any two such items as different nets. Where
a track and a pad share a solder mask opening, DRC reports a
`solder_mask_bridge`: a track leaving a pad inside the pad's own opening, a
track ending at a pad's edge, and the bus strips that run through a row of
pads. Those joins are drawn on purpose. The mask is left as drawn.
`project-board-olimex-smt.kicad_dru` ignores these bridges between the tracks
and the pads of the footprints they join, and `tests/test_mask_bridges.py`
holds what DRC then no longer sees: every track inside a pad's opening touches
the pad. A bridge to an item outside the named tracks and pads still fails DRC.
Nothing guards new copper that touches named copper, such as a track under mask
joining two bus pads of one footprint: it passes DRC and the test, and touching
no-net copper raises no clearance error either. Thirteen track ends stop
0.013 to 0.050 mm short of their pad, inside its opening (at the TQFP, LQFP,
SD socket and SOT-89 sites); the test lists them, and they are left as drawn.

## Acknowledgement

Derived from [github.com/OLIMEX/SMT-PROTOBOARD](https://github.com/OLIMEX/SMT-PROTOBOARD)
