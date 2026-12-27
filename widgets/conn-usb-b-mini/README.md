# Conn: USB Mini-B Breakout

## info

Derived from @sufzoli 's USB-B breakout (https://github.com/sufzoli/suf-electronics-breadboard),
which has no Mini-B board.

A USB Mini-B receptacle on the board's left edge, broken out to the same 4-pin 2.54 mm
header as conn-usb-b.

## pinout

| Header pin | Net | Receptacle pin |
|---|---|---|
| 1 (square pad) | GND | 5 |
| 2 | VBUS | 1 |
| 3 | D- | 2 |
| 4 | D+ | 3 |

The receptacle is the Würth Elektronik 65100516121 (WR-COM), drawn from Würth's datasheet
(rev. 001.002, 2023-04-27): five contacts at 0.8 mm, pin 1 VBUS, 2 D-, 3 D+, 4 ID, 5 GND,
four SMD shell pads and two 0.9 mm pegs. KiCad's
`Connector_USB:USB_Mini-B_Wuerth_65100516121_Horizontal` is that land pattern. The
receptacle's front sits on the board edge. ID (pin 4) is not connected. The shell pads
are tied to GND, as on conn-usb-b.

D+ and VBUS change sides on their way to the header, so each runs part of the way on the
back through a via.

The header is on the back, its plastic under the board. It is one row, so each pin lands
in its own breadboard row.
The front names each pin beside it as well (VBUS, as the net is named, for the back's
VCC), so the names show with the board plugged in.

## parts dump

- [Würth Elektronik - 65100516121 - CONN RCPT USB2.0 MINI B SMD R/A](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/65100516121/4465561) ([datasheet](https://www.we-online.com/components/products/datasheet/65100516121.pdf))
- 1 × 1x04 2.54 mm pin header
