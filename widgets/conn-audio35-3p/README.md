# Conn: 3.5mm Audio Jack 3-Pole TRS

## info

Based on @sufzoli 's https://github.com/sufzoli/suf-electronics-breadboard

Breakout for a 3.5 mm 3-pole (TRS) audio jack to a 3-pin 2.54 mm header. Despite the name
of the log it came from (audio breakouts), the board works for composite video too.

## pinout

| Header pin | Net | Jack contact |
|---|---|---|
| 1 (square pad, by the RING label) | RING | ring (right channel) |
| 2 | GND | sleeve |
| 3 | TIP | tip (left channel) |

The jack is the Same Sky SJ1-3533NG, on KiCad's `Jack_3.5mm_CUI_SJ1-3533NG_Horizontal`.
Its datasheet (SJ1-353XNG series, rev 1.06, 03/10/2025) numbers the pins 1 sleeve, 2 tip
and 3 ring, which the footprint names S, T and R: 2.0 x 1.0 mm slots for the 1.5 mm wide
terminals, 1.2 (S), 3.6 (T) and 9.1 mm (R) behind the housing front, as the datasheet's
recommended layout places them. The housing front
sits on the board's left edge, and the bushing stands 4 mm past it.

The header is on the back, its plastic under the board, and the labels are on the back
too, so they face the breadboard once it is plugged in. The front has no room for them:
the jack's body outline ends 0.47 mm from the pads, and the pads 0.65 mm from the right
edge. The upstream board's labels read RIGHT, LEFT, GND from pin 3 to pin 1, which its copper
contradicts: the copper took the jack's doubled sleeve pin to header pin 2, its jack pin 2
to header pin 3 and its pin 3 to header pin 1. The silkscreen was wrong; the copper's
pinout is kept, so a board built from an earlier release plugs in the same way, with the
upstream jack's pin 2 read as the tip.

## parts dump

- 1 × [Same Sky (formerly CUI Devices) SJ1-3533NG](https://www.sameskydevices.com/product/resource/sj1-353xng.pdf), 3.5 mm stereo jack, right angle, black
- 1 × 1x03 2.54 mm pin header

The README used to list the Kycon STX-3120-3B and its coloured versions, whose pins do not
fit this board. The SJ1-353XNG series has coloured housings (-BE, -GR, -PI) only on the
switched SJ1-3535NG, which has two more pins and its own footprint.
