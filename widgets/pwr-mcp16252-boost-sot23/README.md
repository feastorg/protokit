# Pwr: Boost Converter MCP16252 SOT23

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets
(boost regulator, first designed by @sufzoli).

A Microchip MCP16252 synchronous boost converter: 0.82 V start-up, input below the output,
3.3 V out with the jumper fitted, 5 V without.

Silkscreen text is 1.0 mm tall where it fits. U1's reference stays 0.8 mm, between pad rows
0.95 mm apart; the `5V`/`3.3V` legend is 0.9 mm, the most that clears R2's pads and J3's
outline.

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (IN, back) | 1 (square pad) | VIN | input supply: U1 VIN, L1, C1 4.7 µF, R1 |
| J1 (IN, back) | 2 (the `-` mark) | GND | ground |
| J3 (PWR, back) | 3 (the `+` mark) | VOUT | output: U1 VOUT, C2 and C3 22 µF, R2 |
| J3 (PWR, back) | 2 (the `-` mark) | GND | ground |
| J3 (PWR, back) | 1, 4 | none | hold the board only |
| J2 (EN, front) | 1 | EN | U1 EN; R1 1 MΩ pulls it to VIN |
| JP1 (3.3V/5V, front) | 1, 2 | FB_SEL, VOUT | a jumper across R2 |

U1's pins, per Microchip's MCP16251/2 datasheet DS20005173B (2016), Table 3-1 (SOT-23):
1 SW (L1), 2 GND, 3 EN, 4 VFB, 5 VOUT, 6 VIN, as the board has them. The symbol is
KiCad-Master-Lib's `KMLib_IC_Power:MCP16252T-I-CH_Boost_Regulator`; the land is KiCad's
`Package_TO_SOT_SMD:SOT-23-6`. An MCP16251 fits too: it differs only in shutdown, where it
disconnects the output and the MCP16252 bypasses the input to it.

Output voltage (datasheet Equation 5-1, VOUT = VFB × (1 + RTOP / RBOT), VFB 1.23 V typical,
1.1931-1.2669 V): RBOT is R4 (1 MΩ). With JP1 fitted, RTOP is R3 (1.69 MΩ): 3.31 V
(3.21-3.41 V over VFB's range). Without it, RTOP is R2 + R3 (3.09 MΩ): 5.03 V
(4.88-5.18 V). These are the datasheet's own Examples 2 and 3. EN high (above 70 % of VIN)
runs the converter; pulled low through J2 (below 20 % of VIN) it shuts down, and the
MCP16252 then passes VIN to VOUT.

C2 and C3 are the output capacitors, C3 on the back: the datasheet asks for at least
20 µF "while the output drives load steps between heavy load levels" (section 5.4), and
allows 10 to 47 µF (Table 5-1). Two 10 µF 0805 ceramics would not do: at 5 V DC bias an
0805 X5R part keeps well under its rated value, so the pair would fall below 20 µF. Fit
22 µF 0805 parts rated 10 V or more, X5R or X7R, and check the part's DC-bias curve: the
two must keep 20 µF at the output voltage and stay under 47 µF.

L1 is 4.7 µH (the datasheet recommends 4.7 µH, 2.2-6.8 µH) on KiCad's
`Inductor_SMD:L_1008_2520Metric`, a 2.5 x 2.0 mm land. Choose one whose saturation
current is at least 0.8 A, above the converter's 650 mA typical peak input current. None of the datasheet's Table 5-2 inductors
is 2.5 x 2.0 mm; its smallest, Coilcraft's XPL2010 (1.9 x 2.0 mm, 0.75 A), needs its land
checked against this one before use.

J1 and J3 are on the back, their plastic under the board. J3 plugs into a breadboard's
power rails: VOUT and GND sit diagonally, 2.54 mm apart each way, so each falls in its own
rail; pins 1 and 4 only hold the board. J1's two pins are in one column, 2.54 mm apart:
plug them into two strips, not one. J2 and JP1 are on the front; trim their pins flush
underneath, since in the column of J3's GND pin a pin end would reach the rail.

## parts dump

- U1: Microchip [MCP16252T-I/CH](https://ww1.microchip.com/downloads/en/DeviceDoc/20005173B.pdf), SOT-23-6
- L1: 4.7 µH, 2520 (1008) power inductor
- C1: 4.7 µF 0805; C2, C3: 22 µF 0805, 10 V or more
- R1: 1 MΩ, R2: 1.4 MΩ, R3: 1.69 MΩ, R4: 1 MΩ, all 0603
- J1: 1x02, J2: 1x01 (round pad), JP1: 1x02 with a jumper, J3: 2x02, 2.54 mm pin headers
