# IC: SOIC-16 / TSSOP-16 adapter with prototyping pads and holes

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Breakout for one 16-pin SOIC or TSSOP chip to two 1x08 2.54 mm headers 15.24 mm
(0.6 in) apart, so it plugs across a breadboard's centre channel like a 16-pin DIP. Fit
one chip:

- a SOIC-16 on the front, on U1, KiCad-Master-Lib's `SOIC-16_DualLand_3.9x9.9mm_7.5x10.3mm_P1.27mm`: upstream's long lands (0.6 x 3.56 mm, 2.0 to 5.56 mm from centre) take either body, 3.9 mm (JEDEC MS-012) or 7.5 mm (SOIC-16W, JEDEC MS-013). A wide body's feet (lead tips 5.0 to 5.325 mm from centre, feet 0.4 to 1.27 mm) lie wholly on the lands. A narrow body's lead tips are 2.9 to 3.1 mm from centre, so its feet sit toe first on the lands' inner ends, with the solder fillet at the toe: a 1.27 mm foot's heel can lie up to 0.37 mm inboard of the land, with no heel fillet;
- or a TSSOP-16 on the back, on U2 (4.4 x 5 mm body, 0.65 mm pitch, JEDEC MO-153, KiCad's `TSSOP-16_4.4x5mm_P0.65mm`).

The lands take any 16-pin chip in these packages, so the nets are named after the SOIC
pin they carry (`/1` to `/16`). J1 pin k carries SOIC pin k and J2 pin k SOIC pin
8+k, the DIP order: pin 1 at the top left, counting down the left and up the right.

The TSSOP is mounted under the board, so its pins run the other way round: TSSOP pin k is
on the header pin that carries SOIC pin 17-k (U2 pin 1 is on J2's top pin,
SOIC pin 16). The front silkscreen numbers the corner header pins for the SOIC, the back
for the TSSOP; the table below gives every pin.

Around and under the chip, 97 1.0 mm square SMD pads (KiCad-Master-Lib's `Pad_SMD_1.0mm_Square_NoPaste`, no solder paste, 37 on the front, 60 on the back) on a 1.27 mm grid, and three rows of five 2.54 mm holes (H1, H3 and H2, KiCad-Master-Lib's `PinHeader_1x05_P2.54mm_Vertical_RoundPad1.4mm`, which need no parts fitted) are for wiring parts to its pins. The nets are upstream's:

- H1 and H3, the 2x5 block at the top (upstream's `AVR_ICSP`), take N$1-N$5 and N$6-N$10; each hole has a track to one back pad.
- H2, the row at the bottom, joins each hole to a pad on both faces. Its nets keep upstream's names, VDD, D-, D+, ID and GND, but nothing else on the board connects to them: they are free nodes like N$1-N$10.
- RAIL1 and RAIL2 are two columns of pads between the SOIC's rows (5 front, 3 back each), joined through a via each. The front rail pads sit under a fitted SOIC's body, 0.23 mm from the inner ends of lands 4-13, where a narrow SOIC's feet are soldered, so a bridge there would be hidden: with a SOIC fitted, use the back rail pads.
- The board has no ground pour or ground connection: the net named GND is H2 pin 5 and its two pads, joined by a track on each face.

Four of the IC's pins (1, 2, 15 and 16) reach the TSSOP through vias between the SOIC's rows. The rails and those vias sit 1.27 mm either side of the centre, which is why the SOIC land starts 2.0 mm out: KiCad's narrow SOIC-16 land starts at 1.5 mm and would cover them. The holes H1-H3 are not breadboard pins: in a breadboard they would share strips with J1 and J2's end pins. The grid leaves out the back pad beside TSSOP pin 1, which would cover the land's pin-1 mark.

The headers are on the back, their plastic under the board, on KiCad-Master-Lib's
`PinHeader_1x08_P2.54mm_Vertical_RoundPad1.4mm`: the end pins sit on the centres of the
board's rounded corners, and round 1.4 mm pads keep 0.57 mm of board to the edge there,
where KiCad's 1.7 mm square pad 1 would come within 0.07 mm. On a solderless breadboard the two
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
