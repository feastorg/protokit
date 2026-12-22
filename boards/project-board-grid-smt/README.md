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

The board's solder mask expansion is 0, as on the generated boards: each mask
opening equals its pad, and the fab applies its own expansion. The 1.0 mm
prototyping pads sit on a 1.27 mm grid, so each opening stays clear of its
neighbours and DRC reports no `solder_mask_bridge`.

## Acknowledgement

Derived from: [github.com/rxseger/kicad-proto-pcb](https://github.com/rxseger/kicad-proto-pcb/tree/curved)
