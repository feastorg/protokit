# Conn: USB Micro-B

## info

Derived from @sufzoli 's USB-B breakout (https://github.com/sufzoli/suf-electronics-breadboard),
which has no Micro-B board.

A USB Micro-B receptacle on the board's left edge, broken out to the same 4-pin 2.54 mm
header as conn-usb-b.

## pinout

| Header pin | Net | Receptacle pin |
|---|---|---|
| 1 (square pad) | GND | 5 |
| 2 | VBUS | 1 |
| 3 | D- | 2 |
| 4 | D+ | 3 |

The receptacle is the Amphenol 10118194-0001LF, drawn from Amphenol's customer drawing
10118194 (rev. D): five contacts at 0.65 mm, pin 1 VBUS, 2 D-, 3 D+, 4 ID, 5 GND, and
the shell's two front and two rear legs through slotted holes. KiCad's
`Connector_USB:USB_Micro-B_Amphenol_10118194-0001LF_Horizontal` is that layout, with its
edge line on the board edge. ID (pin 4) is not connected. The shell is tied to GND, as on
conn-usb-b.

D+ and VBUS change sides on their way to the header, so each runs part of the way on the
back through a via.

The header is on the back, its plastic under the board. It is one row, so each pin lands
in its own breadboard row.
The front names each pin beside it as well (VBUS, as the net is named, for the back's
VCC), so the names show with the board plugged in.

## parts dump

- [Amphenol ICC (FCI) - 10118194-0001LF - CONN RCPT USB2.0 MICRO B SMD R/A](https://www.digikey.ca/en/products/detail/amphenol-cs-fci/10118194-0001LF/2785389) ([drawing](https://cdn.amphenol-icc.com/media/wysiwyg/files/drawing/10118194.pdf))
- 1 × 1x04 2.54 mm pin header
