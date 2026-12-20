# Design Guidelines

## Design Notes

- All boards are intended for full-size 830-point breadboards.
- Most modules share a consistent form factor for easy panelization.

## Symbols and Footprints

Native KiCad symbols and footprints are preferred. Where a part needs its own, it comes
from [KiCad-Master-Lib](https://github.com/feastorg/KiCad-Master-Lib). Most widgets
still carry the libraries they were imported with, one per widget; replacing them is
tracked in #2 and #4.

**Note:** As a general design rule, each breakout board should rely on no more than one custom symbol or footprint—and this should correspond to the board's primary component. If a design requires multiple unique external parts, it may be a sign the breakout should be split or simplified.
