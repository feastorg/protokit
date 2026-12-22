# Conn: D-Sub Breakout Board

## info

Breakout for one female D-sub connector: a DA-15, a DE-9 (commonly called DB-9) or a
DE-15 (VGA). Each pin goes to a 15-pin 2.54 mm header, and two 2-pin headers carry the
shell.

## pinout

| Header J3 pin | DA-15 (J1) pin | DE-15 (J2) pin | DE-9 on J1 |
|---|---|---|---|
| 1 (square pad, by the 1 label) | 1 | 1 | 1 |
| 2 | 2 | 2 | 2 |
| 3 | 3 | 3 | 3 |
| 4 | 4 | 4 | 4 |
| 5 | 5 | 5 | 5 |
| 6 | 6 | 6 | |
| 7 | 7 | 7 | |
| 8 | 8 | 8 | |
| 9 | 9 | 9 | 6 |
| 10 | 10 | 10 | 7 |
| 11 | 11 | 11 | 8 |
| 12 | 12 | 12 | 9 |
| 13 | 13 | 13 | |
| 14 | 14 | 14 | |
| 15 | 15 | 15 | |

J4 and J5 (two pins each) and the copper pours on both faces are SHIELD: the mounting
holes of J1 and J2, plated, and the shells through them.

## connectors

Fit one of these, female, right angle:

- **DA-15**: Assmann WSW A-DF 15 A/KG-T2S, on KiCad's
  `DSUB-15_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm`.
- **DE-15**: Assmann WSW A-HDF 15 A-KG/T, on KiCad's
  `DSUB-15-HD_Socket_Horizontal_P2.29x2.54mm_EdgePinOffset8.35mm_Housed_MountingHolesOffset10.89mm`.
- **DE-9**: Assmann WSW A-DF 09 A/KG-T2S, on J1's pins (see below).

The part numbers are from Assmann's drawings ASS 4888 CO rev10 (A-Dx xx A/KG-T2/T2S/...,
T2S: locking bolts, selective gold) and ASS 4897 CO rev15 (A-HDx xx A-KG/x; since rev 13,
T is the version with screwlock and clinch nut, T3 the one without).

The two footprints share the board and are never fitted together:

- **J1 (DA-15) at the front.** Its pin rows are 1.1 and 3.94 mm from the board's left
  edge, where the drawing's 7.2 mm footprint puts them 7.2 and 10.04 mm behind the
  flange: the connector stands 6.1 mm past the edge. Its holes are on the midline between
  the rows, 33.30 mm apart.
- **J2 (DE-15) behind it.** Its rows are 8.85, 11.39 and 13.93 mm from the edge, where
  the drawing puts them 8.89, 11.43 and 13.97 mm behind the flange: it stands 0.04 mm past
  the edge. Its holes are on the middle row, 24.99 mm apart (the footprint draws 25.0).
  Its centre is 1.5 mm from J1's, toward pin 15's end.

Both connectors' pins could not stay at the drawings' distances from one edge: their pin
fields would overlap, on different nets. The holes are KiCad's plated 3.2 mm holes in 4 mm
pads, where the drawings ask for 3.05 mm (A-DF) and 3.4 mm (A-HDF with screwlock); the
4-40 board-lock studs (2.84 mm) pass either.

### DE-9 on J1

A DE-9 has the DA-15's pitch and row spacing, so it fits J1's pins 1-5 and 9-12, its pin 1
in J1's pin 1. Its board-lock peg at the pin 1 end goes into J1's hole there (0.005 mm
off); the peg at the other end would land on J1's pins 7, 8 and 15, so cut that peg off
before fitting it. No board hole takes a DE-9's second peg, and the upstream 0.8 mm pilot
hole meant for it matched no DE-9 hole; it is gone.

## breadboard

The shield headers (J4, J5) are 10.16 mm from J3. Plug the board across the centre
channel, J3 in column f and J4, J5 in column d: each then has its own 5-hole strips. In one
half of the breadboard a shield pin would share a strip with pin 1, 2, 14 or 15.

All three headers are on the back, their plastic under the board.

## parts dump

- 1 × Assmann WSW A-DF 15 A/KG-T2S, or A-HDF 15 A-KG/T, or A-DF 09 A/KG-T2S
- 1 × 1x15 2.54 mm pin header
- 2 × 1x02 2.54 mm pin header
