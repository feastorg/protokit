# AGENTS.md

Instructions for agents working in this repository.

## What protokit is

A catalog of KiCad designs for prototyping: boards to build circuits on (`boards/`) and
breadboard modules (`widgets/`). It is a catalog, not a Grain: its items are reference
designs and starting points, released together, with no `grain.yaml` each.

An item that is ordered and bench-tested as a product graduates to its own repository,
as a Grain with `grain.yaml` at its root. Its `item.yaml` becomes that `grain.yaml`, and
the catalog keeps a pointer to the new repository or drops the item.

## Layout

```
boards/<item>/      a board; a family keeps one folder per size inside
                    (boards/classic-protoboard/10x24/)
widgets/<item>/     a breadboard module, named [type]-[footprint]-[variant or feature]
                    (docs/widgets/naming-convention.md)
docs/               documentation, published on feastorg.github.io/projects/protokit/;
                    docs/catalog.md is generated
lib/KiCad-Master-Lib
                    a submodule, pinned by commit: the footprints the boards link
                    to and the pkidl board files read
scripts/            catalog.py validates every item.yaml and builds docs/catalog.md;
                    generate.py writes the pkidl items' boards and the library
                    tables; kicad_check.py and build_outputs.py run ERC/DRC
                    and build the fab outputs; stage_site.py completes the
                    Pages site
tests/              their tests
```

Each item folder holds an `item.yaml`; `scripts/catalog.py` documents its fields and
`just check` enforces them. A port of someone else's design lists the designs it derives
from in `origin`, the original first, and keeps the licence of the design it was ported
from. `NOASSERTION` marks a licence nobody has stated: such an item is kept with
attribution and is not relicensed. Our own designs are CERN-OHL-S-2.0, and the code is
GPL-3.0-or-later (`LICENSING.md`). Every licence an item names has its text in
`LICENSES/<SPDX id>.txt`; adding a licence means adding its text there.

The paths are final. A new size of a family is a new folder inside the family's folder;
nothing moves.

## Generated items

An item whose `item.yaml` says `source: pkidl` is generated, not drawn: its `board.py`
defines `boards`, each board by the size folder it is written to, and
`<item>.kicad_pro` holds the design rules its boards share. `just generate` writes each
board and a copy of those rules into its folder; the item's `.gitignore` keeps them out
of git, and `just kicad` and `just outputs` generate first. Change a generated board by
changing `board.py`, never the written file. Today the classic and the matrix
protoboards are generated.

- pkidl is pinned by commit in `pyproject.toml` (`uv.lock`): its API moves between
  commits, so the pin moves on purpose, with the boards regenerated and checked.
- KiCad-Master-Lib is a submodule at `lib/KiCad-Master-Lib`, pinned by commit until it
  tags its releases. Clone with `git clone --recurse-submodules`, or run
  `git submodule update --init` in a clone.
- A size folder holding a board that `board.py` no longer makes stops `just generate`:
  remove the folder by hand.
- DRC fails only a count that rises, so it would pass a generated board that lost its
  mask openings or moved a label onto copper. `tests/test_classic_protoboard.py` reads
  each written board for what #14 accepted: every grid hole open on both faces, the
  edge pads, the M2 holes, labels clear of copper and the logo centred.
  `tests/test_matrix_protoboard.py` does the same for #21: the pads between the holes,
  the one-sided set's thin back rings and back plane, and hidden references. A
  generated family keeps such a test.
- The boards' solder mask expansion is 0 (pkidl writes it so): openings equal the
  copper, as KiCad advises and fabs expect, who apply their own.

## Commands

```sh
just check     # validate every item.yaml, check docs/catalog.md is current, run the tests
               # (in uv's environment, with the lib/ submodule)
just catalog   # rebuild docs/catalog.md after editing an item.yaml
just generate  # write the generated items' boards (needs uv and the lib/ submodule)
just lib-tables  # rewrite the drawn boards' fp-lib-tables and the schematics' sym-lib-tables
```

CI runs `just check` on every pull request, and `just kicad` in the KiCad image
bread-infra pins (KiCad 10.0.4): ERC and DRC on every item against
`checks/kicad-baseline.json`, which records the KiCad version it was measured with. DRC
runs on refilled copper zones, as the fab outputs are plotted, not on the fills the
board stores.

- A violation type the baseline lacks fails it; a count fails once it is more than
  max(2, 2%) above the baseline in each of three runs.
