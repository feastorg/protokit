# Input: Single Button with Pull Resistor and Dual LED

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Small board that incorporates a button and pull-resistor. Can be plugged into power rails. Depending on which side of a breadboard it is plugged in, acts as pull-up or pull-down. Optional footprints for low-pass filter for debouncing.

has additional over complicated LED breakout to utilize board space. Also added arrow to indicate pull direction.

## pinout

| Pin | Net | Connects to |
|---|---|---|
| J4 (OUTER) | OUTER | R1 (pull resistor) and C2 to BTN |
| J5 (INNER) | INNER | one side of SW1; LED4's cathode |
| J3 (INNER2) | INNER2 | LED3's cathode |
| J1 (SIG1) | SIG1 | BTN through R2; R3 to LED3's anode |
| J2 (SIG2) | SIG2 | R4 to LED4's anode |

BTN is the other side of SW1. R1 is 10 kOhm; R2 (1 kOhm) and C2 (100 nF) are the optional
debounce filter: fit R2 as 0 Ohm and leave C2 off for none. LED3 lights from SIG1 to INNER2,
LED4 from SIG2 to INNER, each through 1 kOhm (R3, R4) on its anode side.

The widget is meant for 3.3-5 V rails. Lite-On gives the LEDs' forward voltage as 1.5-2.4 V
(at 20 mA), so at 5 V each LED draws at most 3.5 mA and its resistor dissipates at most
12 mW; at 3.3 V the LEDs draw 0.9-1.8 mA and are dim. The 0603 resistors (0.1 W, the usual
rating) stay within half their rating up to about 8.5 V.

LED3 and R3 load SIG1. With the board as a pull-up (OUTER at VCC, the inner rail at
ground) and the button released, about 0.3 mA at 5 V flows from VCC through R1, R2, R3 and
LED3, so SIG1 sits near 2 V at 5 V (about 1.65 V at 3.3 V), below an ATmega328P's 0.6 VCC
input-high minimum (DS40002061B, Table 30-1). Leave LED3 and R3 unfitted when SIG1 drives
a logic input. Both LEDs' cathodes are on the inner rail, so they light only with the
inner rail at ground; as a pull-down, each LED is reverse-biased by the full rail whenever
its input is low, which at 5 V is the LTST-C171KRKT's maximum reverse voltage.

SW1 is an Omron B3F-1000 on KiCad's `Button_Switch_THT:SW_TH_Tactile_Omron_B3F-100x`.
Omron's B3F catalogue (A070-E1-08) joins terminals 1-2 and 3-4 inside the switch, 6.5 mm
apart, and switches between the pairs, 4.5 mm apart: footprint pads `1` and `2`, one
`Switch:SW_Push` pin each. The catalogue asks for 1.0 mm holes, which the footprint drills.
The LEDs are Lite-On LTST-C171KRKT (datasheet spec DS22-2000-109, rev. I, which the link
below serves although its path names DS22-2000-073); KiCad numbers the cathode pin 1.

The pins are 1x01 headers on the back, their plastic under the board where a breadboard
header has it (the upstream board drew them on the front), on KiCad-Master-Lib's
`PinHeader_1x01_P2.54mm_Vertical_RoundPad1.4mm`, whose round 1.4 mm pads keep at least 0.5575 mm
from the board's rounded corner.

The back's `S1`, directly above J1, marks the top pin of the J1-J2 column as SIG1, the
button's pin; J2 below it is SIG2, LED4's input. Nothing fits beside the pins themselves:
J1's and J2's pads are 1.14 mm apart, less than a 1.0 mm name's 1.15 mm height and 0.15 mm
either side; left of them and below J2 is the board edge; on the right, LED3's and LED4's
outlines on the front come within 0.04 mm of the pads, and R2 and R4 on the back leave
0.66 mm. The rails carry no label: J3 and J5 sit under SW1 on the front, and C2's
reference fills the back above J3.

The back's R1 reference stays 0.8 mm tall, under the 1.0 mm of the other text: the board
between the pads around it leaves 0.84 mm for its ink, 0.15 mm off each, and 0.9 mm text
draws 1.05 mm.

The B3F has no stand-off: Omron's drawing seats its body on the board. J3 and J5 come up
under it, and J4's solder ring reaches 0.36 mm under its edge, so solder the five pins
first, trim them flush on top and keep the fillets flat, then fit SW1.

The upstream board put R3 and R4 under SW1's body, on the cathode side. They are 0603
parts on the back instead, in the strip between J1 and J2's header bodies and SW1's left
pins, above and below R2, each joined to its LED's anode through a via. Their bodies keep
at least 0.26 mm from the header bodies and 0.72 mm from R2's, and their pads at least
0.35 mm from the board's edge.

The pins are on the 2.54 mm grid: J1, J3 and J4 in one row, J2 and J5 in the next, J1 and
J2 in one column, J3 and J5 in another. In a breadboard's terminal area, either way round,
two pins share a strip, so the board goes across the power rails, its long side across
them: J4 in the outer rail, J3 and J5 in the inner one, which joins INNER2 to INNER, and
J1 and J2 7.62 mm from the inner rail, each in its own terminal strip. That needs a
breadboard whose first terminal row lies three pitches from its inner rail; I have not
checked one.

## parts dump

- 1 × [Omron B3F-1000](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf), 6 x 6 mm tactile switch
- 2 × [Lite-On LTST-C171KRKT](https://optoelectronics.liteon.com/upload/download/DS22-2000-073/LTST-C171KRKT.pdf), red 0805 LED
- 2 × 0805 resistor: 10 kOhm (R1), 1 kOhm (R2)
- 2 × 0603 resistor, 1 kOhm (R3, R4)
- 1 × 0805 capacitor, 100 nF (C2, optional)
- 5 × 1x01 2.54 mm pin header
