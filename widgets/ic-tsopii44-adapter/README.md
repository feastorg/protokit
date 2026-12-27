# IC: TSOP-II-44 adapter

## info

Based on @stefan-lochbrunner 's https://github.com/stefan-lochbrunner/breadboard-widgets

Breakout for a 400 mil TSOP-II-44 parallel memory with a x16 bus, such as the Infineon
(formerly Cypress) FM22L16 F-RAM, to two 1x22 2.54 mm headers, one each side, in the
order of a DIP-44: J1 pin n is U1 pin n, and J2 pin n is U1 pin 22 + n. Two 0603
capacitors on the back decouple the two VDD/VSS pairs (pins 11/12 and 33/34).

The board is 21.0 x 56.8 mm. J1 and J2 are on the back, their plastic under the board,
in two rows 17.78 mm (0.7 in) apart, each pad 0.76 mm or more from the board edge. On a
solderless breadboard the rows straddle the centre channel, J1 in column c and J2 in
column h, so each of the 44 pins has its own 5-hole strip and columns a-b and i-j stay
free for wires. Every signal runs from its IC pad to a via under the IC and on the back
to its header pin; the front carries the IC, VDD between pins 11 and 33, and each header
pin's net printed beside it.

The three-character pin names (A10-A17, D10-D15, VDD, GND) stay 0.8 mm tall, under the 1.0
mm of the rest. Each sits next to another along the headers' 2.54 mm pitch: at 1.0 mm each
is 2.63 mm long or more (GND 2.82 mm) and overlaps its neighbour, and at 0.9 mm the gap
between neighbours falls to 0.08-0.20 mm, about the space between letters inside a name,
so adjacent names read as one.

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

Rows run from the top of the board, the end with J1's square pin 1; J2's square pin 1 is
at the bottom, so its pins count up the right-hand side as a DIP's do.

| Row | J1 pin | Net | U1 pin | J2 pin | Net | U1 pin |
|---|---|---|---|---|---|---|
| 1 | 1 | A4 | 1 | 22 | A5 | 44 |
| 2 | 2 | A3 | 2 | 21 | A6 | 43 |
| 3 | 3 | A2 | 3 | 20 | A7 | 42 |
| 4 | 4 | A1 | 4 | 19 | ~RD (~OE) | 41 |
| 5 | 5 | A0 | 5 | 18 | ~UB | 40 |
| 6 | 6 | ~CE | 6 | 17 | ~LB | 39 |
| 7 | 7 | D0 | 7 | 16 | D15 | 38 |
| 8 | 8 | D1 | 8 | 15 | D14 | 37 |
| 9 | 9 | D2 | 9 | 14 | D13 | 36 |
| 10 | 10 | D3 | 10 | 13 | D12 | 35 |
| 11 | 11 | VDD | 11 | 12 | GND | 34 |
| 12 | 12 | GND | 12 | 11 | VDD | 33 |
| 13 | 13 | D4 | 13 | 10 | D11 | 32 |
| 14 | 14 | D5 | 14 | 9 | D10 | 31 |
| 15 | 15 | D6 | 15 | 8 | D9 | 30 |
| 16 | 16 | D7 | 16 | 7 | D8 | 29 |
| 17 | 17 | ~WR (~WE) | 17 | 6 | ~ZZ | 28 |
| 18 | 18 | A17 | 18 | 5 | A8 | 27 |
| 19 | 19 | A16 | 19 | 4 | A9 | 26 |
| 20 | 20 | A15 | 20 | 3 | A10 | 25 |
| 21 | 21 | A14 | 21 | 2 | A11 | 24 |
| 22 | 22 | A13 | 22 | 1 | A12 | 23 |

## parts dump

- 1 × Infineon FM22L16-55-TG, 4-Mbit (256K x 16) F-RAM, TSOP-II-44 ([datasheet](https://www.infineon.com/dgdl/Infineon-FM22L16_4_MBIT_(256K_X_16)_F-RAM-DataSheet-v09_00-EN.pdf)), or a CY7C1021BV33/CV33 SRAM as above
- 2 × 100 nF X7R 0603 capacitor, e.g. Samsung CL10B104KB8NNNC
- 2 × 1x22 2.54 mm pin header