- KiCad's DRC reports at most 199 violations of a type (499 for clearance), so a DRC
  type whose baseline count is at that ceiling cannot show new violations. Such types
  are not guarded, and every run lists them; a guarded count may not reach its
  ceiling. ERC has no such limit, and every ERC count is guarded.
- A kicad-cli of another version than the baseline's is refused: counts differ between
  versions, so a local KiCad usually cannot run `just kicad` against CI's baseline.
- Every run uploads what it measured as the `kicad-baseline` artifact. Committing that
  file as `checks/kicad-baseline.json` records a new project, a change that is meant, or
  a count that fell. Commit it only for a board that changed: KiCad's counts drift by
  one or two on an unchanged board (protoplus's hole_clearance has read 143 and 144),
  and a baseline lowered by drift fails later runs. Read the JSON diff before
  committing, too: a guarded DRC count that reaches its ceiling (199, or 499 for
  clearance) stops being guarded once committed.
- A DRC violation that is not a defect is excluded where KiCad keeps exclusions, in the
  board's `.kicad_pro` (`board.design_settings.drc_exclusions`), as a `[key, reason]`
  pair: the reason says why it is not a defect. KiCad 10 writes each exclusion as such a
  pair, its comment the reason. Written by hand, a key starts `<type>|<x nm>|<y nm>|`, the
  marker's position (where KiCad draws it, on a pad for a pad's violation, not
  necessarily any item's position in the JSON report), and goes on, per KiCad's
  `pcb_marker.cpp`:
  - most types: `<item uuid>|<other item uuid, or 00000000-0000-0000-0000-000000000000>`;
  - `starved_thermal`: `<zone uuid>|<pad uuid>|<layer>`, one key per layer;
  - `copper_sliver` and the generic types: `<item uuid>|<layer>`;
  - `unconnected_items`: `<layer>|<marker type>|<item uuid>|<other item uuid>`.

  `kicad_check.py` counts an excluded violation as `excluded:<type>`, so the
  exclusion shows in the baseline diff and in the output of every run of a project the
  baseline holds. It fails an exclusion with no reason, or one that matches no violation
  (a key that is wrong, written by hand or gone stale), whatever the baseline holds. Review an exclusion as you would the fix it
  stands in for.
- A violation a footprint's designed geometry makes on every copy, too many to exclude
  key by key, is ignored instead by a rule in the board's `<project>.kicad_dru`, beside
  its `.kicad_pro`, as protoplus's node pads are (#48). The rule is `(severity ignore)`
  and scoped to pairs between pads of that footprint
  (`A.memberOfFootprint('<lib>:<name>') && B.memberOfFootprint(...)`), never to a type
  board-wide (except `bridged_mask`, which cannot be scoped to pairs: see below), so
  every other item keeps the board's rules. `via_dangling` has no `B` either, so
  classic-stripboard's rule names its hole vias by size and drill, and
  `tests/test_classic_stripboard.py` holds what it hides (#92). Silkscreen clipped by a
  mask opening (`silk_over_copper` on a board with a mask web) has no `B` and no key a
  hand can write; project-board-olimex-smt's footprint-wide rule for it is described
  below, with the `.kicad_dru` rules that stand in for exclusions. A pair rule lists each
  constraint the pairs trip, since KiCad reports a pair silenced under one constraint under the next
  it fails (until KiCad-Master-Lib numbered protoplus's tabs, the tabs over their holes'
  rings that KiCad reported as `clearance` moved to `hole_clearance`).
  Every value carries its unit (`0.2mm`): KiCad 10 drops a bare number without a word.
  An ignored violation is not reported at all, so `kicad_check.py` cannot count it as
  `excluded:<type>`: the rule file, with a comment saying why the geometry is no defect,
  is the record. A test of the board then holds what the rule stops DRC seeing
  (`tests/test_protoplus.py`: every node on its grid point). Where the
  footprint's gap is a fixed land spacing, as on project-board-olimex-smt's fine-pitch
  packages (and the seams between its SSOP strips, pads of two copies), the rule lowers
  the constraint to that gap instead of ignoring it (`(constraint clearance (min 0.2mm))`,
  no `severity`): a gap below it still fails, but one between it and the netclass passes
  for every pair the condition matches, so the condition is as narrow as pad properties
  allow (`A.Pad_Number`, `A.Pad_Type`) and a test holds what it cannot
  (`tests/test_olimex_smt.py`: one site per package matched by library id).
- `bridged_mask` cannot be scoped to pairs: KiCad 10 evaluates it for each item of a
  bridge on its own, with no `B` (`drc_test_provider_solder_mask.cpp`), and ignores
  the bridge only when both items' rules say `(severity ignore)`, or when one item is a
  bare mask opening with no copper. A `B.` term never matches, so a rule naming both
  items silences nothing (#65). The no-netlist boards' solder mask bridges, where
  every drawn joint shares a mask opening between two no-net items, are ignored by a
  rule naming the items those joints use (the tracks under mask and the pads of each
  footprint a track joins; the stripboard's strips and holes by width and size), so a
  bridge to an item outside those sets still fails. `tests/test_mask_bridges.py` holds what such a
  rule hides: every pair KiCad would check for a bridge is copper that touches, directly
  or through a track touching both, apart from the fine-pitch lands it lists (#86, #90).
- DRC measures no clearance from a track or via on no net to a pad, track or via, and no
  hole clearance from it to a hole: KiCad 10 skips a track against every item of its own
  net (`testTrackClearances` in `drc_test_provider_copper_clearance.cpp`), and no-net
  items share net 0; a board copper graphic counts as net 0 too, so DRC skips it against
  them as well. It still checks pad pairs, pad copper against a via's hole, and tracks and
  vias against copper text and footprint copper graphics. On every board with a no-net track or via (classic-stripboard,
  project-board-altbier, project-board-olimex-smt, and the generated classic protoboards,
  whose holes are no-net vias), `tests/test_copper_clearance.py` measures what DRC skips:
  it joins copper that touches into groups and holds every gap between two groups with a
  track or via in it to the board's netclass clearance, and to its hole clearance for a
  hole. `checks/no-net-clearance.json` lists each such board with its number of groups,
  how many groups hold each number of items, and the gaps under the clearance it accepts,
  as families (gap rounded to 0.0001 mm, the items' kinds, the footprints in their groups,
  an exact pair count, a reason). A new pair fails, as do a gap that narrows enough to
  change its rounded value, any change to the groups (copper joining two groups, or added
  copper) and an unlisted board. A short slips through only together with other copper
  changes that rebuild exactly the same group sizes. A change that moves copper on
  such a board updates the record by hand, after reading each changed family. The test
  measures geometry because CI's `check` job has no KiCad; DRC on a copy with one net per
  group gives the same gaps to 0.0001 mm. Giving the boards real nets instead would rewrite
  three released board files without changing their copper (#96).
- A `.kicad_dru` rule stands in for a `.kicad_pro` exclusion only where the marker's key
  cannot be derived by hand. kicad-cli's report gives a marker's items but not the
  marker's own position, which the key starts with. For a `courtyards_overlap` the
  report gives only the two footprints' positions, and nothing says where between them
  the marker sits; a `starved_thermal` one of whose spokes reaches an isolated island is
  placed at that spoke (`ignoredSpokePos` in KiCad 10's
  `drc_test_provider_zone_connections.cpp`), not at the pad. Such a rule names its footprints by
  reference (`A.Reference == 'U1' && B.Reference == 'U2'`, both ways round; a pad as
  `A.memberOfFootprint('J1') && A.Pad_Number == '6'`), so a renamed part falls back to
  DRC's check rather than slipping past it, and its comment gives the reason. On a board
  with a solder mask minimum web, a `silk_over_copper` marker sits where the silkscreen
  item first meets the mask's triangulated fill (`testSilkToMaskClearance` in
  `drc_test_provider_solder_mask.cpp`), so project-board-olimex-smt ignores
  `silk_clearance` on the mask layer (`(layer "F.Mask")`) for the graphics of four
  footprints and for 20 board lines named by start and end point, which
  `tests/test_olimex_smt.py` holds to one shape each (#92). Those footprints' references
  are blank or REF**, so the rule names them by library id and covers every copy's
  graphics against any opening. KiCad checks silk to the board edge under the same
  constraint with no layer, where a rule's layer does not filter, so each condition
  starts `!(B.Layer == 'Edge.Cuts') &&`, which holds when B is absent, as in the mask
  check (`B.Layer != 'Edge.Cuts'` does not).
  `tests/test_widget_bodies.py` reads each widget's rule file as s-expressions, however a
  rule is laid out, and fails one whose `(rule` count it cannot match. It holds every
  pair a `courtyard_clearance` rule's condition matches: the parts' bodies, read from
  their fabrication outlines, keep 0.05 mm (or the `# body gap` the rule states, as
  headers abutting on the 2.54 mm grid do), neither part has an SMD pad under the
  other's body, `# one site` alternatives share a centre (or sit at the offset a
  `# one site, offset <dx>mm <dy>mm` comment states, the second reference's centre from
  the first's, as the D-sub widget's DA-15 and DE-15 do, set at different depths from one
  edge), and a part with no outline
  fails unless it is only non-plated holes (the programmer widgets, #53). Thermal
  reliefs stay on through-hole pads: a starved thermal whose key can be written is
  excluded with its reason instead. A pad carrying a widget's rated current may join its
  pour solid by a rule in the widget's `.kicad_dru` that names the pads and says why
  (pwr-relay-g2rl-1's contact pads).
- ERC is not excluded: an ERC error is fixed in the schematic, with a no-connect flag on
  a pin left open or a power flag on a net a connector supplies. ERC lists every
  exclusion as excluded whether it matches a violation or not, so the check could not
  tell a stale one, and it fails any ERC exclusion.
- A generated board's `.kicad_pro` is written by `just generate`, so an exclusion added
  to it is lost: fix the violation in `board.py`.

## Docs outputs

`docs.yml` builds both renders and `PCB.pdf` of every released board, with
`Schematic.pdf` where it has a schematic and an interactive BOM for a widget, as the
`kibot-docs` artifact. bread-infra's `kibot-docs.yml` does the work;
`scripts/build_outputs.py --list` names the boards, the same ones the fab outputs hold. It
is not a required check, and neither `ci.yml` nor a release waits for it: ERC, DRC and the
gerbers stay in `ci.yml`.

## Releases

Fab outputs are never committed. CI builds every released board's gerbers and drill
files in the same KiCad image (`just outputs`), one zip per board, as the `fab-outputs`
artifact. Every board gets the same layer set, both copper, paste, silkscreen and mask
layers and the outline, not its own stored plot settings, which on some boards select
copper and silkscreen only. Zones are refilled before plotting, which also drops the
floating copper of no-net zones set to remove islands, and silkscreen is clipped where
the mask opens. A missing gerber or drill file, an outline that draws nothing, or two
boards with the same file name stops the build. Pushing a CalVer tag on a commit of
main publishes that commit's artifact, the zips as the release's assets and
MANIFEST.txt as its notes (`release.yml`); it never rebuilds. Running `release.yml` by
hand is a dry run. An item with `release: false` in its `item.yaml` is left out.
`unreleased: [<folder>, ...]` leaves out a
released item's folders: the matrix protoboard's unit cell.

A tag is `YEAR.MONTH.PATCH` with no leading zeros. PATCH counts the month's releases
from 0: December 2026's are `2026.12.0`, `2026.12.1`, and January 2027's first is
`2027.1.0`, never `2027.01.0` (semantic-versioning tools reject or rewrite a leading
zero). `release.yml` refuses any other tag.

The same tag deploys https://feastorg.github.io/protokit/ (`pages.yml`): the docs outputs
`docs.yml` built for the tagged commit on main, `outputs.json` and `catalog.json`, which
feastorg.github.io reads for the item pages, and redirects to its pages
(`scripts/stage_site.py`). The release does not wait for the site. If the commit has no
successful Docs run, `pages.yml` fails and says so: re-run Docs, then run `pages.yml` by
hand for the tag, within the 90 days its artifact is kept.

## KiCad

- Boards are in KiCad 10's format. KiCad 10 makes every thru-hole pad copper on all
  layers when it loads a board, so a hole with different copper on each face is one pad
  with a front/inner/back padstack, as the matrix protoboards' one-sided holes are
  (`KMLib_Proto:Matrix_TH_0.8mm_ThinBack`), never two stacked pads.
- On a board under `boards/`, a prototyping footprint or logo links to
  KiCad-Master-Lib's `KMLib_Proto` or `KMLib_Aesthetic` (the `lib/` submodule), and its
  `attr` matches the library's; add one the library lacks there first. A footprint only
  one board has and the library should not carry takes a `protokit:` lib id, as the
  stripboard's back-copper OSHW logo does. KiCad's own stock footprints (pin headers,
  mounting holes, packages) keep KiCad's library names, even with a hidden reference:
  DRC's library comparison skips text, and the board-only, position-file, BOM and DNP
  flags.
  A redrawn widget links only to KiCad's stock libraries, KiCad-Master-Lib or a library
  in its own folder drawn from a datasheet; a widget not yet redrawn still carries the
  libraries it was imported with (#2).
- Each board's project folder holds an `fp-lib-table` naming every library the board
  links to: KiCad-Master-Lib's through the submodule, relative to `${KIPRJMOD}`, and
  KiCad's own through `${KICAD10_FOOTPRINT_DIR}`. DRC then compares every copy with its
  library (`lib_footprint_mismatch`), in CI too, whose KiCad has no global table. A
  `protokit:` one-off has no library and stays "not found". `just generate` writes it for a
  generated board; a drawn board commits it, and `tests/test_generate.py` holds it to
  `generate.lib_table`. When a drawn board links to another library, `just lib-tables`
  rewrites the drawn boards' tables.
- Each schematic's project folder holds a `sym-lib-table` naming every library its
  symbols come from: a library kept in the project folder (`<name>.kicad_sym`, such as
  the widgets' imported libraries and project-board-grid-smt's `protolib`) through
  `${KIPRJMOD}`, KiCad-Master-Lib's through the submodule, and KiCad's own through
  `${KICAD10_SYMBOL_DIR}`. ERC then compares every symbol with its library
  (`lib_symbol_mismatch`) instead of reporting it missing (`lib_symbol_issues`), in CI
  too, whose KiCad has no global table. Every schematic is drawn, so each commits its
  table, and `tests/test_generate.py` holds it to `generate.sym_table`; `just lib-tables`
  rewrites them.
- `just lib-tables` refuses a hierarchical schematic (one with sub-sheets), whose project
  table would also have to name its sub-sheets' libraries.
- The test that each `${KICAD10_SYMBOL_DIR}` library exists runs only where KiCad's symbols
  are in `/usr/share/kicad/symbols` or named by `KICAD10_SYMBOL_DIR`, so CI's `check` job
  skips it; CI's `kicad` job reports a missing library as `lib_symbol_issues`.
- `kicad-cli` rewrites a project's `.kicad_prl` whenever it opens the board or
  schematic. `.kicad_prl` files are git-ignored.
- An untented via is written `(tenting (front no) (back no))`. KiCad 10 ignores the
  older `(tenting none)` and covers the via.
- Text in a font that is not installed everywhere plots in a substitute font, and a save
  on a machine without it replaces the stored outlines (`render_cache`) with the
  substitute's. Decorative lettering is drawn as silkscreen polygons instead, as on
  protoplus and project-board-olimex-smt.
- Visible silkscreen text on a widget has a stroke of at least 0.15 mm, JLCPCB's minimum
  silkscreen line width, and each widget's `.kicad_pro` sets `min_text_thickness` to
  0.15 mm so DRC holds it (#101). KiCad draws a stroke no wider than a quarter of the
  text's smaller size (`ClampTextPenSize` in `gr_text.cpp`), and DRC measures that drawn
  width, so a 0.15 mm stroke needs text at least 0.6 mm on its smaller side. DRC skips
  hidden text. Visible widget text is 1.0 mm tall where the board has room, JLCPCB's
  minimum legend height ("Characters height less than 40 mil(1.0mm) will be
  unidentifiable", https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-26), and
  `min_text_height` is 1.0 mm in each widget project whose texts all reach it (#109). A text
  that cannot reach it keeps its size, or takes the largest size of at least 0.9 mm that
  fits, and the widget's README records which text, the room it has and the size that would
  fit; that project keeps `min_text_height` at 0.8 mm. The same page prefers a 1:6 line
  (stroke) width to height ratio, about 0.17 mm at 1.0 mm; the 0.15 mm stroke does not
  chase it. Footprint graphics (outlines, pin-1 marks) keep their library's widths,
  0.12 mm in KiCad's stock footprints: DRC compares each copy's graphics with its
  library and reports a changed one as `lib_footprint_mismatch`.

## Conventions

- Conventional Commits: `type(scope): description`.
- One change per pull request. Merges are squashed with the pull request's body as the
  commit message, so the body is the record: write it for a reader of `git log`.
