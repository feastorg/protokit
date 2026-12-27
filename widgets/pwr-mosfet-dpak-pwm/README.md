# Pwr: DPAK MOSFET PWM Breakout

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

An N-channel MOSFET in DPAK (TO-252) as a single-channel low-side PWM driver,
with a flyback diode across the load for inductive loads (motors, solenoids, relays).

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (CTRL, back) | 1 (`-` on the front, a triangle on the back) | GND | Q1 source, R2 |
| J1 (CTRL, back) | 2 (`CTRL`) | CTRL | Q1 gate through R1 1 kΩ |
| J1 (CTRL, back) | 3 (`+`) | VLOAD | the load supply: J2 pin 1, D1 cathode |
| J2 (OUT, front) | 1 (square pad, `+` on the back) | VLOAD | the load's supply end |
| J2 (OUT, front) | 2 | DRAIN | the load's switched end: Q1 drain (tab), D1 anode |

The load goes between J2's pins; CTRL high turns Q1 on and pulls DRAIN to GND. R2 (10 kΩ)
holds the gate low when CTRL floats. R1 limits the gate current; the upstream BOM notes it
can be a 0 Ω link.

Q1 is drawn for the onsemi (Fairchild) FDD8780, the upstream BOM's part: datasheet
FDD8780/FDU8780 Rev. 1.1, 25 V VDS, ±20 V VGS, VGS(th) 1.2-2.5 V, D-PAK (TO-252) gate 1,
source 3, drain on the tab. The datasheet gives RDS(on) only at VGS 4.5 V (12.0 mΩ
maximum) and 10 V (8.5 mΩ): drive CTRL from 5 V logic. From 3.3 V logic R1 and R2 divide
the gate to about 3.0 V, above the threshold but at no specified RDS(on); switch only light
loads that way, or choose a MOSFET specified at 2.5 V. KiCad's `Package_TO_SOT_SMD:TO-252-2` numbers the tab 2, and
`Transistor_FET:Q_NMOS_GDS` has 1 G, 2 D, 3 S. The stock land sits where the upstream tab
did; its gate and source lands are 0.6 mm nearer the tab, and the tab land is 6.4 x 5.8 mm
(was 4.83 x 5.72). The upstream
board also fitted a SOT-223 MOSFET whose pin 2 is on the tab; the stock TO-252 land does
not, and only DPAK parts fit now.

D1 is a flyback diode across the load, cathode to VLOAD, anode to DRAIN, on the back.
It carries the load's current while an inductor discharges and blocks the load supply
otherwise. Requirement: a Schottky rated at least 40 V reverse (above the FDD8780's own
25 V, so above any load supply the MOSFET can switch), at least 2 A forward, and at most
about 1.2 mm tall: on a breadboard the board stands on J1's plastic, about 2.5 mm on a
common pin header, with D1 underneath. Candidate: Diodes Incorporated DFLS240L (datasheet
DS30516 Rev. 11-2: 40 V, 2.0 A average, PowerDI-123, 0.93-1.00 mm tall, cathode the large
terminal), on KiCad's `Diode_SMD:D_PowerDI-123`, whose large pad 1 is the cathode and
matches the datasheet's land (2.40 and 1.05 mm pads). It clears the breadboard by about
1.5 mm. For a resistive load (LEDs, heaters) D1 can stay off; for a load above 2 A, choose
a larger diode and mount it at the load.

J1 is on the back, its plastic under the board; its three pins are in one column, so each
goes into its own breadboard strip. J2 sits half a pitch (1.27 mm) off J1's grid, so it
cannot plug into the same breadboard: it is a front header for the load's wires. Trim its
pins flush underneath. J1's end pins sit on the centres of the board's rounded corners:
its pads are round, 1.4 mm (KiCad-Master-Lib's
`PinHeader_1x03_P2.54mm_Vertical_RoundPad1.4mm`).

The load current comes in on J1 pin 3 (VLOAD) and returns on pin 1 (GND), through the
breadboard contacts those pins sit in. The header is not the limit: a 2.54 mm header pin
is rated 3 A (Würth Elektronik WR-PHD 61300311121, datasheet revision 003.000). A
breadboard's spring contacts come with no rating and carry less, so for a heavy load,
solder the supply and ground wires to J1's pins.

## parts dump

- Q1: onsemi [FDD8780](https://www.onsemi.com/download/data-sheet/pdf/fdd8780-d.pdf), N-MOSFET, D-PAK (TO-252)
- D1: Diodes Incorporated [DFLS240L](https://www.diodes.com/assets/Datasheets/DFLS240L.pdf), 40 V 2 A Schottky, PowerDI-123
- R1: 1 kΩ 0603; R2: 10 kΩ 0603
- J1: 1x03 (round pads), J2: 1x02, 2.54 mm pin headers
