# Conn: BNC Right-Angle Jack

## info

An Amphenol 031-5431-1010 right-angle BNC jack at the top edge, with its centre pin and
shield brought out to a two-pin header that plugs into a breadboard. It wires the jack as
the BREAD AQ slices do for their probe inputs (`Slice_AQPH/hardware/ph_amp.kicad_sch`, J2;
also AQDO, AQEC and AQOR): centre pin to the signal, the ground pin and both mounting posts
to ground.

Silkscreen text is 1.0 mm tall with a 0.15 mm stroke throughout, and the project's
`min_text_height` is 1.0 mm.

## pinout

| Header | Pin | Net | Connects to |
|---|---|---|---|
| J2 (back) | 1 (square pad) | SIG | J1 pin 1, the BNC centre contact |
| J2 (back) | 2 | GND | J1 G1 (shield) and the mounting posts MH1, MH2 |

J2 is on the back, its plastic under the board, with its two pins in a row across the
board, 2.54 mm apart: SIG under the jack's centre pin, GND to its left. The front
silkscreen marks GND and SIG beside them.

## parts

| Ref | Value | Land | Note |
|---|---|---|---|
| J1 | Amphenol RF 031-5431-1010 | KiCad-Master-Lib `KMLib_Connectors:03154311010` | symbol `KMLib_Connectors:031-5431-1010_BNC_Coaxial_Right_Angle`; PCB bulkhead receptacle, 15.6 mm tall (Amphenol drawing 31-5431-1010 rev E, 11/29/12) |
| J2 | 1x02 pin header, 2.54 mm | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | |

The jack's square housing sits on the board with its face 0.25 mm inside the top edge, as
on the AQ slices, where the edge is 12.7 mm from the jack's pins. The bulkhead thread and
bayonet overhang the edge by about 21 mm, so the board can mount behind a panel with the
jack's nut. The footprint's courtyard and silkscreen for that overhang fall outside the
board; KiCad's DRC reports nothing for it.

## layout

17.78 x 17.78 mm, two layers, 1 mm corners. J2's pins sit 2.9 mm below the jack's, just clear of the
jack's housing, so the header's joints stay off it. The back is a ground pour that joins the
shield pin, both mounting posts and J2's GND pin; the signal is one 0.25 mm track on the
front, straight from the jack's centre pin to J2.
