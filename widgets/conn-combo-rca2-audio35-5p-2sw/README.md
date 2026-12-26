# Conn: Dual RCA and 3.5mm Audio Jack Breakout

## info

Based on @sufzoli 's https://github.com/sufzoli/suf-electronics-breadboard

Two RCA jacks (right on top, left at the bottom) and a switched 3.5 mm stereo jack between
them, on one 5-pin 2.54 mm header. Despite the name of the log it came from (audio
breakouts), the board works for composite video too.

## pinout

| Header pin | Net | RCA jacks (J1, J3) | 3.5 mm jack (J2) |
|---|---|---|---|
| 1 (square pad, top) | GND | both sleeves (pin 1) | sleeve (S) |
| 2 | RIGHT | J1's centre (pin 2) | ring (R) |
| 3 | RS | | ring switch (RN) |
| 4 | LS | | tip switch (TN) |
| 5 | LEFT | J3's centre (pin 2) | tip (T) |

The 3.5 mm jack is the Same Sky SJ1-3535NG, on KiCad's
`Jack_3.5mm_CUI_SJ1-3535NG_Horizontal`. Its datasheet (SJ1-353XNG series, rev 1.06,
03/10/2025) numbers the pins 1 sleeve, 2 tip, 3 ring, 4 tip switch and 5 ring switch, which
the footprint names S, T, R, TN and RN. With no plug in, the tip switch closes on the tip
and the ring switch on the ring, so LS reads LEFT and RS reads RIGHT; a plug opens them. Tip
is the left channel and ring the right, as the upstream labels pair them (R with RS, L with
LS).

The RCA jacks are the Same Sky RCJ-041 on KiCad-Master-Lib's `KMLib_Connectors:CUI_RCJ-041`,
the footprint conn-rca uses: pin 1 is the sleeve, pin 2 the centre contact (RCJ-04
datasheet, rev 1.07). Each housing front sits on the board's left edge, and its two front
tabs go through the notches in that edge. The schematic draws them as 2-pin connectors,
pin 1 the sleeve, since KiCad's coaxial symbol numbers the centre 1.

The header is on the back, its plastic under the board. The front label, above the
header, numbers its pins 1 to 5 with their names (1 GND to 5 L); the 3.5 mm jack's body
covers the board beside pins 2 to 5, so the names cannot sit level with their pins. The
board is 33.02 mm tall,
2.54 mm more than the upstream board: the three housings (10, 8.2 and 10 mm) and the
notches clear of the rounded corners need it.

The upstream board was drawn for SparkFun's RCA jack (PRT-08631, PIN, SHELL and SWITCH
pads on 2.3 mm holes, retired) and a Kycon STX-3100-5N 3.5 mm jack; its RCA switch pads
shared the centre's net, so a 2-pin jack loses nothing.

## parts dump

- 2 × [Same Sky (formerly CUI Devices) RCJ-041](https://www.sameskydevices.com/product/resource/rcj-04.pdf), RCA jack, right angle
- 1 × [Same Sky (formerly CUI Devices) SJ1-3535NG](https://www.sameskydevices.com/product/resource/sj1-353xng.pdf), 3.5 mm stereo jack with tip and ring switches, right angle (also -BE, -GR and -PI for a blue, green or pink housing)
- 1 × 1x05 2.54 mm pin header
