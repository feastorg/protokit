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
the pad, or a track that does. A bridge to an item outside the named tracks and
pads still fails DRC. New copper that touches named copper, such as a track
under mask joining two bus pads of one footprint, passes DRC and that test;
`tests/test_copper_clearance.py` catches it as a change in the board's
connected copper groups, which it holds by count and by size. A short slips
through only together with other copper changes that rebuild exactly the same
group sizes.

The 23 SSOP strips' holes 1–4 have 1.4 mm pads, a 0.20 mm ring (#95). Between
two strips' hole columns that leaves a 1.14 mm band, which two 0.2032 mm tracks
share, so the tracks there sit 0.2445 mm from the pads and from each other,
under the board's 0.254 mm clearance. The leftmost strip's band ends at a column
of 1.524 mm vias at x = 104.63474 instead, 1.1033 mm wide, so its gaps are
0.2323 mm. DRC does not check them on this no-net board (Refs #96); a test does:
`tests/test_olimex_smt.py` holds each hole 1–4, and each track joined to holes
1–3, to 0.244 mm from all copper it is not joined to (0.232 mm on the leftmost
strip). `project-board-olimex-smt.kicad_dru` holds every plated through-hole pad
to a 0.18 mm annular ring.

DRC measures no gap from a track or via on this board to a pad, track or via,
and none from a track or via to a hole (#96). `tests/test_copper_clearance.py`
measures every such gap against the 0.254 mm
clearance, and `checks/no-net-clearance.json` accepts the 943 item pairs under
it as 30 families, each with its gap and pair count: the band past holes 1–4
above; the SSOP strips' other tracks and vias, as the original design draws
them on every strip (0.1778 mm between the tracks of lands 7 and 8, and
0.227 to 0.2539 mm from tracks to the land vias); the tracks escaping between
the TQFP's 0.5 mm lands and the TQFP and LQFP fan-out (0.195 to 0.252 mm); and
one SD socket track (0.2474 mm). All are above JLCPCB's 0.10 mm minimum
track spacing and its pad-to-track clearance, "Min. 0.1 mm (stay well above if
possible)".

## Acknowledgement

Derived from [github.com/OLIMEX/SMT-PROTOBOARD](https://github.com/OLIMEX/SMT-PROTOBOARD)
