# Pwr: Omron G2RL-1 Relay with a Coil Driver

## info

An Omron G2RL-1 SPDT power relay with a 5 V coil, switched by a low-side N-MOSFET from a
3.3 V or 5 V logic input. A diode across the coil absorbs its turn-off surge, as Omron's
drive circuit for the G2RL shows. The contacts come out on a three-way screw terminal; the
logic side plugs into a breadboard on a three-pin header under the board.

IN high turns Q1 on, which pulls the coil's low end (COIL) to GND: the relay operates and
COM moves from NC to NO. R1 (1 kΩ) sits between IN and Q1's gate; R2 (100 kΩ) holds the
gate low while IN floats, so the relay stays released until the logic drives IN. From
3.3 V logic the gate sits at 3.27 V, from 5 V at 4.95 V.

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (logic, back) | 1 | IN | Q1 gate through R1 1 kΩ; R2 100 kΩ to GND |
| J1 (logic, back) | 2 | GND | Q1 source, R2 |
| J1 (logic, back) | 3 | VCOIL | the 5 V coil supply: K1 coil pin A1, D1 cathode |
| J2 (contacts, front) | 3 (top) | COM | K1 pin 11 (Omron's 4), common |
| J2 (contacts, front) | 2 (middle) | NO | K1 pin 14 (Omron's 3), closed to COM while the coil is energised |
| J2 (contacts, front) | 1 (bottom, the pad with square corners) | NC | K1 pin 12 (Omron's 2), closed to COM while the coil is released |

Top and bottom are with J1 on the left and J2's wire entries facing the right-hand edge.
Both sides mark COM, NO and NC beside J2's pins and the header's nets beside J1.

K1 is KiCad's `Relay_THT:Relay_SPDT_Omron_G2RL-1` and `Relay:G2RL-1`. The footprint matches
Omron's PCB mounting holes for the G2RL-1 (catalogue J117-E1-17): five 1.3 mm holes, the
coil pins 7.5 mm apart, COM 20 mm from the coil row and NC and NO 3.5 mm either side of it
on the other row. Omron numbers the pins 1 and 5 (coil), 2 (NC), 3 (NO) and 4 (COM), with
NC the contact nearer the coil; KiCad's footprint names them A1, A2, 12, 14 and 11 at
those holes. The coil has no polarity.

## ratings

Contacts (Omron G2RL-1, flux-protection type, catalogue J117-E1-17, resistive load):

- rated load 12 A at 250 VAC and 12 A at 24 VDC; rated carry current 12 A;
- maximum switching voltage 440 VAC or 300 VDC, maximum switching current 12 A;
- electrical endurance 50,000 operations at 250 VAC 12 A, 30,000 at 24 VDC 12 A;
- dielectric strength 5,000 VAC for 1 min between coil and contacts, 1,000 VAC between
  open contacts; clearance and creepage inside the relay 8 mm minimum.

Coil (5 VDC): 80.0 mA and 62.5 Ω (±10 % at 23 °C), about 400 mW; it operates at 70 % of
5 V (3.5 V) at most and may take 130 % (6.5 V) at most. Supply VCOIL from 5 V: a 3.3 V
rail does not reliably operate the relay.

J2 (Phoenix Contact MKDS 1,5/ 3-5,08, 1715734): 17.5 A nominal, 250 V rated voltage in
overvoltage category III and pollution degree 3 (400 V in III/2); wire 0.14 to 2.5 mm²
rigid or 26 to 14 AWG, 7 mm stripped, 0.5 to 0.6 Nm.

The board is drawn for the relay's 12 A. Each contact net runs as a copper pour on both
layers, about 4.0 mm wide or more on each layer between K1 and J2 (NO 4.0 mm, COM 4.6 mm,
measured on KiCad's zone fill), with two exceptions: NC where it passes K1's NO pin, and
NO, which narrows to 3.0 mm over the last 1.4 mm into J2's pad to keep clear of the pads
beside it. By IPC-2221's formula for outer layers, two 4.0 mm conductors of 35 µm (1 oz)
copper carry 12 A at about 13 °C rise.

NC narrows to 1.85 mm on each layer between K1's NO pin and the board's edge, because the
relay sits on the board's centre line. It is under 4 mm wide for 7.7 mm, about 0.8 mΩ, or
0.11 W at 12 A. The formula gives a long conductor of that width about 45 °C rise; this one
is short and joins wide pours at both ends, which take heat from it. Its rise has not been
measured.

The six contact pads (K1 pins 11, 12 and 14, J2 pins 1 to 3) join their pours solid, an
exception to the thermal reliefs the repository keeps on through-hole pads: spokes would
narrow the 12 A path to their own width, at J2's NO pad two spokes of about 1.1 mm on each
layer. A rule in `pwr-relay-g2rl-1.kicad_dru` makes the exception, for those six pads
only.

## creepage and clearance

- **Contact side to logic side: 13.0 mm** on both layers, as drawn: the contact pours start
  14 mm from the coil pins' centres, and the nearest pads of the two sides (K1's NC pin and coil
  pin A1) are 14.5 mm apart. There is no slot; along the board's surface the creepage is
  the same distance. `pwr-relay-g2rl-1.kicad_dru` holds at least 8 mm, Omron's own figure
  for the relay, between any contact net and any other copper, so DRC fails a change that
  brings them closer.
- **Between contacts**: the pours keep 2.4 mm apart; K1's NC and NO pads are 5.0 mm apart.
  At J2 the stock land leaves 2.48 mm between neighbouring pads (5.08 mm pitch, 2.6 mm
  pads), the terminal block's own spacing. A second rule holds the contact nets at least
  2.4 mm from each other.
- **Contact copper to the board edge**: 0.5 mm, the project's copper-to-edge minimum.

IEC 60664-1:2020, Table F.5 (creepage distances to avoid failure due to tracking), asks
for 250 V r.m.s. at pollution degree 2: 1.0 mm on printed wiring material (all groups
except IIIb), and 1.25, 1.8 and 2.5 mm in material groups I, II and III; at pollution
degree 3, 3.2, 3.6 and 4.0 mm. I read these figures from the 2018 committee draft of that
edition. At pollution degree 2 the pours, 2.4 mm apart, and J2's land, at 2.48 mm, meet the
250 V figure for material groups I and II and the printed-wiring figure, but fall short of
group III's 2.5 mm. Neither meets pollution degree 3.

This is not a mains-rated assembly: no part of the board has been assessed against a
safety standard. Switching mains needs it off the breadboard, in an enclosure, with the
wiring and fusing that the load requires.

## breadboard

J1 is on the back, its plastic under the board; its three pins are in one column on the
2.54 mm grid, so each goes into its own breadboard strip. The board stands on J1's
plastic, about 2.5 mm above the breadboard, and overhangs it; only J1 plugs in. Every
other part on the board is on the front. K1's and J2's leads end about 1.9 mm under the
board, above the breadboard's surface: trim them flush. While the widget sits on a
breadboard, switch only low voltage through J2.

## parts

Each part, its requirement and the candidate it is drawn for:

- **K1**: SPDT power relay, 5 VDC coil, 12 A contacts (the G2RL-1; the 16 A G2RL-1-E has
  a different, eight-pin land). Candidate: Omron G2RL-1 DC5
  ([datasheet](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g2rl.pdf)).
- **Q1**: N-MOSFET, SOT-23, drain-source rating above the 6.5 V coil maximum with margin,
  drain current well above the coil's 88 mA (80 mA + 10 %), RDS(on) specified at 2.5 V
  gate drive so 3.3 V logic turns it fully on. Candidate: AOS AO3400A
  ([datasheet](https://www.aosmd.com/res/datasheets/AO3400A.pdf), Rev 3.1, July 2023): 30 V,
  5.7 A, RDS(on) 48 mΩ maximum at VGS 2.5 V, VGS(th) 0.65 to 1.45 V, VGS ±12 V. At the coil
  current it drops under 5 mV. KiCad's `Transistor_FET:AO3400A` and
  `Package_TO_SOT_SMD:SOT-23`: 1 gate, 2 source, 3 drain, as AOS numbers it.
- **D1**: coil surge diode, reverse rating above the 6.5 V coil maximum with margin,
  forward rating above the coil current it carries while that current decays at turn-off:
  80 mA at 5 V, 116 mA at worst (6.5 V across 62.5 Ω − 10 %, 56.25 Ω), SOD-323. Candidate:
  1N4148WS ([Vishay datasheet](https://www.vishay.com/docs/86455/1n4148ws.pdf), document
  86455, Rev. 1.2, 3 March 2026): 75 V, 150 mA average, 350 mA surge for under 1 s. KiCad's
  `Diode:1N4148WS` on `Diode_SMD:D_SOD-323`, pad 1 the cathode, on VCOIL. A plain diode
  across the coil lengthens the relay's release time.
- **R1** 1 kΩ and **R2** 100 kΩ, 0603.
- **J2**: three-way screw terminal, at least 12 A and 250 V, 5.0 or 5.08 mm pitch. Candidate:
  Phoenix Contact MKDS 1,5/ 3-5,08, 1715734 ([product page](https://www.phoenixcontact.com/us/products/1715734)),
  on KiCad's `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal`,
  its wire entries facing the board's edge. Other 5.08 mm three-way blocks with 1.3 mm holes
  fit the same land.
- **J1**: 1x03 2.54 mm pin header, round 1.4 mm pads (KiCad-Master-Lib's
  `PinHeader_1x03_P2.54mm_Vertical_RoundPad1.4mm`).
