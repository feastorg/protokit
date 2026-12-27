# Prog: ATMEGA 328 and ATtiny45/85 ISP Breakout

## info

Simple ISP breakout. Order of pins corresponds to ATmega328 DIP so breakout can be plugged in next to it. Jumper wire required for RST, from J5. Also fits ATtiny45/85 with additional jumper for GND.

Has two additional pins to ISP & breadboard headers to allow this board to be used as breakout for e.g. ESP-01's.

A row of 0.5 mm holes (H1–H9) between J1 and J3 is a break line: the part holding J3 and
J2's pins 1 and 2 snaps off. J2 is a single 1x08 header across the line, cut between its
pins 2 and 3 first. Upstream's Eagle board also had milled slots beside the holes, which
the import into KiCad did not keep. Without them 8.2 mm of the 12.7 mm line is solid
board, and the GND pours cross it on both faces: score the line on both faces before
snapping it.

## pinout

Checked against Microchip ATmega48A/PA/88A/PA/168A/PA/328/P datasheet DS40002061B (28-pin
SPDIP pinout) and ATtiny25/45/85 datasheet 2586Q–AVR–08/2013 (Figure 1-1).

| J2 (BB) pin, or J5 | Net | J1 ISP pin | ATmega328P DIP pin beside it | ATtiny25/45/85 pin beside it |
|---|---|---|---|---|
| 1 | AUX2 | | 15 (PB1) | |
| 2 | AUX1 | | 16 (PB2) | |
| 3 | MOSI | 4 | 17 (PB3 / MOSI) | 5 (PB0 / MOSI) |
| 4 | MISO | 1 | 18 (PB4 / MISO) | 6 (PB1 / MISO) |
| 5 | SCK | 3 | 19 (PB5 / SCK) | 7 (PB2 / SCK) |
| 6 | VCC | 2 | 20 (AVCC) | 8 (VCC) |
| 7 | not connected | | 21 (AREF) | |
| 8 | GND | 6 | 22 (GND) | |
| J5 | RST | 5 | wire to pin 1 (RESET) | wire to pin 1 (RESET) |

- J1 is the Atmel 6-pin ISP header: 1 MISO, 2 VCC, 3 SCK, 4 MOSI, 5 RESET, 6 GND.
- J3 (AUX, 1x2) carries AUX1 and AUX2 beside J1 pins 5 and 6, making a 2x4 header with
  J1, as upstream drew it for an ESP-01; J2 pins 2 and 1 bring them to the breadboard. I
  have not checked an ESP-01's pinout against it: an ESP-01 has VCC and GND on diagonal
  corners of its 2x4, so it may not plug straight on.
- RESET is the ATmega's pin 1, across the chip from J2, so no J2 pin can reach it. J2
  pin 7 lands in pin 21's row (AREF) and connects to nothing on the board, so it only
  holds the board. RST is on J5, a single pin beside J4 at the top of the board: take a
  jumper wire from J5 to the ATmega's pin 1. A jumper's 2.54 mm housing on J5 ends
  2.44 mm before the space a 2x3 IDC plug on J1 can take (KiCad's
  `IDC-Header_2x03_P2.54mm_Vertical` shroud cavity, 12.9 x 6.5 mm, reaching 3.91 mm
  past J1's outer pin centre).
- On an ATtiny, J2 pins 3–6 meet pins 5–8, and J2 pins 7 and 8 land in the empty rows
  past the chip. Take a wire from J5 to pin 1 (RESET) and one from J2 pin 8's row to
  pin 4 (GND).
- J4 (PWR, 2x2) plugs into the power rails of a breadboard whose rails lie 7.62 and
  10.16 mm from J2's column: pin 1 is GND (outer rail), pin 4 VCC (inner rail, the `+`
  mark); pins 2 and 3 only hold the board and connect to nothing.
- J2 and J4 are fitted from the back, their plastic under the board, pins down into the
  breadboard, and the board file places them on the back. Every pad of both is round,
  1.4 mm on a 1.0 mm hole (KiCad-Master-Lib's `PinHeader_1x08_P2.54mm_Vertical_RoundPad1.4mm`
  and `PinHeader_2x02_P2.54mm_Vertical_RoundPad1.4mm`): their pin 1 sits on the centre of a
  rounded board corner, where a square 1.7 mm pad would come within 0.07 mm of the edge;
  the round pads keep 0.57 mm. J1, J3 and J5 are fitted from the front, pointing up.

## breadboard check

J2's eight pins lie in one column, so each lands in its own 5-hole strip, and beside an
ATmega328P each meets the pin the table gives: MOSI, MISO, SCK, VCC and GND meet pins
17–20 and 22, and pin 7, in AREF's row, connects to nothing. J4's two columns land on
the rails of a breadboard whose rails lie 7.62 and 10.16 mm from J2's column. J1, J3 and
J5 point up and plug into nothing. The board lies face up, so the holes sit as the board
file draws them seen from the front, and fitting J2 and J4 from the back moves no pin.

The MOSI and RST labels stay 0.8 mm tall, under the 1.0 mm of the other text: each sits on
a via, and at 0.9 mm or more no place level with its pin clears the via by 0.15 mm.

## parts dump

- J1: 2x03 2.54 mm pin header; J2: 1x08 2.54 mm pin header; J3: 1x02 2.54 mm pin header; J4: 2x02 2.54 mm pin header; J5: 1x01 2.54 mm pin header
