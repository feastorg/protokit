# Connector: RCA

## info

Based on @sufzoli 's https://github.com/sufzoli/suf-electronics-breadboard

Breakout for two RCA jacks, left and right, to a 3-pin 2.54 mm header. Despite the name of
the log it came from (audio breakouts), the board works for composite video too.

## pinout

| Header pin | Net | Jack contact |
|---|---|---|
| 1 (square pad, bottom) | L | centre of the LEFT jack |
| 2 | GND | sleeve of both jacks |
| 3 | R | centre of the RIGHT jack |

The board is drawn for the Same Sky RCJ-041 from its datasheet (rev 1.07): pin 1 is the
sleeve, pin 2 the centre contact. The footprint is KiCad-Master-Lib's
`KMLib_Connectors:CUI_RCJ-041`, which conn-combo-rca2-audio35-5p-2sw shares. Each jack's housing front sits on the board edge, and its
two front tabs go through the notches in that edge. The upstream board was drawn for a
3-pin jack its sources do not name, which the RCJ-041 does not fit.

## parts dump

- 2 × [Same Sky (Formerly CUI Devices) - RCJ-041 - CONN RCA JACK MONO 3.2MM R/A](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/RCJ-041/408505) ([datasheet](https://www.sameskydevices.com/product/resource/rcj-04.pdf))
- 1 × 1x03 2.54 mm pin header
