# LED: 0805, five

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Five 0805 LEDs, each with its series resistor, between two 1x5 breadboard headers. Break
lines between the strips let the board snap into narrower pieces.

## pinout

| J2 pin (IN) | Net | LED | J1 pin (OUT) |
|---|---|---|---|
| n (1-5, pin 1 at the top, by LED1) | INn | LEDn anode; its cathode through Rn | n, net OUTn |

Lite-On's LTST-C171KRKT datasheet (spec DS22-2000-109, rev. I, which the link below
serves although its path names DS22-2000-073) marks the cathode on the package;
KiCad's `Device:LED` and `LED_SMD:LED_0805_2012Metric` number it pin 1, the anode pin 2.
The LED takes at most 25 mA DC, at 1.5-2.4 V forward. R1-R5 are 1 kOhm, about 3 mA each
from 5 V; choose them for the rail and the LEDs fitted.

The headers are on the back, their plastic under the board, on KiCad-Master-Lib's
`PinHeader_1x05_P2.54mm_Vertical_RoundPad1.4mm`: round 1.4 mm pads on 1.0 mm holes keep
0.25 mm of board to the snap slots and strip ends, 0.95 mm from each pin. Each break line is KiCad's
`Panelization:BreakLine_5h_D0.5mm_P0.85mm`, five 0.5 mm holes, where the upstream board
had five 0.6 mm holes at 0.95 mm.

## parts dump

- 5 × [Lite-On LTST-C171KRKT](https://optoelectronics.liteon.com/upload/download/DS22-2000-073/LTST-C171KRKT.pdf), red 0805 LED
- 5 × 0603 resistor, 1 kOhm
- 2 × 1x05 2.54 mm pin header
