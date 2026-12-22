# Prog: ATMEGA 328 and ATtiny45/85 ISP Breakout

## info

Simple ISP breakout. Order of pins corresponds to ATmega328 DIP so breakout can be plugged in next to it. Jumper wire required for RST. Also fits ATtiny45/85 with additional jumper for GND.

Has two additional pins to ISP & breadboard headers to allow this board to be used as breakout for e.g. ESP-01's.

A row of 0.5 mm holes (H1–H9) between J1 and J3 is a break line: the part holding J3 and
J2's pins 1 and 2 snaps off. J2 is a single 1x08 header across the line, cut between its
pins 2 and 3 first. Upstream's Eagle board also had milled slots beside the holes, which
the import into KiCad did not keep.

## pinout

Checked against Microchip ATmega48A/PA/88A/PA/168A/PA/328/P datasheet DS40002061B (28-pin
SPDIP pinout) and ATtiny25/45/85 datasheet 2586Q–AVR–08/2013 (Figure 1-1).

| J2 (BB) pin | Net | J1 ISP pin | ATmega328P DIP pin beside it | ATtiny25/45/85 pin beside it |
|---|---|---|---|---|
| 1 (square pad) | AUX2 | | 15 (PB1) | |
| 2 | AUX1 | | 16 (PB2) | |
| 3 | MOSI | 4 | 17 (PB3 / MOSI) | 5 (PB0 / MOSI) |
| 4 | MISO | 1 | 18 (PB4 / MISO) | 6 (PB1 / MISO) |
| 5 | SCK | 3 | 19 (PB5 / SCK) | 7 (PB2 / SCK) |
| 6 | VCC | 2 | 20 (AVCC) | 8 (VCC) |
| 7 | RST | 5 | 21 (AREF) | |
| 8 | GND | 6 | 22 (GND) | |

- J1 is the Atmel 6-pin ISP header: 1 MISO, 2 VCC, 3 SCK, 4 MOSI, 5 RESET, 6 GND.
- J3 (AUX, 1x2) carries AUX1 and AUX2 beside J1 pins 5 and 6, making a 2x4 header with
  J1, as upstream drew it for an ESP-01; J2 pins 2 and 1 bring them to the breadboard. I
  have not checked an ESP-01's pinout against it: an ESP-01 has VCC and GND on diagonal
  corners of its 2x4, so it may not plug straight on.
- J2 pin 7 (RST) lands in pin 21's row, AREF, not RESET (pin 1). J2 is one straight
  1x08 header, so plugged in as drawn it joins AREF to RESET, and with the internal 1.1 V
  reference selected AREF would hold the chip in reset. Fit J2 without its pin 7 (or cut
  that pin off) and take RST to the ATmega's pin 1 with a wire from J2's pad 7 (J1 is
  under the programmer's plug). The board is kept as upstream drew it; the defect is
  tracked in #72.
- On an ATtiny, J2 pins 3–6 meet pins 5–8; RST and GND need wires to pins 1 and 4.
- J4 (PWR, 2x2) plugs into a breadboard's power rails: pin 1 is GND, pin 4 VCC (the `+`
  mark); pins 2 and 3 only hold the board and connect to nothing.

## parts dump

- J1: 2x03 2.54 mm pin header; J2: 1x08 2.54 mm pin header; J3: 1x02 2.54 mm pin header; J4: 2x02 2.54 mm pin header
