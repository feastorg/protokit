# classic-stripboard

Stripboard: 32 x 48 holes at 2.54 mm on copper strips.

## Checks

The board is drawn, not generated: pkidl's API has no way yet to write its
open-mask tracks, silkscreen lines or text with its own width and height
([feastorg/pkidl#149](https://github.com/feastorg/pkidl/issues/149)). It has
no netlist. Each strip is a line of F.Cu tracks drawn with its own solder mask
opening, so the strip is bare copper, and each hole is an untented via on a
strip. KiCad's DRC treats any
two no-net items as different nets, so it reports a `solder_mask_bridge`
wherever a via and its strip, or two tracks of one strip, share that opening.
The mask is left as drawn: `32x48/classic-stripboard_32x48.kicad_dru` ignores
those bridges between the strips' open-mask 0.75 mm tracks and the 1.524 mm
vias, and `tests/test_mask_bridges.py` holds every such pair to copper that
touches. A bridge to an item outside those two sets still fails DRC. New
copper that touches the strips, such as an open-mask track joining two strips,
passes DRC and that test; `tests/test_copper_clearance.py` catches it as a
change in the board's connected copper groups, which it holds by count and by
size. A short slips through only together with other copper changes that
rebuild exactly the same group sizes. DRC measures no gap from a no-net track
or via to another track or via, so that test also measures the gaps between strips and holes
against the board's 0.2 mm clearance; the closest, 1.016 mm between holes on
neighbouring strips, passes (#96).

Every via joins only its F.Cu strip, which is how a stripboard is built, so
DRC would report each of the 1536 as `via_dangling`. The rule file ignores
`via_dangling` for the 1.524 mm hole vias; a via of another size joined on one
layer still fails. KiCad never reports a no-net via that touches nothing, so
`tests/test_classic_stripboard.py` holds every hole via to a strip.

The OSHW logo on the back copper is a footprint only this board has
(`protokit:OSHW_Logo_6mm_BackCopper`), so KiCad reports its library as
missing (`lib_footprint_issues`). The logo is drawn unmirrored, but its
artwork is left-right symmetric, so it reads correctly from the back.

## Acknowledgement

Derived from [github.com/Grant-Giesbrecht/KiCad_Protoboard](https://github.com/Grant-Giesbrecht/KiCad_Protoboard)
