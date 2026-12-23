# IC: SOIC-16 / TSSOP-16 adapter with a prototyping area

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Breakout for one 16-pin SOIC or TSSOP chip to two 1x08 2.54 mm headers 15.24 mm
(0.6 in) apart, so it plugs across a breadboard's centre channel like a 16-pin DIP. Fit
one chip:

- a SOIC-16 on the front, on U1 (3.9 mm body, JEDEC MS-012, KiCad's `SOIC-16_3.9x9.9mm_P1.27mm`) or U2 (7.5 mm body, SOIC-16W, JEDEC MS-013, `SOIC-16W_7.5x10.3mm_P1.27mm`). U1 and U2 are one site: each pin's two lands sit end to end on one net, as upstream's long lands took either body;
- or a TSSOP-16 on the back, on U3 (4.4 x 5 mm body, 0.65 mm pitch, JEDEC MO-153, `TSSOP-16_4.4x5mm_P0.65mm`).

The lands take any 16-pin chip in these packages, so the nets are named after the SOIC
pin they carry (`/1` to `/16`). J1 pin k carries SOIC pin k and J2 pin k SOIC pin
8+k, the DIP order: pin 1 at the top left, counting down the left and up the right.

The TSSOP is mounted under the board, so its pins run the other way round: TSSOP pin k is
on the header pin that carries SOIC pin 17-k (U3 pin 1 is on J2's top pin,
SOIC pin 16). The front silkscreen numbers the corner header pins for the SOIC, the back
for the TSSOP; the table below gives every pin.

Around the chip, 128 1.0 mm square SMD pads (KiCad-Master-Lib's `Pad_SMD_1.0mm_Square`, 48 on the front, 80 on the back) on a 1.27 mm grid are for wiring parts to its pins. Four of them are on GND, with the ground pours on both faces and the two vias under the chip; the rest connect to nothing. GND reaches no header pin: wire it to the chip's ground pin, or leave it floating.

The headers are on the back, their plastic under the board, on KiCad-Master-Lib's
`PinHeader_1x08_P2.54mm_Vertical_RoundPad1.4mm`: the end pins sit on the centres of the
board's rounded corners, and round 1.4 mm pads keep 0.57 mm of board to the edge there,
where a square pad 1 would come within 0.07 mm. On a solderless breadboard the two
headers straddle the centre channel (columns c and g, say), and each pin has its own 5-hole strip: no two pins share one. A TSSOP on the
back is at most 1.2 mm thick, under the header's 2.5 mm plastic.

## pinout

Rows run from the top of the board, the side of J1's pin 1 and the SOIC's pin 1.

| Row | J1 pin (left) | SOIC pin | TSSOP pin | J2 pin (right) | SOIC pin | TSSOP pin |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 16 | 8 | 16 | 1 |
| 2 | 2 | 2 | 15 | 7 | 15 | 2 |
| 3 | 3 | 3 | 14 | 6 | 14 | 3 |
| 4 | 4 | 4 | 13 | 5 | 13 | 4 |
| 5 | 5 | 5 | 12 | 4 | 12 | 5 |
| 6 | 6 | 6 | 11 | 3 | 11 | 6 |
| 7 | 7 | 7 | 10 | 2 | 10 | 7 |
| 8 | 8 | 8 | 9 | 1 | 9 | 8 |

## parts dump

- 1 × 16-pin chip in SOIC (3.9 or 7.5 mm body) or TSSOP (4.4 mm body)
- 2 × 1x08 2.54 mm pin header
