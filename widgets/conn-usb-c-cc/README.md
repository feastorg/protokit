# Conn: USB-C with CC resistors

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

A USB 2.0 Type-C receptacle broken out to an 8-pin 2.54 mm header, with 5.1 kOhm
pull-downs on CC1 and CC2, a power LED, and a 2x2 header that puts VUSB and GND on the
breadboard's power rails either way round.

## circuit

- R1 and R2 (5.1 kOhm) pull CC1 and CC2 down separately: the Rd a USB Type-C sink
  presents, so a Type-C source turns VBUS on (5 V, default current).
- D1, the power LED, runs from VUSB through R3 (1 kOhm) to GND, about 3 mA from 5 V.
- The schematic names the supply nets GND and VUSB with labels; the upstream schematic's
  SUPPLY_GND and SUPPLY_VUSB were Eagle power symbols on those same nets.

## pinout

| J2 pin | Net |
|---|---|
| 1 (square, top) | GND |
| 2 | VUSB |
| 3 | SBU2 |
| 4 | CC1 |
| 5 | D- |
| 6 | D+ |
| 7 | SBU1 |
| 8 | CC2 |

| J3 pin | Net |
|---|---|
| 1 | VUSB |
| 2 | to a breadboard rail |
| 3 | to the other rail |
| 4 | GND |

A jumper on J3 joins pin 2 or pin 3 to VUSB (pin 1) or GND (pin 4). Pins 2 and 3 go down
into the two rails; pins 1 and 4 sit over the same two rail lines (pin 1 over pin 2's,
pin 4 over pin 3's), so they must stop short of the breadboard, or they join those rails
whatever the jumpers say.

J3 needs a header that reaches both ways. Like J2, it sits on the back with its plastic
under the board, so the board stands on the plastic and the long pins go into the rails.
KiCad's stock 2.54 mm header model has 2.54 mm of plastic, 6 mm of pin on one side and
3 mm on the other: its short side rises 1.4 mm above a 1.6 mm board, too little for a
jumper. Use an extra-long 2x02 header whose upper side rises at least 5 mm above the
board (about 6.6 mm of pin above the plastic, through the 1.6 mm board), or solder wire
bridges on top instead of jumpers. Either way, cut pins 1 and 4 off below the plastic.

The receptacle is the GCT USB4105-GF-A, drawn from GCT's USB4105 drawing (rev. B4): A1/B12
and A12/B1 GND, A4/B9 and A9/B4 VBUS, A5 CC1, B5 CC2, A6/B6 D+, A7/B7 D-, A8 SBU1, B8 SBU2,
shell GND. KiCad's `Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal`
is that land pattern, and the upstream board's pads, drawn for the Würth 629722000214,
match it within 0.01 mm. GCT sells a 1.20 mm shell stake (USB4105-GF-A-120) beside the
standard 0.95 mm; Würth recommends a 0.8 mm board for its part. Both D+ and both D-
contacts are joined, so the plug works either way up.

J2 is on the back, its plastic under the board, and is one row, so each pin lands in its
own breadboard row. J3 is on the back too (upstream drew it on the front, where a stock
header's 1.4 mm of pin below the board stops short of a breadboard that J2 holds 2.54 mm
below it). On the back the stock numbering puts pin 2 where upstream's pin 3 was: pin 2
is now beside pin 1 (VUSB) and pin 3 beside pin 4 (GND).

Silkscreen text is 1.0 mm tall except: SBU2 and SBU1 stay 0.8 mm (0.84 mm fits between
J1's pads and J2 pin 3, 0.88 mm between D1's name and pin 7), D1's name is 0.9 mm (1.0 mm
does not fit between J1's shell slot and D1's outline), and the back's "USB-C breakout"
stays 0.8 mm (0.83 mm fits between the edge and J2's outline).

## parts dump

- 1 × GCT USB4105-GF-A, USB 2.0 Type-C receptacle ([drawing](https://gct.co/files/drawings/usb4105.pdf))
- 2 × 0603 resistor, 5.1 kOhm; 1 × 0603 resistor, 1 kOhm
- 1 × 0603 LED
- 1 × 1x08 2.54 mm pin header, 1 × 2x02 2.54 mm pin header, 2 jumpers
