import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import generate  # noqa: E402

ITEM = """\
name: {name}
kind: board
summary: "A board"
source: {source}
origin: null
licence: CERN-OHL-S-2.0
status: concept
"""

# A stand-in for a pkidl board file: each board writes its name, so a test sees which
# board went where without pkidl.
BOARD_PY = """\
from pathlib import Path

class Board:
    def __init__(self, name, text=None):
        self.name = name
        self.text = text or name

    def write(self, path):
        Path(path).write_text(self.text)
        return Path(path)

boards = {boards}
"""


class GenerateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "LICENSES").mkdir()
        (self.root / "LICENSES" / "CERN-OHL-S-2.0.txt").write_text("x")

    def tearDown(self):
        self.tmp.cleanup()

    def item(self, name, boards="{}", source="pkidl"):
        d = self.root / "boards" / name
        d.mkdir(parents=True)
        (d / "item.yaml").write_text(ITEM.format(name=name, source=source))
        (d / f"{name}.kicad_pro").write_text(json.dumps({"board": {"rules": 1}, "meta": {"filename": f"{name}.kicad_pro"}}))
        if source == "pkidl":
            (d / "board.py").write_text(BOARD_PY.format(boards=boards))
        return d

    def run_main(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = generate.main(self.root)
        return code, out.getvalue()

    def test_each_board_is_written_into_its_folder_with_the_family_rules(self):
        d = self.item("fam", '{"1x2": Board("fam_1x2"), "3x4": Board("fam_3x4")}')
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual((d / "1x2" / "fam_1x2.kicad_pcb").read_text(), "fam_1x2")
        self.assertEqual((d / "3x4" / "fam_3x4.kicad_pcb").read_text(), "fam_3x4")
        project = json.loads((d / "3x4" / "fam_3x4.kicad_pro").read_text())
        self.assertEqual(project, {"board": {"rules": 1}, "meta": {"filename": "fam_3x4.kicad_pro"}})
        self.assertIn("wrote boards/fam/1x2/fam_1x2.kicad_pcb", out)

    def test_a_kicad_item_is_left_alone(self):
        d = self.item("hand", source="kicad")
        self.assertEqual(self.run_main(), (0, ""))
        self.assertEqual(sorted(p.name for p in d.iterdir()), ["hand.kicad_pro", "item.yaml"])

    def test_a_board_file_without_boards_is_an_error(self):
        for i, boards in enumerate(("[]", "{}")):
            with self.subTest(boards=boards):
                self.item(f"fam{i}", boards)
                with self.assertRaisesRegex(SystemExit, "defines no `boards`, each board by its folder"):
                    self.run_main()
                shutil.rmtree(self.root / "boards" / f"fam{i}")

    def test_a_board_board_py_no_longer_makes_stops_the_run(self):
        d = self.item("fam", '{"1x2": Board("fam_1x2")}')
        for folder, name in (("9x9", "fam_9x9"), ("1x2", "fam_old")):
            (d / folder).mkdir(exist_ok=True)
            (d / folder / f"{name}.kicad_pcb").write_text("old")
        with self.assertRaisesRegex(SystemExit, "boards/fam/1x2/fam_old.kicad_pcb\nboards/fam/9x9/fam_9x9.kicad_pcb"):
            self.run_main()
        self.assertEqual((d / "9x9" / "fam_9x9.kicad_pcb").read_text(), "old")

    def test_unreleased_naming_a_folder_board_py_does_not_make_stops_the_run(self):
        d = self.item("fam", '{"1x2": Board("fam_1x2")}')
        (d / "item.yaml").write_text(ITEM.format(name="fam", source="pkidl") + "unreleased: [1x2, 9x9]\n")
        with self.assertRaisesRegex(SystemExit, "unreleased names 9x9, which board.py does not make"):
            self.run_main()
        self.assertFalse((d / "1x2").exists())

    def test_a_rerun_overwrites_its_own_boards(self):
        d = self.item("fam", '{"1x2": Board("fam_1x2")}')
        self.run_main()
        (d / "1x2" / "fam_1x2.kicad_pcb").write_text("edited")
        self.assertEqual(self.run_main()[0], 0)
        self.assertEqual((d / "1x2" / "fam_1x2.kicad_pcb").read_text(), "fam_1x2")

    def test_item_yaml_errors_stop_the_run(self):
        d = self.item("fam", '{"1x2": Board("fam_1x2")}')
        (d / "item.yaml").write_text(ITEM.format(name="fam", source="pkidl") + "release: maybe\n")
        with self.assertRaisesRegex(SystemExit, "item.yaml errors"):
            self.run_main()
        self.assertFalse((d / "1x2").exists())

    def test_each_board_gets_a_table_of_the_libraries_it_links_to(self):
        text = ('(kicad_pcb\n\t(footprint "KMLib_Proto:Hole")\n\t(footprint "KMLib_Aesthetic:Logo")\n'
                '\t(footprint "KMLib_Proto:Pad")\n\t(footprint "MountingHole:M2")\n\t(footprint "protokit:Logo")\n)')
        d = self.item("fam", f'{{"1x2": Board("fam_1x2", {text!r}), "3x4": Board("fam_3x4")}}')
        self.run_main()
        uri = "${KIPRJMOD}/../../../lib/KiCad-Master-Lib/kmlib-local/footprints"
        self.assertEqual((d / "1x2" / "fp-lib-table").read_text(), (
            "(fp_lib_table\n\t(version 7)\n"
            f'\t(lib (name "KMLib_Aesthetic")(type "KiCad")(uri "{uri}/KMLib_Aesthetic.pretty")'
            '(options "")(descr "KiCad-Master-Lib, the lib/ submodule"))\n'
            f'\t(lib (name "KMLib_Proto")(type "KiCad")(uri "{uri}/KMLib_Proto.pretty")'
            '(options "")(descr "KiCad-Master-Lib, the lib/ submodule"))\n'
            '\t(lib (name "MountingHole")(type "KiCad")(uri "${KICAD10_FOOTPRINT_DIR}/MountingHole.pretty")'
            '(options "")(descr "KiCad\'s own library"))\n)\n'))
        self.assertFalse((d / "3x4" / "fp-lib-table").exists())

    def test_a_rerun_removes_a_table_its_board_no_longer_needs(self):
        d = self.item("fam", '{"1x2": Board("fam_1x2")}')
        (d / "1x2").mkdir()
        (d / "1x2" / "fp-lib-table").write_text("old")
        self.run_main()
        self.assertFalse((d / "1x2" / "fp-lib-table").exists())

    def test_drawn_tables_rewrites_only_the_drawn_boards_tables(self):
        hand = self.item("hand", source="kicad")
        (hand / "hand.kicad_pcb").write_text('(kicad_pcb\n\t(footprint "MountingHole:M2")\n)')
        bare = self.item("bare", source="kicad")
        (bare / "bare.kicad_pcb").write_text('(kicad_pcb\n\t(footprint "protokit:Logo")\n)')
        (bare / "fp-lib-table").write_text("old")
        widget = self.root / "widgets" / "wid"
        widget.mkdir(parents=True)
        (widget / "item.yaml").write_text(ITEM.format(name="wid", source="kicad").replace("kind: board", "kind: widget"))
        (widget / "wid.kicad_pro").write_text("{}")
        (widget / "wid.kicad_pcb").write_text('(kicad_pcb\n\t(footprint "wid:Pad")\n)')
        (widget / "fp-lib-table").write_text("the widget's own")
        fam = self.item("fam", '{"1x2": Board("fam_1x2")}')
        (fam / "1x2").mkdir()
        (fam / "1x2" / "fam_1x2.kicad_pcb").write_text('(kicad_pcb\n\t(footprint "KMLib_Proto:Hole")\n)')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(generate.main(self.root, ["--drawn-tables"]), 0)
        self.assertEqual((hand / "fp-lib-table").read_text(), generate.lib_table(hand / "hand.kicad_pcb", self.root))
        self.assertFalse((bare / "fp-lib-table").exists())
        self.assertFalse((fam / "1x2" / "fp-lib-table").exists())
        self.assertEqual((widget / "fp-lib-table").read_text(), "the widget's own")
        self.assertEqual(out.getvalue(), "wrote boards/hand/fp-lib-table\n")

    def test_a_schematic_gets_a_table_of_the_libraries_its_symbols_come_from(self):
        d = self.item("hand", source="kicad")
        (d / "hand.kicad_sch").write_text(
            '(kicad_sch\n\t(symbol\n\t\t(lib_id "Jumper:SolderJumper")\n\t)\n\t(symbol\n\t\t(lib_id "own:PAD")\n\t)\n'
            '\t(symbol\n\t\t(lib_id "KMLib_Misc:TP")\n\t)\n\t(symbol\n\t\t(lib_id "Jumper:SolderJumper")\n\t)\n)')
        (d / "own.kicad_sym").write_text("(kicad_symbol_lib)")
        uri = "${KIPRJMOD}/../../lib/KiCad-Master-Lib/kmlib-local/symbols"
        self.assertEqual(generate.sym_table(d / "hand.kicad_sch", self.root), (
            "(sym_lib_table\n\t(version 7)\n"
            '\t(lib (name "Jumper")(type "KiCad")(uri "${KICAD10_SYMBOL_DIR}/Jumper.kicad_sym")'
            '(options "")(descr "KiCad\'s own library"))\n'
            f'\t(lib (name "KMLib_Misc")(type "KiCad")(uri "{uri}/KMLib_Misc.kicad_sym")'
            '(options "")(descr "KiCad-Master-Lib, the lib/ submodule"))\n'
            '\t(lib (name "own")(type "KiCad")(uri "${KIPRJMOD}/own.kicad_sym")'
            '(options "")(descr "the project\'s own library"))\n)\n'))

    def test_drawn_tables_writes_each_drawn_schematics_table(self):
        hand = self.item("hand", source="kicad")
        (hand / "hand.kicad_sch").write_text('(kicad_sch\n\t(symbol\n\t\t(lib_id "Relay:G2RL")\n\t)\n)')
        bare = self.item("bare", source="kicad")
        (bare / "bare.kicad_sch").write_text("(kicad_sch\n)")
        (bare / "sym-lib-table").write_text("old")
        widget = self.root / "widgets" / "wid"
        widget.mkdir(parents=True)
        (widget / "item.yaml").write_text(ITEM.format(name="wid", source="kicad").replace("kind: board", "kind: widget"))
        (widget / "wid.kicad_pro").write_text("{}")
        (widget / "wid.kicad_sch").write_text('(kicad_sch\n\t(symbol\n\t\t(lib_id "wid-import:LED")\n\t)\n)')
        (widget / "wid-import.kicad_sym").write_text("(kicad_symbol_lib)")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(generate.main(self.root, ["--drawn-tables"]), 0)
        self.assertEqual((hand / "sym-lib-table").read_text(), generate.sym_table(hand / "hand.kicad_sch", self.root))
        self.assertIn("${KICAD10_SYMBOL_DIR}/Relay.kicad_sym", (hand / "sym-lib-table").read_text())
        self.assertFalse((bare / "sym-lib-table").exists())
        self.assertIn("${KIPRJMOD}/wid-import.kicad_sym", (widget / "sym-lib-table").read_text())
        self.assertEqual(out.getvalue(), "wrote boards/hand/sym-lib-table\nwrote widgets/wid/sym-lib-table\n")

    def test_drawn_tables_refuses_a_schematic_with_sub_sheets_before_writing_any_table(self):
        hand = self.item("hand", source="kicad")
        # The sub-sheet sorts before its root, and would be written first.
        (hand / "amp.kicad_sch").write_text('(kicad_sch\n\t(symbol\n\t\t(lib_id "Amp:Op")\n\t)\n)')
        for root_sheet in ('(kicad_sch\n\t(symbol\n\t\t(lib_id "Relay:G2RL")\n\t)\n\t(sheet\n\t\t(at 0 0)\n\t)\n)',
                           '(kicad_sch\r\n  (sheet (at 0 0))\r\n)\r\n'):
            with self.subTest(root_sheet=root_sheet):
                (hand / "hand.kicad_sch").write_text(root_sheet)
                with self.assertRaisesRegex(SystemExit, "sub-sheets.*\n.*boards/hand/hand.kicad_sch"):
                    generate.main(self.root, ["--drawn-tables"])
                self.assertFalse((hand / "sym-lib-table").exists())

    def test_drawn_tables_takes_sheet_instances_for_no_sub_sheet(self):
        hand = self.item("hand", source="kicad")
        (hand / "hand.kicad_sch").write_text(
            '(kicad_sch\n\t(symbol\n\t\t(lib_id "Relay:G2RL")\n\t)\n\t(sheet_instances\n\t\t(path "/")\n\t)\n)')
        with contextlib.redirect_stdout(io.StringIO()):
            generate.main(self.root, ["--drawn-tables"])
        self.assertTrue((hand / "sym-lib-table").exists())

    def test_an_unknown_argument_is_refused(self):
        with self.assertRaisesRegex(SystemExit, "usage: generate.py \\[--drawn-tables\\], not --tables"):
            generate.main(self.root, ["--tables"])


class DrawnBoardTablesTest(unittest.TestCase):
    def test_each_drawn_board_has_the_table_of_the_libraries_it_links_to(self):
        root = Path(__file__).resolve().parent.parent
        items, errors = generate.load(root)
        self.assertEqual(errors, [])
        drawn = [d for d, item in items if item["kind"] == "board" and item.get("source") != "pkidl"]
        self.assertEqual(len(drawn), 6)
        for d in drawn:
            for pcb in sorted(d.rglob("*.kicad_pcb")):
                with self.subTest(board=pcb.relative_to(root).as_posix()):
                    table = pcb.parent / "fp-lib-table"
                    want = generate.lib_table(pcb, root)
                    self.assertIsNotNone(want)
                    self.assertTrue(table.is_file(), f"{table.relative_to(root)} is missing: run `just lib-tables`")
                    self.assertEqual(table.read_text(), want, "run `just lib-tables`")

    def test_each_drawn_schematic_has_the_table_of_the_libraries_its_symbols_come_from(self):
        root = Path(__file__).resolve().parent.parent
        items, errors = generate.load(root)
        self.assertEqual(errors, [])
        schematics = [sch for d, item in items if item.get("source") != "pkidl"
                      for sch in sorted(d.rglob("*.kicad_sch"))]
        self.assertEqual(len(schematics), 29)
        for sch in schematics:
            with self.subTest(schematic=sch.relative_to(root).as_posix()):
                table = sch.parent / "sym-lib-table"
                want = generate.sym_table(sch, root)
                self.assertIsNotNone(want)
                self.assertTrue(table.is_file(), f"{table.relative_to(root)} is missing: run `just lib-tables`")
                self.assertEqual(table.read_text(), want, "run `just lib-tables`")
                for uri in re.findall(r'\(uri "\$\{KIPRJMOD\}/([^"]+)"', want):
                    self.assertTrue((sch.parent / uri).is_file(), f"{uri} is missing")

    def test_each_page_layout_a_project_names_is_in_its_folder(self):
        # KiCad draws its default frame in place of a missing one, but KiBot stops.
        root = Path(__file__).resolve().parent.parent
        projects = sorted([*root.glob("boards/**/*.kicad_pro"), *root.glob("widgets/**/*.kicad_pro")])
        self.assertGreater(len(projects), 30)
        for pro in projects:
            settings = json.loads(pro.read_text())
            for editor in ("pcbnew", "schematic"):
                name = settings.get(editor, {}).get("page_layout_descr_file")
                if name:
                    with self.subTest(project=pro.relative_to(root).as_posix(), editor=editor):
                        self.assertTrue((pro.parent / name).is_file(), f"{name} is missing")

    def test_each_stock_symbol_library_a_table_names_is_in_kicads_library(self):
        # KiCad's symbol directory: the variable if set, else where KiCad's Linux packages
        # (and CI's KiCad image) put it. CI's `check` job has no KiCad, and skips; its
        # `kicad` job reports a missing library as lib_symbol_issues.
        stock = next((Path(p) for p in (os.environ.get("KICAD10_SYMBOL_DIR"), "/usr/share/kicad/symbols")
                      if p and Path(p).is_dir()), None)
        if stock is None:
            self.skipTest("KiCad's symbol libraries are not in $KICAD10_SYMBOL_DIR or /usr/share/kicad/symbols")
        root = Path(__file__).resolve().parent.parent
        for table in sorted([*root.glob("boards/**/sym-lib-table"), *root.glob("widgets/**/sym-lib-table")]):
            for name in re.findall(r'\(uri "\$\{KICAD10_SYMBOL_DIR\}/([^"]+)"', table.read_text()):
                with self.subTest(table=table.relative_to(root).as_posix(), library=name):
                    self.assertTrue((stock / name).is_file(), f"{name} is not in {stock}")


if __name__ == "__main__":
    unittest.main()
