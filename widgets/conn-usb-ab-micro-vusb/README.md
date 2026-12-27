# Conn: USB Micro-AB with VBUS Circuitry

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

Main functionality is to provide "VUSB circuitry" for AVR microcontrollers. Can also be used as generic uUSB breakout by shorting 68R resistor footprints or as breadboard power supply (supplying 5V).

Allows for supplying different voltages by populating the bottom side with desired regulator. The following modes are possible:

- Supply rail and Vcc pin with 5V directly from USB (regulator not populated, short all 3 pads of solder jumper)
- Supply regulator with 5V from USB which in turn supplies rail and Vcc pin (short center and top pad)
- Supply regulator from rail and get regulated voltage on Vcc pin (short center and bottom pad)

In the third mode the rail is also joined to USB VBUS, so a plugged-in cable feeds the rail too.

## circuit

- D- and D+ from the receptacle (USB_D-, USB_D+) reach the header through 68 Ohm
  resistors R2 and R3. A 3.6 V zener (D2, D1) clamps each to GND on the receptacle side,
  and R1 (1.5 kOhm) pulls USB_D- up to VBUS: the low-speed signalling V-USB uses.
- U1, on the back, is a MIC2920A in SOT-223. Microchip's (Micrel) MIC2920A datasheet
  (M9999-021505, February 2005) gives its SOT-223 pins as 1 input, 2 ground, 3 output, tab
  ground: VBUS, GND and VDD here. It requires 10 uF or more on the output, with an ESR
  of about 5 Ohm or less, and allows any larger value (p. 8, "External Capacitors"). C2
  is 22 uF because an 0805 ceramic loses part of its rated capacitance at a 3.3 V bias,
  so a 10 uF part can fall below that minimum. The datasheet advises 0.1 uF on the
  input (C1), and U1 stays in regulation down to a 1 mA load: with
  nothing on VDD, the output is not specified. KiCad has no MIC2920A symbol; U1 uses
  `Regulator_Linear:SPX2920M3-3.3_SOT223`, the pin-compatible SPX2920, with the MIC2920A
  as its value.
- JP1 is the solder jumper of the modes above: pad 1 VDD (top), 2 VRAIL (centre),
  3 VBUS (bottom).

## pinout

| J2 pin | Net |
|---|---|
| 1 (bottom) | GND |
| 2 | ID |
| 3 | D+ (through R3) |
| 4 | D- (through R2) |
| 5 | VDD |

prog-attiny-isp-usb-header's USB header runs the other way (VDD, D-, D+, ID, GND): facing
J2, each of its pins k meets J2's pin 6 - k, the same signal.

| J3 pin | Net |
|---|---|
| 1 | GND |
| 2 | none (beside pin 4, in the rail VRAIL feeds) |
| 3 | none (beside pin 1, in the GND rail) |
| 4 | VRAIL |

The receptacle is a Micro-AB, Amphenol 10104111-0001LF, the part named on the upstream
board: five contacts at 0.65 mm, pin 1 VBUS, 2 D-, 3 D+, 4 ID, 5 GND, and four SMD shell
pads. The land is KiCad's `Connector_USB:USB_Micro-B_Amphenol_10104110_Horizontal`, drawn
for Amphenol's Micro-B of the same family; its contacts sit exactly on the upstream
board's, its shell pads within 0.25 mm. I have not checked it against Amphenol's
10104111 drawing. The shell pads are tied to GND; upstream left them unconnected. The
board edge is 0.52 mm in front of the 10104110 footprint's PCB-edge line, so its outline
overhangs the edge by 0.78 mm instead of the footprint's 1.30 mm; the 10104111 drawing
would say where its front should sit.

The zeners are Vishay TZMC3V6 (MiniMELF), from Vishay's TZM datasheet (doc. 84122,
rev. 1.8), which lists the TZMC (5 %) and TZMB (2 %) series.

J2 and J3 are on the back, their plastic under the board. J2 is one row, so each pin lands
in its own breadboard row; J3's two columns go into a pair of power rails, 7.62 and
10.16 mm from J2, as upstream drew them. Whether a given breadboard's rails sit there I
have not checked.

J2's pin names are on the back only, so they face the breadboard once it is plugged in.
The front has no room for them: D1's and D2's outlines end 0.04 mm from pins 1 and 4,
and beside pins 2, 3 and 5 the resistor lands and a via leave at most 0.64 mm that keeps
0.15 mm from silkscreen, pads and vias, where the shortest name, `ID`, is 0.99 mm wide at
0.8 mm. Right of the pins, 0.25 mm is left before the edge.

C2's reference on the back stays 0.91 mm tall: it sits between J3's outline and the Vcc
label, over a via, and the nearest spot clear for 1.0 mm text is 2.2 mm away, off C2.

## parts dump

- [Amphenol ICC (FCI) - 10104111-0001LF - CONN RCPT USB2.0 MICRO AB SMD RA](https://www.digikey.ca/en/products/detail/amphenol-cs-fci/10104111-0001LF/2350354)
- 1 × MIC2920A-3.3WS (Microchip), SOT-223 ([datasheet](https://ww1.microchip.com/downloads/en/DeviceDoc/mic2920.pdf))
- 2 × TZMC3V6-GS08 (Vishay), 3.6 V zener, MiniMELF ([datasheet](https://www.vishay.com/docs/84122/tzm.pdf))
- 3 × 0603 resistor: 1.5 kOhm, 2 × 68 Ohm
- 2 × 0805 capacitor: 100 nF (C1), 22 uF 10 V or more X5R/X7R (C2; check the part's DC-bias curve)
- 1 × 1x05 2.54 mm pin header, 1 × 2x02 2.54 mm pin header
