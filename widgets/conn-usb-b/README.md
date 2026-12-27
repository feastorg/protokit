# Conn: USB-B Breakout

## info

Based on @sufzoli 's https://github.com/sufzoli/suf-electronics-breadboard

A full-size USB Type-B receptacle on the board's left edge, broken out to a 4-pin 2.54 mm
header on the right.

## pinout

| Header pin | Net | Receptacle pin |
|---|---|---|
| 1 (square pad) | GND | 4 |
| 2 | VBUS | 1 |
| 3 | D- | 2 |
| 4 | D+ | 3 |

The receptacle is the On Shore USB-B1HSW6, drawn from On Shore's USB-B1HSXX drawing
(rev. G): pins 1 VBUS, 2 D-, 3 D+, 4 GND on a 2.5 x 2.0 mm grid, two 2.3 mm shell legs
12.04 mm apart. KiCad's `Connector_USB:USB_B_OST_USB-B1HSxx_Horizontal` is that pattern.
The shell legs are tied to GND on the back; upstream left them unconnected.

The header is on the back, its plastic under the board. It is one row, so each pin lands
in its own breadboard row.
The front names GND, D- and D+ beside their pins as well, so they show with the board
plugged in. Pin 2 (VBUS) is named on the back only, as VCC: beside pin 2 the
receptacle's pin-1 mark leaves 1.83 mm of front, clear of silkscreen and pad by 0.15 mm,
and `VBUS` is 3.01 mm wide even at 0.8 mm. The front GND is 0.9 mm tall, D- and D+
1.0 mm: between J1's outline and pin 1's pad 2.69 mm is free, and a 1.0 mm GND is 2.82 mm wide.

## parts dump

- [On Shore - USB-B1HSW6 - CONN RCPT TYPEB 4POS R/A](https://www.digikey.ca/en/products/detail/on-shore-technology-inc/USB-B1HSW6/2677743) ([drawing](https://www.on-shore.com/wp-content/uploads/USB-B1HSXX.pdf))
- 1 × 1x04 2.54 mm pin header
