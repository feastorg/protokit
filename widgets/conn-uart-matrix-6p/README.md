# Connector: UART matrix, 6 pins

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Takes an FTDI-style 6-pin serial cable or adapter and puts any of its signals on any pin
of a 6-pin breadboard header, chosen with solder jumpers.

## pinout

J2, the FTDI header on the front, follows SparkFun's device-side FTDI header (the upstream
footprint's name, `FTDI_DEVICE_SIDE`): pin 1, the square pad by the GRN label, is DTR.

| J2 pin | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Net | DTR | TX (TXO) | RX (RXI) | VCC | CTS | GND |

TXO and RXI are the device's names for its transmit and receive pins, as the silkscreen
prints them. Those J2 pin names stay 0.8 mm tall: beside the jumpers' pin-1 marks 0.97 mm
is free, and left of the vias between J2's pins at most 0.72 mm, where 1.0 mm text is 1.15 mm across.
TXO alone would fit at 1.0 mm and VCC at 0.9 mm; both keep the column's size.

Each breadboard pin n of J1 (on the back, pin 1 at the square pad) has three 3-pad
solder jumpers, one per row of the matrix (the DTR/TX row at J2's pin 1 end). Bridging a
jumper's centre pad to one side puts that signal on the pin:

| Pad 1 | Pad 3 | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|---|
| DTR | TX | SJ1 | SJ2 | SJ3 | SJ4 | SJ5 | SJ6 |
| RX | VCC | SJ7 | SJ8 | SJ9 | SJ10 | SJ11 | SJ12 |
| CTS | GND | SJ13 | SJ14 | SJ15 | SJ16 | SJ17 | SJ18 |

The jumpers for pins 1-3 are on the front, for pins 4-6 on the back. Bridge at most one
jumper per pin, to one side. They are KiCad's `Jumper:SolderJumper-3_P1.3mm_Open_Pad1.0x1.5mm`, whose outer
pads sit 1.3 mm from the centre, the upstream jumper's 1.524 mm; the tracks and vias that
met the upstream pads stay where they were, on the new pads. A via there sits 0.22-0.29 mm
off its outer pad's centre, away from the centre pad: its 0.6 mm hole reaches up to 0.09 mm,
and its ring 0.24 mm, past the pad's outer edge.

## parts dump

- 2 × 1x06 2.54 mm pin header
