# Programming: ATtiny45/85 ISP Breakout with USB Header

## info

Programming board suitable for ATtiny45/85 microcontrollers. Plugs into a breadboards power rails to minimize required space.

USB version pin compatible with conn-usb-ab-micro-vusb breakout.

The chip sits in U1 (8-pin DIP) or U2 (8-pin SOIC, 208 mil): the two lands share one site,
and one or the other is fitted. The pinout is the same for the ATtiny25.

Silkscreen text is 1.0 mm tall where it fits. `USB` stays 0.8 mm (2.28 mm between the board
edge and J4's outline; 0.86 mm would fit), `PB` 0.8 mm (between two vias 1.0 mm apart) and
the back `C1` 0.8 mm (1.34 mm between the edge and C1's pads); `PB1` is 0.95 mm (1.47 mm
between U1's and D2's outlines).

## pinout

Checked against Microchip (Atmel) ATtiny25/45/85 datasheet 2586Q–AVR–08/2013: Figure 1-1
(PDIP/SOIC pinout) and Table 20-10 (serial programming: MOSI PB0, MISO PB1, SCK PB2, with
RESET held low).

| ATtiny pin | Port | J1 ISP pin | J2 pin | J4 USB pin | Other |
|---|---|---|---|---|---|
| 1 | PB5 / RESET | 5 (RST) | 6 (`5` end) | | R1 10 kΩ to VDD, SW1 to GND |
| 2 | PB3 | | 4 | 2 (D-) | |
| 3 | PB4 | | 5 | 3 (D+) | |
| 4 | GND | 6 | | 5 | J3 pin 4 |
| 5 | PB0 / MOSI | 4 | 1 (`0` end, square pad) | | |
| 6 | PB1 / MISO | 1 | 2 | | D2 (PB1 LED) through R3 300 Ω |
| 7 | PB2 / SCK | 3 | 3 | | |
| 8 | VCC | 2 | | 1 (VDD) | J3 pin 1, C1 10 µF to GND, D1 (power LED) through R2 300 Ω |

- J1 is the Atmel 6-pin ISP header: 1 MISO, 2 VCC, 3 SCK, 4 MOSI, 5 RESET, 6 GND.
- J4 (USB) is VDD, D-, D+, ID, GND. ID (pin 4) connects to nothing here.
  conn-usb-ab-micro-vusb's J2 runs the other way (GND, ID, D+ through R3, D- through R2,
  VDD), so facing it every pin meets its own: J4 pin k meets its pin 6 - k.
- J3 (PWR, 2x2) plugs into a breadboard's power rails: pin 1 is VDD (the `+` mark), pin 4
  GND; pins 2 and 3 only hold the board and connect to nothing.
- SW1 is drawn for the Omron B3F-1000 (6 mm, 6.5 × 4.5 mm terminal pitch): its terminals
  1 and 2 are joined inside, as are 3 and 4 (datasheet A070-E1-08, terminal arrangement),
  and press joins RESET to GND.

## parts dump

- U1 or U2: Microchip ATtiny85-20PU (8P3 DIP, optionally in a socket) or ATtiny85-20SU (8S2 SOIC, 208 mil); ATtiny25/45 parts fit the same lands
- SW1: Omron B3F-1000 tactile switch
- J1: 2x03 2.54 mm pin header; J2: 1x06 2.54 mm socket; J3: 2x02 2.54 mm pin header; J4: 1x05 2.54 mm pin header (only when the board is apart from the USB breakout)
- R1: 10 kΩ 0603; R2, R3: 300 Ω 0603; C1: 10 µF 0805; D1, D2: 0603 LEDs (the upstream board drew 0805 LEDs, whose stock lands would sit 0.03 mm apart here)
