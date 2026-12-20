# ProtoKit

ProtoKit is an open-source collection of protoboards, stripboards, expansion boards, and layout boards with configured footprints and trace routing. Designed in KiCad to support rapid electronics prototyping and customization.

## Ordering Resources

- [JLC - The Ultimate Guide to PCB Panelization: Tools and Techniques](https://jlcpcb.com/blog/the-ultimate-guide-to-pcb-panelization:-tools-and-techniques)
- [JLC - Technical Guidance: V-Cut Panelization Standards](https://jlcpcb.com/blog/technical-guidance-v-cut-panelization-standards)

## Footprints

All symbols and footprints are available in the [KiCad-Master-Lib](https://github.com/feastorg/KiCad-Master-Lib) repository. However, we always aim to use the native KiCad libraries whenever possible.

## Catalog

[The catalog](catalog.md) lists every board and widget with its origin, licence and status.

## References & Acknowledgements

Several boards and most widgets are ports of other people's designs; the catalog names
the origin of each.

- **Breadboard Widgets** by Stefan Lochbrunner  
  Most of the widgets are ported from his designs.
  - GitHub: [stefan-lochbrunner/breadboard-widgets](https://github.com/stefan-lochbrunner/breadboard-widgets)
  - Hackaday: [Breadboard Widgets Project](https://hackaday.io/project/6332-breadboard-widgets)

- **SUF Electronics Breadboard Modules** by sufzoli  
  The audio jack and USB-B widgets come from these, some through breadboard-widgets.
  - GitHub: [sufzoli/suf-electronics-breadboard](https://github.com/sufzoli/suf-electronics-breadboard)

- **SUF Electronics Voltage Inverter**  
  pwr-voltage-inverter-icl7660 based on SUF's USB inverter module
  - GitHub: [sufzoli/suf-electronics-USB-INV-PM](https://github.com/sufzoli/suf-electronics-USB-INV-PM)
  - Hackaday log: [SUF's Negative Voltage Converter](https://hackaday.io/project/6332-breadboard-widgets/log/22127-sufs-negative-voltage-converter)
