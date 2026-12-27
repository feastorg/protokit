# IC: SOIC-20 / TSSOP-20 adapter with a prototyping area

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Breakout for one 20-pin SOIC or TSSOP chip to two 1x10 2.54 mm headers 15.24 mm
(0.6 in) apart, so it plugs across a breadboard's centre channel like a 20-pin DIP. Fit
one chip:

- a SOIC-20 on the front, on U1 (7.5 mm body, JEDEC MS-013, KiCad's `SOIC-20W_7.5x12.8mm_P1.27mm`; upstream's long lands took the same body, and no JEDEC SOIC-20 is narrower);
- or a TSSOP-20 on the back, on U2 (4.4 x 6.5 mm body, 0.65 mm pitch, JEDEC MO-153, `TSSOP-20_4.4x6.5mm_P0.65mm`).

The lands take any 20-pin chip in these packages, so the nets are named after the SOIC
pin they carry (`/1` to `/20`). J1 pin k carries SOIC pin k and J2 pin k SOIC pin
10+k, the DIP order: pin 1 at the top left, counting down the left and up the right.

The TSSOP is mounted under the board, so its pins run the other way round: TSSOP pin k is
on the header pin that carries SOIC pin 21-k (U2 pin 1 is on J2's top pin,
SOIC pin 20). The front silkscreen numbers the corner header pins for the SOIC, the back
for the TSSOP; the table below gives every pin.

The board has no ground pour. Upstream's pours on both faces were connected to nothing but their stitching vias (feastorg/protokit#42), and with any 20-pin chip fitted no header pin is ground on every chip, so I removed the pours and their vias.

Around the chip, 185 1.0 mm square SMD pads (KiCad-Master-Lib's `Pad_SMD_1.0mm_Square_NoPaste`, no solder paste, 83 on the front, 102 on the back) on a 1.27 mm grid are for wiring parts to its pins; none connects to anything. The front rows next to the SOIC's ends reach 0.23 mm under a 7.5 x 12.8 mm body, as upstream's did, so with a SOIC-20 fitted those pads are partly covered. The grid leaves out the front pad by SOIC pin 1, which would cover the land's pin-1 mark.

The headers are on the back, their plastic under the board, on KiCad-Master-Lib's
`PinHeader_1x10_P2.54mm_Vertical_RoundPad1.4mm`: the end pins sit on the centres of the
board's rounded corners, and round 1.4 mm pads keep 0.57 mm of board to the edge there,
where KiCad's 1.7 mm square pad 1 would come within 0.07 mm. On a solderless breadboard the two
headers straddle the centre channel (columns c and g, say), and each pin has its own 5-hole strip: no two pins share one. A TSSOP on the
back is at most 1.2 mm thick, under the header's 2.5 mm plastic.

Silkscreen text is 1.0 mm tall except the back's "TSSOP-20", which stays 0.8 mm: it runs
between the ends of U2's outline, where 0.81 mm fits. At 1.0 mm it fits only about 4.3 mm
off U2, beside the header pins, where it would no longer read as U2's.

## pinout

Rows run from the top of the board, the side of J1's pin 1 and the SOIC's pin 1.

| Row | J1 pin (left) | SOIC pin | TSSOP pin | J2 pin (right) | SOIC pin | TSSOP pin |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 20 | 10 | 20 | 1 |
| 2 | 2 | 2 | 19 | 9 | 19 | 2 |
| 3 | 3 | 3 | 18 | 8 | 18 | 3 |
| 4 | 4 | 4 | 17 | 7 | 17 | 4 |
| 5 | 5 | 5 | 16 | 6 | 16 | 5 |
| 6 | 6 | 6 | 15 | 5 | 15 | 6 |
| 7 | 7 | 7 | 14 | 4 | 14 | 7 |
| 8 | 8 | 8 | 13 | 3 | 13 | 8 |
| 9 | 9 | 9 | 12 | 2 | 12 | 9 |
| 10 | 10 | 10 | 11 | 1 | 11 | 10 |

## parts dump

- 1 × 20-pin chip in SOIC (7.5 mm body) or TSSOP (4.4 mm body)
- 2 × 1x10 2.54 mm pin header
