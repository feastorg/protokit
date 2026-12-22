# IC: TSOP-II-44 adapter

## info

Based on @stefan-lochbrunner 's https://github.com/stefan-lochbrunner/breadboard-widgets

Breakout for a 400 mil TSOP-II-44 parallel memory with a x16 bus, such as the Infineon
(formerly Cypress) FM22L16 F-RAM, to two 2x11 2.54 mm headers, one each side. Every IC pin
has its own header pin. Two 0603 capacitors on the back decouple the two VDD/VSS pairs
(pins 11/12 and 33/34).

The adapter does not plug into a solderless breadboard. Each side has two header columns
2.54 mm apart (J1 at x 137.071 and 139.611 mm, J2 at 157.391 and 159.931 mm), so on a
breadboard both columns of a side land in one 5-hole strip and short neighbouring
signals: A0 to GND, A2 to VDD and so on down each side. Connect it with jumper wires, a
2x11 socket or a ribbon cable.

The nets are named for the FM22L16 (datasheet 001-86188 Rev. *H, Figure 1), and every
one matches its pin there. The silkscreen's `~RD` and `~WR` are the datasheet's `~OE` and
`~WE`. With an FM22L16, drive the `~ZZ` header pin or tie it high (to VDD): the part
sleeps while ZZ is low, and the datasheet says "ZZ must be HIGH for a normal read/write
operation. If unused, tie ZZ pin to VDD". Nothing on the board pulls it up.

The Cypress (now Infineon) CY7C1021 64K x 16 SRAMs fit too: the CY7C1021BV33 (datasheet
38-05148 Rev. *A) and CY7C1021CV33 (38-05132 Rev. *I) share the package, power pins and
bus pins, but differ from the FM22L16 in pins 18-23 and 28 as well as in names:

- address pins 18-21 are A15-A12, so headers `A17`-`A14` carry A15-A12;
- pins 22, 23 and 28 are NC (not connected on the die), so headers `A13`, `A12` and `~ZZ`
  go to NC pins and do nothing with these SRAMs;
- `~UB`/`~LB` are `~BHE`/`~BLE`, and I/O1-I/O16 are D0-D15;
- VCC is 3.3 V ± 10 %; the FM22L16 takes 2.7 to 3.6 V.

## pinout

Rows run from the top of the board, the side with J1's square pin 1. Each header's odd
pins are its outer column, its even pins the inner column next to the IC.

J1, left:

| Row | J1 pin (outer) | Net | U1 pin | J1 pin (inner) | Net | U1 pin |
|---|---|---|---|---|---|---|
| 1 | 1 | A0 | 5 | 2 | GND | 12, 34 |
| 2 | 3 | A1 | 4 | 4 | GND | 12, 34 |
| 3 | 5 | A2 | 3 | 6 | VDD | 11, 33 |
| 4 | 7 | A3 | 2 | 8 | VDD | 11, 33 |
| 5 | 9 | A4 | 1 | 10 | A17 | 18 |
| 6 | 11 | A5 | 44 | 12 | A16 | 19 |
| 7 | 13 | A6 | 43 | 14 | A15 | 20 |
| 8 | 15 | A7 | 42 | 16 | A14 | 21 |
| 9 | 17 | A8 | 27 | 18 | A13 | 22 |
| 10 | 19 | A9 | 26 | 20 | A12 | 23 |
| 11 | 21 | A10 | 25 | 22 | A11 | 24 |

J2, right (its square pin 1 is at the bottom):

| Row | J2 pin (inner) | Net | U1 pin | J2 pin (outer) | Net | U1 pin |
|---|---|---|---|---|---|---|
| 1 | 22 | ~CE | 6 | 21 | D0 | 7 |
| 2 | 20 | ~RD (~OE) | 41 | 19 | D1 | 8 |
| 3 | 18 | ~UB | 40 | 17 | D2 | 9 |
| 4 | 16 | ~LB | 39 | 15 | D3 | 10 |
| 5 | 14 | ~WR (~WE) | 17 | 13 | D4 | 13 |
| 6 | 12 | ~ZZ | 28 | 11 | D5 | 14 |
| 7 | 10 | D15 | 38 | 9 | D6 | 15 |
| 8 | 8 | D14 | 37 | 7 | D7 | 16 |
| 9 | 6 | D13 | 36 | 5 | D8 | 29 |
| 10 | 4 | D12 | 35 | 3 | D9 | 30 |
| 11 | 2 | D11 | 32 | 1 | D10 | 31 |

## parts dump

- 1 × Infineon FM22L16-55-TG, 4-Mbit (256K x 16) F-RAM, TSOP-II-44 ([datasheet](https://www.infineon.com/dgdl/Infineon-FM22L16_4_MBIT_(256K_X_16)_F-RAM-DataSheet-v09_00-EN.pdf)), or a CY7C1021BV33/CV33 SRAM as above
- 2 × 100 nF X7R 0603 capacitor, e.g. Samsung CL10B104KB8NNNC
- 2 × 2x11 2.54 mm pin header
