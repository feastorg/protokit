import contextlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_outputs  # noqa: E402
import kicad_check  # noqa: E402

ITEM = """\
name: {name}
kind: widget
summary: "A widget"
source: kicad
origin: null
licence: CERN-OHL-S-2.0
status: concept
{extra}"""

# A stand-in kicad-cli: it records its arguments and writes a gerber or drill file into -o.
STUB = """\
import json, sys
from pathlib import Path
args = sys.argv[1:]
open({log!r}, "a").write(json.dumps(args) + "\\n")
if {fail!r} in args:
    sys.exit(3)
out = Path(args[args.index("-o") + 1])
stem = Path(args[-1]).stem
if args[:3] == ["pcb", "export", "gerbers"]:
    for name, function in {layers!r}:
        body = {edge!r} if function.startswith("Profile") else "X0Y0D03*\\n"
        (out / f"{{stem}}-{{name}}.gbr").write_text(f"%TF.FileFunction,{{function}}*%\\n{{body}}M02*\\n")
if args[:3] == ["pcb", "export", "drill"]:
    (out / f"{{stem}}-PTH.drl").write_text("M48")
"""


class BuildOutputsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "LICENSES").mkdir()
        (self.root / "LICENSES" / "CERN-OHL-S-2.0.txt").write_text("x")
        self.log = self.root / "argv.log"
        self.saved = kicad_check.os.environ.get("KICAD_CLI")

    def tearDown(self):
        if self.saved is None:
            kicad_check.os.environ.pop("KICAD_CLI", None)
        else:
            kicad_check.os.environ["KICAD_CLI"] = self.saved
        self.tmp.cleanup()

    def widget(self, name, extra=""):
        d = self.root / "widgets" / name
        d.mkdir(parents=True)
        (d / f"{name}.kicad_pro").write_text("{}")
        (d / f"{name}.kicad_pcb").write_text("")
        (d / "item.yaml").write_text(ITEM.format(name=name, extra=extra))

    LAYERS = (("F_Cu", "Copper,L1,Top"), ("B_Cu", "Copper,L2,Bot"), ("F_Paste", "Paste,Top"),
              ("B_Paste", "Paste,Bot"), ("F_Silkscreen", "Legend,Top"), ("B_Silkscreen", "Legend,Bot"),
              ("F_Mask", "Soldermask,Top"), ("B_Mask", "Soldermask,Bot"), ("Edge_Cuts", "Profile,NP"))

    def stub(self, layers=LAYERS, edge="X0Y0D02*\nX1Y0D01*\n", fail="never"):
        script = self.root / "kicad_cli_stub.py"
        script.write_text(STUB.format(log=str(self.log), layers=[list(x) for x in layers], edge=edge, fail=fail))
        kicad_check.os.environ["KICAD_CLI"] = f"{sys.executable} {script}"

    def build(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return build_outputs.main(self.root)

    def zip_names(self, name):
        with zipfile.ZipFile(self.root / "build" / "outputs" / f"{name}.zip") as z:
            return sorted(z.namelist())

    def test_each_released_board_gets_a_zip_of_its_gerbers_and_drill_files(self):
        self.widget("led-x")
        self.stub()
        self.assertEqual(self.build(), 0)
        self.assertEqual(self.zip_names("led-x"), sorted([f"led-x-{n}.gbr" for n, _ in self.LAYERS] + ["led-x-PTH.drl"]))
        self.assertIn("led-x.zip  (widgets/led-x/led-x.kicad_pcb)",
                      (self.root / "build" / "outputs" / "MANIFEST.txt").read_text())

    def test_an_item_with_release_false_is_left_out(self):
        self.widget("led-x")
        self.widget("relay-y", extra="release: false\n")
        self.stub()
        self.build()
        self.assertFalse((self.root / "build" / "outputs" / "relay-y.zip").exists())
        self.assertTrue((self.root / "build" / "outputs" / "led-x.zip").exists())

    def test_a_folder_an_item_names_unreleased_is_left_out(self):
        self.widget("led-x", extra="unreleased: [cell]\n")
        for folder in ("big", "cell"):
            (self.root / "widgets" / "led-x" / folder).mkdir()
            (self.root / "widgets" / "led-x" / folder / f"led-x_{folder}.kicad_pcb").write_text("")
        self.stub()
        self.build()
        made = sorted(p.name for p in (self.root / "build" / "outputs").glob("*.zip"))
        self.assertEqual(made, ["led-x.zip", "led-x_big.zip"])

    def test_the_list_names_the_boards_that_get_a_zip_and_an_ibom_for_a_widget(self):
        self.widget("led-x")
        self.widget("relay-y", extra="release: false\n")
        self.widget("proto-z", extra="unreleased: [cell]\n")
        d = self.root / "widgets" / "proto-z"
        (d / "cell").mkdir()
        (d / "cell" / "proto-z_cell.kicad_pcb").write_text("")
        board = self.root / "boards" / "grid" / "10x24"
        board.mkdir(parents=True)
        (board / "grid_10x24.kicad_pcb").write_text("")
        (board / "grid_10x24.kicad_pro").write_text("{}")
        (board.parent / "item.yaml").write_text(
            ITEM.format(name="grid", extra="").replace("kind: widget", "kind: board"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(build_outputs.main(self.root, ["--list"]), 0)
        self.assertEqual(json.loads(out.getvalue()), [
            {"path": "boards/grid/10x24/grid_10x24.kicad_pcb", "ibom": False},
            {"path": "widgets/led-x/led-x.kicad_pcb", "ibom": True},
            {"path": "widgets/proto-z/proto-z.kicad_pcb", "ibom": True}])
        self.assertFalse((self.root / "build").exists())

    def test_an_unknown_argument_is_refused(self):
        with self.assertRaises(SystemExit):
            build_outputs.main(self.root, ["--lsit"])

    def test_gerbers_are_one_fixed_layer_set_with_zones_refilled_and_silk_clipped(self):
        self.widget("led-x")
        self.stub()
        self.build()
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        gerbers = next(c for c in calls if c[:3] == ["pcb", "export", "gerbers"])
        drill = next(c for c in calls if c[:3] == ["pcb", "export", "drill"])
        self.assertNotIn("--board-plot-params", gerbers)
        self.assertEqual(gerbers[gerbers.index("--layers") + 1],
                         "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts")
        self.assertIn("--check-zones", gerbers)
        self.assertIn("--subtract-soldermask", gerbers)
        self.assertIn("--no-protel-ext", gerbers)
        self.assertIn("--excellon-separate-th", drill)

    def test_a_board_in_a_dot_folder_is_left_out(self):
        self.widget("led-x")
        hidden = self.root / "widgets" / "led-x" / ".backup"
        hidden.mkdir()
        (hidden / "old.kicad_pcb").write_text("")
        self.stub()
        self.build()
        self.assertFalse((self.root / "build" / "outputs" / "old.zip").exists())

    def test_zip_entries_carry_a_fixed_date(self):
        self.widget("led-x")
        self.stub()
        self.build()
        with zipfile.ZipFile(self.root / "build" / "outputs" / "led-x.zip") as z:
            self.assertEqual({i.date_time for i in z.infolist()}, {build_outputs.STAMP})

    def test_the_same_files_make_the_same_zip(self):
        self.widget("led-x")
        self.stub()
        self.build()
        first = (self.root / "build" / "outputs" / "led-x.zip").read_bytes()
        self.build()
        self.assertEqual((self.root / "build" / "outputs" / "led-x.zip").read_bytes(), first)

    def test_a_board_missing_a_mask_layer_is_an_error(self):
        self.widget("led-x")
        self.stub(layers=[x for x in self.LAYERS if x[0] != "B_Mask"])
        with self.assertRaisesRegex(RuntimeError, "led-x.kicad_pcb: kicad-cli wrote no Soldermask,Bot"):
            self.build()

    def test_each_required_layer_missing_is_an_error(self):
        self.widget("led-x")
        for name, function in self.LAYERS:
            with self.subTest(function=function):
                self.stub(layers=[x for x in self.LAYERS if x[0] != name])
                with self.assertRaisesRegex(RuntimeError, f"kicad-cli wrote no {function.split(',NP')[0]}"):
                    self.build()

    def test_copper_layers_with_their_own_names_are_found(self):
        self.widget("led-x")
        self.stub(layers=[("Front", "Copper,L1,Top"), ("Back", "Copper,L2,Bot")] + list(self.LAYERS[2:]))
        self.assertEqual(self.build(), 0)
        self.assertIn("led-x-Front.gbr", self.zip_names("led-x"))

    def test_a_board_whose_outline_draws_nothing_is_an_error(self):
        self.widget("led-x")
        for edge in ("G04 empty*\nM02*\n", "X0Y0D02*\nX1Y0D02*\n"):
            with self.subTest(edge=edge):
                self.stub(edge=edge)
                with self.assertRaisesRegex(RuntimeError, "the board outline \\(Edge.Cuts\\) draws nothing"):
                    self.build()

    def test_a_board_without_drill_files_is_an_error(self):
        self.widget("led-x")
        self.stub(fail="never-drill")
        (self.root / "kicad_cli_stub.py").write_text(
            (self.root / "kicad_cli_stub.py").read_text().replace('write_text("M48")', 'parent.mkdir(exist_ok=True)'))
        with self.assertRaisesRegex(RuntimeError, "kicad-cli wrote no drill files"):
            self.build()

    def test_two_boards_with_the_same_file_name_are_an_error(self):
        self.widget("led-x")
        other = self.root / "widgets" / "led-y" / "v2"
        self.widget("led-y")
        other.mkdir()
        (other / "led-x.kicad_pcb").write_text("")
        self.stub()
        with self.assertRaisesRegex(SystemExit, "two boards would make the same zip: led-x"):
            self.build()

    def test_a_rebuild_removes_the_last_build(self):
        self.widget("led-x")
        self.stub()
        stale = self.root / "build" / "outputs" / "gone.zip"
        stale.parent.mkdir(parents=True)
        stale.write_text("x")
        self.build()
        self.assertFalse(stale.exists())

    def test_the_manifest_lists_each_zip_s_files(self):
        self.widget("led-x")
        self.stub()
        self.build()
        manifest = (self.root / "build" / "outputs" / "MANIFEST.txt").read_text().splitlines()
        self.assertIn("  led-x-PTH.drl", manifest)
        self.assertIn("  led-x-F_Silkscreen.gbr", manifest)

    def test_kicad_cli_taking_too_long_is_an_error(self):
        self.widget("led-x")
        self.stub()
        script = self.root / "kicad_cli_stub.py"
        script.write_text("import time\ntime.sleep(5)\n")
        saved = build_outputs.TIMEOUT
        build_outputs.TIMEOUT = 0.5
        try:
            with self.assertRaisesRegex(RuntimeError, "led-x.kicad_pcb: gerbers: kicad-cli took more than"):
                self.build()
        finally:
            build_outputs.TIMEOUT = saved

    def test_kicad_cli_failing_is_an_error(self):
        self.widget("led-x")
        self.stub(fail="drill")
        with self.assertRaisesRegex(RuntimeError, "led-x.kicad_pcb: drill: kicad-cli failed"):
            self.build()

    def test_item_yaml_errors_stop_the_build(self):
        self.widget("led-x", extra="release: maybe\n")
        self.stub()
        with self.assertRaisesRegex(SystemExit, "item.yaml errors"):
            self.build()


if __name__ == "__main__":
    unittest.main()
