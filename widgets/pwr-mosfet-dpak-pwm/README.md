# Pwr: DPAK MOSFET PWM Breakout

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

An N-channel MOSFET in DPAK (TO-252) as a single-channel low-side PWM driver,
with a flyback diode across the load for inductive loads (motors, solenoids, relays).

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (CTRL, back) | 1 | GND | Q1 source, R2 |
| J1 (CTRL, back) | 2 | CTRL | Q1 gate through R1 1 kΩ |
| J1 (CTRL, back) | 3 | VLOAD | the load supply: J2 pin 1, D1 cathode |
| J2 (OUT, front) | 1 (square pad) | VLOAD | the load's supply end |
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
Requirement: a Schottky rated above the load supply in reverse voltage (the FDD8780 itself
stops at 25 V) and for the load current forward (it carries the load's current while an
inductor discharges). Candidate: Diodes Incorporated
B340A (datasheet DS30891 Rev. 20-2: 40 V, 3 A, SMA), on KiCad's `Diode_SMD:D_SMA`. For a
resistive load (LEDs, heaters) D1 can stay off. D1 is under the board, at most 2.40 mm
tall (DS30891, SMA dimension J). On a breadboard the board stands on J1's plastic, about
2.5 mm on a common pin header, so D1 clears the breadboard by about 0.1 mm; a header with
thinner plastic puts D1 on it.

J1 is on the back, its plastic under the board; its three pins are in one column, so each
goes into its own breadboard strip. J2 sits half a pitch (1.27 mm) off J1's grid, so it
cannot plug into the same breadboard: it is a front header for the load's wires. Trim its
pins flush underneath. J1's end pins sit on the centres of the board's rounded corners:
its pads are round, 1.4 mm (KiCad-Master-Lib's
`PinHeader_1x03_P2.54mm_Vertical_RoundPad1.4mm`).

## parts dump

- Q1: onsemi [FDD8780](https://www.onsemi.com/download/data-sheet/pdf/fdd8780-d.pdf), N-MOSFET, D-PAK (TO-252)
- D1: Diodes Incorporated [B340A](https://www.diodes.com/assets/Datasheets/ds30891.pdf), 40 V 3 A Schottky, SMA
- R1: 1 kΩ 0603; R2: 10 kΩ 0603
- J1: 1x03 (round pads), J2: 1x02, 2.54 mm pin headers
