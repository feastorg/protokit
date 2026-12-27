# Pwr: Buck Converter AP63205 TSOT26

## info

A Diodes AP63205 synchronous buck converter: 3.8 to 32 V in, a fixed 5 V out onto a
breadboard's power rails. The circuit is the 5 V supply of the BREAD slice template
(`Slice_TEMP_NANO_S2L/hardware/slice_template.kicad_sch`, U1 and its parts), drawn here as
its own board with an input range and an inductor for the widget's use.

Silkscreen text is 1.0 mm tall with a 0.15 mm stroke throughout, and the project's
`min_text_height` is 1.0 mm.

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (IN, back) | 1 (square pad) | VIN | input supply: U1 VIN, C1 10 µF, C5 47 µF |
| J1 (IN, back) | 2 | GND | ground |
| J3 (PWR, back) | 3 | VOUT | 5 V output: L1, C3 and C4 22 µF, U1 FB |
| J3 (PWR, back) | 2 | GND | ground |
| J3 (PWR, back) | 1, 4 | none | hold the board only |
| J2 (EN, front) | 1 | EN | U1 EN |

J1 and J3 are on the back, their plastic under the board, as on pwr-mcp16252-boost-sot23.
J3 plugs into a breadboard's power rails: VOUT and GND sit diagonally, 2.54 mm apart each
way, so each falls in its own rail whichever way the board is turned; pins 1 and 4 only hold
the board. J1's two pins are in one column, 2.54 mm apart: plug them into two strips, not
one. J2 is on the front; trim its pin flush underneath.

EN has an internal 1.5 µA pull-up (datasheet section 3, Enable): left open, the converter
runs. Pull J2 below 1.18 V to stop it. J2 also takes an external UVLO divider from VIN, as
the datasheet's Enable section describes; the board carries none.

## parts

Values from Diodes' AP63200/AP63201/AP63203/AP63205 datasheet, DS41326 Rev. 3-2 (November
2024), Table 3 (AP63205, 5 V) and Figure 21:
https://www.diodes.com/assets/Datasheets/AP63200-AP63201-AP63203-AP63205.pdf

| Ref | Value | Land | Note |
|---|---|---|---|
| U1 | AP63205WU-7 (LCSC C2071056) | KiCad-Master-Lib `KMLib_IC_SMD:SOIC_05WU-7_DIO` | symbol `KMLib_IC_Power:AP63205WU-7_Buck_Regulator` |
| L1 | 4.7 µH, Sunlord SWPA4020S4R7MT (LCSC C48427) | `Inductor_SMD:L_Sunlord_SWPA4020S` | Table 3: 4.7 µH |
| C1 | 10 µF 50 V X5R | `Capacitor_SMD:C_1206_3216Metric` | Table 3: 10 µF |
| C2 | 100 nF 50 V | `Capacitor_SMD:C_0805_2012Metric` | bootstrap, BST to SW; Table 3: 100 nF |
| C3, C4 | 22 µF 10 V X5R | `Capacitor_SMD:C_1206_3216Metric` | Table 3: 2 x 22 µF |
| C5 | 47 µF 50 V electrolytic | `Capacitor_SMD:CP_Elec_6.3x7.7` | not in the datasheet: see below |

U1's pins, per the datasheet's pin table: 1 FB, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, as the
board has them. FB goes straight to the output, as Figure 21 shows for the fixed-output
AP63205; its track taps VOUT at C3. An AP63203 (3.3 V) fits the same land; Table 2 then
asks for a 3.9 µH inductor.

L1: the datasheet asks for a DC rating at least 35 % above the load current and a DC
resistance under 100 mΩ (section 10). Sunlord's SWPA series sheet (revised 2019/04/01)
gives the SWPA4020S4R7MT 98 mΩ maximum, a saturation current of 2.35 A (inductance down
30 %) and a heat rating of 1.34 A (40 °C rise). 1.34 A is 34 % above 1 A, a point short of the
35 % asked (0.99 A meets it exactly), and the saturation current is more than twice 1 A,
so I rate the widget a 1 A supply. The footprint matches the sheet's land: 1.1 × 3.7 mm
pads with a 1.9 mm gap. The slice template's 1210 land was not kept: the 4.7 µH 1210 parts a search of
LCSC turned up (Murata LQH32PB4R7NN0L, TDK NLCV32T-4R7M-PF) are rated 1 A or less, under the
template's own 1.4 A saturation figure.

C1 and C5: C1 is a 50 V part so the input can reach the datasheet's 32 V. At 24 V of DC bias a
1206 X5R part keeps well under its 10 µF rating. C5 adds bulk and damping on VIN: with
breadboard leads and a ceramic-only input, plugging in a live supply can ring above the
input voltage, and the AP63205 is rated 35 V DC (40 V for 400 ms). Fit a part rated 50 V.

C3 and C4: the datasheet asks for 22 to 68 µF of output capacitance (section 12). Two
22 µF 1206 parts at 5 V keep about half their rating each, near the bottom of that range.
Check the part's DC-bias curve.

## layout

40.64 x 10 mm, two layers, 1 mm corners. The height is C5's 7.1 mm courtyard plus about
1.4 mm each side. Power runs left to right along the board's centre line: J1, C5, U1, L1,
C3 and C4, J3, with J1's and J3's pins placed about that line and C3 and C4 upright in one
row. The input loop follows the datasheet's Figure 25: C1 sits under U1's VIN and GND pins,
the one part off the line, and C2 beside BST and SW. The legends sit beside the header pins
they name; the VIN and VOUT tracks into J1 and J3, and the EN and FB tracks, run on the
back, so no legend sits on a track. Both layers carry a GND pour, joined by vias.
