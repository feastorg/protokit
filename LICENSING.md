# Licensing

This document summarizes the licensing terms for this repository. It is provided for convenience only and does not constitute a license itself. The complete and legally binding license terms are in the files referenced below.

protokit is a catalog: each item (a folder under `boards/` or `widgets/`) carries its own licence, named in its `item.yaml` and listed in [docs/catalog.md](docs/catalog.md). Many items are ports of other people's designs, and those keep the licence of the design they were ported from. The `LICENSE` file at the root of the repository is the GPL text for the code; it does not license the items.

## Our own work

Copyright © 2025–2026 feastorg and its contributors

- **Hardware** — the designs we drew ourselves (`origin: null` in their `item.yaml`): schematics, PCB layouts, BOMs, manufacturing outputs and other hardware design files, including the `board.py` that generates an item's boards, are licensed under the CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S-2.0).
  - See: [LICENSES/CERN-OHL-S-2.0.txt](LICENSES/CERN-OHL-S-2.0.txt)
  - SPDX-License-Identifier: CERN-OHL-S-2.0
- **Software** — the scripts, tests, build files and CI workflows are licensed under the GNU General Public License version 3.0 or, at your option, any later version (GPL-3.0-or-later).
  - See: [LICENSES/GPL-3.0-or-later.txt](LICENSES/GPL-3.0-or-later.txt) (also the root `LICENSE`)
  - SPDX-License-Identifier: GPL-3.0-or-later
- **Documentation** — documentation we wrote ourselves: the text specific to the software is licensed under GPL-3.0-or-later, the text specific to our hardware under CERN-OHL-S-2.0, and general text is dual-licensed under GPL-3.0-or-later and CERN-OHL-S-2.0, at your option. An item's own README and images take that item's licence, and material quoted or linked from elsewhere keeps its authors' terms.

## Ports of other designs

A port keeps the licence of the design it was ported from, recorded in its `item.yaml` and in the catalog, which credits each upstream author. Ports here are modified from their upstream designs (for example resized, renamed or upgraded to a newer KiCad), and the catalog's origin names the design each one derives from. Where the upstream ships a `LICENSE` file with its copyright notice, that file stays in the item's folder. The licence texts are in `LICENSES/`:

| Licence | Text |
| --- | --- |
| MIT | [LICENSES/MIT.txt](LICENSES/MIT.txt) |
| Apache-2.0 | [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt) |
| CC-BY-4.0 | [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt) |
| CC0-1.0 | [LICENSES/CC0-1.0.txt](LICENSES/CC0-1.0.txt) |

CC-BY-4.0 requires attribution: credit the original author, as the catalog does, when you share the design or a version of it.

## Designs with no stated licence

Items whose licence is `NOASSERTION` derive from designs whose authors state no licence (see the catalog). They are kept here with attribution to their authors. **This repository grants no licence for them**, and they are not relicensed under any of the licences above. Redrawing them from their circuits ([#2](https://github.com/feastorg/protokit/issues/2)) is how they will become our own designs.

## Contributions

For purposes of this project, "Contribution" means any work of authorship, including modifications or additions to existing work, that is intentionally submitted for inclusion. Unless you explicitly state otherwise, a Contribution you submit is licensed as follows, without any additional terms or conditions:

- a new port of a design with a stated licence, or a change to one: under that design's licence;
- documentation: under the licences the Documentation section above gives it;
- any other hardware design, including a new item of our own, a change to the `board.py` of an item of our own, and a change to a `NOASSERTION` item, as far as the change is your own work: under CERN-OHL-S-2.0;
- other code: under GPL-3.0-or-later.

By submitting a Contribution, you represent that you have the right to license it under these terms.

## Patent Notice

GPL-3.0 (Section 11), CERN-OHL-S-2.0 (Section 7) and Apache-2.0 (Section 3) contain express patent provisions. CC0-1.0 (Section 4(a)) expressly waives no patent rights. Users, modifiers, and distributors should review those sections carefully.

## Disclaimer of Warranty and Liability

THIS PROJECT, INCLUDING ALL SOFTWARE AND HARDWARE DESIGNS, IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT.

HARDWARE DESIGNS HAVE NOT BEEN INDEPENDENTLY VERIFIED OR CERTIFIED FOR SAFETY OR REGULATORY COMPLIANCE. ANY PHYSICAL PRODUCTS MANUFACTURED FROM THESE DESIGNS ARE PRODUCED ENTIRELY AT YOUR OWN RISK. THE AUTHORS AND CONTRIBUTORS SHALL NOT BE RESPONSIBLE FOR ANY PERSONAL INJURY, PROPERTY DAMAGE, OR OTHER HARM RESULTING FROM THE USE OR MANUFACTURE OF PRODUCTS BASED ON THESE DESIGNS.

For the complete terms, refer to each licence's own warranty and liability sections.

## No Trademark License

None of these licences grants any trademark rights. This project does not grant permission to use the trade names, trademarks, service marks, or product names of feastorg, its contributors or the upstream authors, except as required for reasonable and customary use in describing the origin of the project.

## Full License Terms

The complete and authoritative licence texts are in the `LICENSES/` directory, one file per SPDX identifier. **In the event of any conflict between this summary and the full licence texts, the full licence texts prevail.**
