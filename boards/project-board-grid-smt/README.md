# kicad-proto-pcb

OSHW prototyping PCB with common SMD footprints

Made with kicad

Here is how it looks like :

![PCB front](images/pcb-front.png "PCB Front")

Front

![PCB back](images/pcb-back.png "PCB Back")

Back

## Checks

The board is drawn, not generated. It is a port of hyves42's and rxseger's
drawn design, which mixes footprint types (the SOIC-6/SOT-23 sites, the
TQFP-64 fan-out, rails and free pads) in one layout; generating it with
pkidl would replace that design rather than audit it. The schematic
gives every prototyping pad and mounting hole that joins nothing a
no-connect flag.

The SOIC-6 and SOT-23 site references are hidden, as KiCad-Master-Lib has
them: at the board's 0.8 mm minimum text height two references per site do
not fit between the pads.

ERC reports 276 `pin_to_pin`, one per pin beyond the first on each joined
net: 35 on each of the four 36-pad rails, and 1 on each of the 72 SOIC-6 to
SOT-23 and 64 TQFP-64 to fan-out nets. The `protolib` symbols' pins are of
type Unspecified, which ERC warns about when two are connected. No power or
output pin is involved; the connections are meant.

The board's solder mask expansion is 0, as on the generated boards: each mask
opening equals its pad, and the fab applies its own expansion. The 1.0 mm
prototyping pads sit on a 1.27 mm grid, so each opening stays clear of its
neighbours and DRC reports no `solder_mask_bridge`.

## Acknowledgement

Derived from: [github.com/rxseger/kicad-proto-pcb](https://github.com/rxseger/kicad-proto-pcb/tree/curved)
