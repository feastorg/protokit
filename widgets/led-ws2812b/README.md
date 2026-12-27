# LED: WS2812B

## info

Based on @stefan-lochbrunner's https://github.com/stefan-lochbrunner/breadboard-widgets

A WS2812B addressable RGB LED with its 100 nF supply capacitor, between an input and an
output header, so that widgets chain: one's OUT plugs into the next one's IN.

## pinout

| Header | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|
| J1 (IN) | GND | DIN | VDD |
| J2 (OUT) | VDD | DOUT | GND |

The WS2812B's pins, per its datasheet (the 5-page WS2812B "Intelligent control LED"
sheet, which prints no maker or revision), are 1 VDD, 2 DOUT, 3 VSS and 4 DIN; KiCad's
`LED:WS2812B` and `LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm` number them the same. The
datasheet gives VDD 3.5-5.3 V and a DIN high level of 0.7 VDD. C1 is on the back, under
the LED.

The headers are on the back, their plastic under the board, 7.62 mm apart. The upstream
board drew SparkFun's offset "locking" header; these are straight pin headers in the same
places.

D1's `1` pin mark, from KiCad's footprint, stays 0.8 mm tall, under the 1.0 mm of the
other text: it sits on a via, and no place within 0.8 mm of it clears the via by 0.15 mm.

## parts dump

- 1 × [WS2812B](https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf) (Worldsemi), 5050 RGB LED
- 1 × 0805 capacitor, 100 nF
- 2 × 1x03 2.54 mm pin header
