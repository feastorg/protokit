# Pwr: MOS FET Relay Omron G3VM-61VY4 SOP4

## info

An Omron G3VM-61VY4 MOS FET relay (a photo-MOSFET solid-state relay, 1 Form A): a logic pin
lights its LED through a series resistor, and the output switches a DC or AC load, isolated
from the logic side. The circuit is one channel of the BREAD IOCT slice's solid-state outputs
(`Slice_IOCT/hardware/ssr_out_cpc1002n.kicad_sch`, U8, R12 and D13), drawn here as its own
board.

Silkscreen text is 1.0 mm tall with a 0.15 mm stroke throughout, and the project's
`min_text_height` is 1.0 mm.

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J1 (IN, back) | 1 (square pad) | IN | U1 pin 1, the LED anode |
| J1 (IN, back) | 2 | RTN | R1 1.3 kΩ to U1 pin 2, the LED cathode |
| J2 (OUT, back) | 1 (square pad) | OUT- | U1 pin 4; D1 |
| J2 (OUT, back) | 2 | OUT+ | U1 pin 3; D1 |

Both headers are on the back, their plastic under the board, and each puts its two pins in
one column 2.54 mm apart: plug them into two strips, not one. The front silkscreen marks IN
and RTN beside J1 and - and + beside J2.

Drive IN high against RTN (logic ground) to close the output. From 5 V the LED current is
(5 V - 1.27 V) / 1.3 kΩ = 2.9 mA; from 3.3 V it is 1.6 mA. Omron gives the trigger current
IFT as 1 mA maximum and the operating LED current as 2 mA typical, 25 mA maximum
(Recommended Operating Conditions), so either logic level turns the relay on.

The output is a pair of MOSFETs in series, so it switches either polarity, and D1 is
bidirectional: OUT+ and OUT- are names, and the two terminals are interchangeable. It
switches DC either way round, or AC up to 33 V peak.

That is not true of a load that has a polarity. A valve or coil with a built-in flyback
diode, wired backwards, shorts its supply through that diode as soon as the output closes.
The relay is rated 700 mA continuous and 2.1 A for 100 ms at duty 1/10 (K347-E1, pulse ON
current); a supply that can deliver more can damage it, and a relay that fails shorted no
longer turns the load off. Wire such a load the way its own diode requires.

## ratings

From Omron's datasheet for the G3VM-61VY4/351VY1, K347-E1:

| | G3VM-61VY4 |
|---|---|
| Load voltage, absolute maximum | 60 V AC peak or DC |
| Load voltage, recommended maximum | 48 V |
| Continuous load current | 700 mA (derated 8.3 mA/°C above 50 °C) |
| On resistance | 0.15 Ω typical, 0.3 Ω maximum, at IF 2 mA |
| Turn-on / turn-off | 3 ms / 0.4 ms typical, at IF 2 mA |
| Input-output dielectric strength | 3,750 Vrms, 1 min |

The board's own copper sets a lower isolation figure than the package: the nearest LED-side
and output-side pads (U1's two rows, 4.95 mm between centres, 1.2 mm wide) are 3.75 mm
apart edge to edge, and nothing here was designed or tested to a safety standard. Treat it as functional isolation for low-voltage
work, not as a mains barrier.

D1, the SMF33CA, stands off 33 V in either direction, which is the part number. Above that
it starts to conduct, so with D1 fitted the working load voltage is 33 V or less, DC or AC
peak.

## parts

| Ref | Value | Land | Note |
|---|---|---|---|
| U1 | Omron G3VM-61VY4 | KiCad-Master-Lib `KMLib_Relays:G3VM-61VY4` | symbol `KMLib_Electromechanical:G3VM-61VY4`; pins 1 LED anode, 2 LED cathode, 3 and 4 output |
| R1 | 1.3 kΩ | `Resistor_SMD:R_0603_1608Metric` | LED current, above |
| D1 | SMF33CA TVS, bidirectional | `Diode_SMD:D_SMF` | across the output: clamps an inductive load's turn-off spike under the 60 V rating |

D1 is bidirectional, as the IOCT slice's output TVS diodes are after its change to the
SMF33CA, so the output terminals
can go either way round (see above for a polarised load). MCC's SMF series sheet (SMF5.0A
to SMF200CA, Rev. 4-1, 07/29/2024) gives the SMF33CA a 33 V standoff, breakdown 36.70 to
40.60 V, and a clamp of 53.3 V at 3.8 A, below the relay's 60 V. Distributor listings for
Littelfuse's SMF33CA give the same figures (DigiKey, JLCPCB C1851347); I have not read
Littelfuse's own sheet. An inductive load still wants a flyback diode across it, or D1
takes the coil's energy at every switch-off.

## layout

22.86 x 7.5 mm, two layers, 1 mm corners, all parts on the front but the headers. The
height is D1's 4.7 mm courtyard plus about 1.4 mm each side. J1, R1, U1, D1 and J2 sit on
one centre line, LED side on the left and output on the right; U1's pin rows line up with
the header rows, so every track is straight. The legends sit beside the header pins they
name, and the tracks under them run on the back. The output tracks are 0.6 mm wide for the
700 mA rating.
