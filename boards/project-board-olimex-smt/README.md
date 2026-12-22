# SMT-PROTOBOARD

PCB prototype board with different SMT footprints

## Checks

The board is drawn, not generated, and has no netlist: every pad and track is
on no net, and KiCad's DRC treats any two such items as different nets. Where
a track and a pad share a solder mask opening, DRC reports a
`solder_mask_bridge`: a track leaving a pad inside the pad's own opening, a
track ending at a pad's edge, and the bus strips that run through a row of
pads. Those joins are drawn on purpose. There are more of these than the 199
KiCad lists. The mask is left as drawn.

## Acknowledgement

Derived from [github.com/OLIMEX/SMT-PROTOBOARD](https://github.com/OLIMEX/SMT-PROTOBOARD)
