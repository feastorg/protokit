# Pwr: Voltage Inverter with ICL7660

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets,
inspired by @sufzoli's [**voltage inverter**](https://github.com/sufzoli/suf-electronics-USB-INV-PM)

An ICL7660 charge pump that makes -VCC from VCC, and on the back an LM1117 adjustable
regulator that makes a positive voltage below VCC (3.3 V as fitted). Fit either or both.

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (RAILS, back) | 1 (square pad, `+`) | VCC | U1 V+, U2 IN, C3 10 µF |
| J1 (RAILS, back) | 2 (`G`) | GND | ground |
| J2 (OUT, back) | 1 (square pad, `REG` beside it) | VREG | U2's output, C4 10 µF tantalum |
| J2 (OUT, back) | 2 (`-`) | VNEG | U1's output, C2 10 µF |

U1's pins, per Renesas's ICL7660/ICL7660A datasheet FN3072 Rev. 7.00 and Analog Devices'
(Maxim's) ICL7660/MAX1044 datasheet 19-4667 Rev. 3: 1 NC, 2 CAP+, 3 GND, 4 CAP-, 5 VOUT,
6 LV, 7 OSC, 8 V+, as the board and KiCad's `Regulator_SwitchedCapacitor:ICL7660` have
them; C1 is the pump capacitor (CAP+ to CAP-), C2 the reservoir. LV and OSC are left open,
as upstream. Renesas specifies the ICL7660 from 3.0 V to 10 V with LV open, and from 1.5 V
to 3.5 V with LV tied to GND: below 3.0 V, tie pin 6 to GND by hand. FN3072 (page 7,
item 6) warns that U1 latches up if its output, pin 5, goes more positive than GND, and
suggests a 1N914 or similar diode across C2, anode to pin 5 and cathode to GND. The board
has no land for it: where a load can pull VNEG above GND, solder one across C2.

U2's pins, per TI's LM1117 datasheet SNOS412Q, Table 6-1 (SOT-223): 1 ADJ, 2 OUT, 3 IN,
tab OUT, as the board and KiCad's `Regulator_Linear:LM1117MP-ADJ` on
`Package_TO_SOT_SMD:SOT-223-3_TabPin2` have them. R1 (124 Ω, OUT to ADJ) and R2 (205 Ω,
ADJ to GND) set VREG = 1.25 V × (1 + R2 / R1) + IADJ × R2 = 3.32 V (+0.01 V at the 60 µA
typical adjust current); TI keeps R1 in 100-200 Ω, and R1's 10 mA covers the LM1117-ADJ's
5 mA minimum load. VCC must be at least VREG plus the dropout (1.2 V typical at 800 mA).
TI asks for at least 10 µF of tantalum on the output, ESR 0.3-22 Ω: C4, an A-case
tantalum (Kyocera AVX TAJA106K016RNJ, 10 µF 16 V, 3 Ω ESR maximum at 100 kHz, datasheet
TDS-PTNO-0024 Rev 3). C4 is on the front, between U1 and J2's pins, its body 0.42 mm
from U1's at the A case's nominal 1.60 mm width and 0.32 mm at the widest (1.80 mm). An
LM1117 fixed version (pin 1 GND) also fits: fit R2 as 0 Ω and leave R1 off.

The upstream board joined U2's output to U1's on one net and one pin ("output uses C2", in
its schematic): fitted together, the regulator's positive output and the inverter's
negative one would short. U2 now has its own output, J2 pin 1 (new), with its own output
capacitor C4; U1's output stays on the pin it had, now J2 pin 2.

J1 and J2 are on the back, their plastic under the board, all four pins in one row on the
2.54 mm grid: each goes into its own breadboard strip.

## parts dump

- U1: Renesas [ICL7660CBAZA](https://www.renesas.com/us/en/document/dst/icl7660-icl7660a-datasheet) (or Analog Devices ICL7660CSA+), SOIC-8
- U2: TI [LM1117MPX-ADJ/NOPB](https://www.ti.com/lit/ds/symlink/lm1117.pdf), SOT-223 (back)
- C1, C2: 10 µF 1206; C3: 10 µF 0805 (back); C4: 10 µF tantalum, EIA 3216-18 (A case, front)
- R1: 124 Ω 0805; R2: 205 Ω 0805 (back)
- J1, J2: 1x02 2.54 mm pin headers
