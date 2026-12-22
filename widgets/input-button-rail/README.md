# Input: Single Button with Pull Resistor

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Small board that incorporates a button and pull-resistor. Can be plugged into power rails. Depending on which side of a breadboard it is plugged in, acts as pull-up or pull-down. Optional footprints for low-pass filter for debouncing.

## pinout

| Pin | Net | Connects to |
|---|---|---|
| J2 pin 1 (square pad) | RAIL1 | one side of SW1 |
| J2 pin 2 | RAIL2 | R1 (pull resistor) and C1 to BTN |
| J1 (SIG) | SIG | BTN through R2 |

BTN is the other side of SW1. With J2 pin 1 on the positive rail and pin 2 on ground, R1
pulls SIG low and a press takes it high; turned round, R1 pulls it high and a press takes it
low. R1 is 10 kOhm. R2 (1 kOhm) and C1 (100 nF) are the optional debounce filter: fit R2
as 0 Ohm and leave C1 off for none.

SW1 is an Omron B3F-1000 on KiCad's `Button_Switch_THT:SW_TH_Tactile_Omron_B3F-100x`.
Omron's B3F catalogue (A070-E1-08) joins terminals 1-2 and 3-4 inside the switch, 6.5 mm
apart, and switches between the pairs, 4.5 mm apart: footprint pads `1` and `2`, one
`Switch:SW_Push` pin each. The catalogue asks for 1.0 mm holes, which the footprint drills.

The headers are on the back, their plastic under the board where a breadboard header has
it; the upstream board drew them on the front. J2's body ends 0.16 mm from R1's and 0.59 mm from C1's. J2 pin 2's centre is 0.18 mm
outside the switch body's edge, so its pin and its solder joint's ring (0.675 mm past the
edge) reach under it. The B3F has no stand-off: its body sits on the board. Solder the
headers first, trim J2's pins flush on top and keep the fillets flat, then fit SW1.

## parts dump

- 1 × [Omron B3F-1000](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf), 6 x 6 mm tactile switch
- 2 × 0805 resistor, 10 kOhm (R1) and 1 kOhm (R2)
- 1 × 0805 capacitor, 100 nF (C1, optional)
- 1 × 1x02 and 1 × 1x01 2.54 mm pin header
