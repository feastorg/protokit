# LED: 0805, single

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

An 0805 LED and its series resistor on a 2.5 mm strip with a breadboard pin at each end,
to sit between the inside of a breadboard and its power rail.

## pinout

| Pin | Net | Part |
|---|---|---|
| J1 (IN) | IN | LED1 anode |
| J2 (OUT) | OUT | R1, in series with LED1's cathode |

Lite-On's LTST-C171KRKT datasheet (spec DS22-2000-109, rev. I, which the link below
serves although its path names DS22-2000-073) marks the cathode on the package;
KiCad's `Device:LED` and `LED_SMD:LED_0805_2012Metric` number it pin 1, the anode pin 2.
The LED takes at most 25 mA DC, at 1.5-2.4 V forward. R1 is 1 kOhm, about 3 mA from 5 V;
choose it for the rail and the LED fitted.

The pins are 1x01 pin headers on the back, their plastic under the board, on
KiCad-Master-Lib's `PinHeader_1x01_P2.54mm_Vertical_RoundPad1.4mm`: a round 1.4 mm pad on a
1.0 mm hole keeps 0.56 mm of board to the rounded strip end, where KiCad's square 1.7 mm
pad 1 came within 0.06 mm.

## parts dump

- 1 × [Lite-On LTST-C171KRKT](https://optoelectronics.liteon.com/upload/download/DS22-2000-073/LTST-C171KRKT.pdf), red 0805 LED
- 1 × 0805 resistor, 1 kOhm
- 2 × 1x01 2.54 mm pin header
