# kicad-proto-pcb

OSHW prototyping PCB with common SMD footprints

Made with kicad

Here is how it looks like :

![PCB front](images/pcb-front.png "PCB Front")

Front

![PCB back](images/pcb-back.png "PCB Back")

Back

## Checks

The board is drawn, not generated: its schematic joins pads into nets (the
four rails, each SOIC-6 pad to the SOT-23 pad inside it, each TQFP-64 pin
to its fan-out pad), and pkidl writes boards, not schematics. The schematic
gives every prototyping pad and mounting hole that joins nothing a
no-connect flag.

The SOIC-6 and SOT-23 site references are hidden, as KiCad-Master-Lib has
them: at the board's 0.8 mm minimum text height two references per site do
not fit between the pads.

ERC reports `pin_to_pin` on every joined pad pair: the `protolib` symbols'
pins are of type Unspecified, which ERC warns about when two are connected.
No power or output pin is involved; the connections are meant.

The board's solder mask expansion is 0, as on the generated boards: each mask
opening equals its pad, and the fab applies its own expansion. The 1.0 mm
prototyping pads sit on a 1.27 mm grid, so each opening stays clear of its
neighbours and DRC reports no `solder_mask_bridge`.

## Acknowledgement

Derived from: [github.com/rxseger/kicad-proto-pcb](https://github.com/rxseger/kicad-proto-pcb/tree/curved)
