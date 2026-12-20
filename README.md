# ProtoKit

ProtoKit is an open-source collection of protoboards, stripboards, expansion boards, and layout boards with configured footprints and trace routing. Designed in KiCad to support rapid electronics prototyping and customization.

Boards and widgets are provided as KiCad project files (.pro) along with associated schematic (.sch), PCB layout (.kicad_pcb), and library files.

## Licence

Each item carries its own licence, named in its `item.yaml` and listed in the [catalog](docs/catalog.md). [LICENSING.md](LICENSING.md) gives the details.

- Our own hardware designs: CERN-OHL-S-2.0.
- Scripts, tests, build files and CI workflows: GPL-3.0-or-later. This is the root `LICENSE`, which does not license the items.
- Documentation we wrote: GPL-3.0-or-later and CERN-OHL-S-2.0, as LICENSING.md sets out.
- Ports of other designs keep the licence of the design they were ported from (MIT, Apache-2.0, CC-BY-4.0 or CC0-1.0), with credit to their authors.
- Items whose licence is `NOASSERTION` derive from designs whose authors state no licence. They are kept with attribution, and this repository grants no licence for them.

The licence texts are in `LICENSES/`.
