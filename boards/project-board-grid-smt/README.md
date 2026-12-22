# kicad-proto-pcb

OSHW prototyping PCB with common SMD footprints

Made with kicad

Here is how it looks like :

![PCB front](images/pcb-front.png "PCB Front")

Front

![PCB back](images/pcb-back.png "PCB Back")

Back

## Checks

The board is drawn, not generated. The schematic gives every prototyping
pad and mounting hole that joins nothing a no-connect flag.

The board's solder mask expansion is 0.254 mm. The 1.0 mm prototyping pads sit
on a 1.27 mm grid, so the mask openings of neighbouring pads overlap and each
grid area is one opening. Most neighbouring pads are on different nets, so
KiCad's DRC reports each overlap as a `solder_mask_bridge`; there are more
than the 199 it lists, so the type is not guarded. The mask is left as
drawn.

## Acknowledgement

Derived from: [github.com/rxseger/kicad-proto-pcb](https://github.com/rxseger/kicad-proto-pcb/tree/curved)
