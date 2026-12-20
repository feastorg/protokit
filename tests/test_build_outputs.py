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

    LAYERS = (("F_Cu", "Copper,L1,Top"), ("B_Cu", "Copper,L2,Bot"), ("F_Mask", "Soldermask,Top"),
              ("B_Mask", "Soldermask,Bot"), ("Edge_Cuts", "Profile,NP"))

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
        self.assertEqual(self.zip_names("led-x"), ["led-x-B_Cu.gbr", "led-x-B_Mask.gbr", "led-x-Edge_Cuts.gbr",
                                                   "led-x-F_Cu.gbr", "led-x-F_Mask.gbr", "led-x-PTH.drl"])
        self.assertIn("led-x.zip  (widgets/led-x/led-x.kicad_pcb)",
                      (self.root / "build" / "outputs" / "MANIFEST.txt").read_text())

    def test_an_item_with_release_false_is_left_out(self):
        self.widget("led-x")
        self.widget("relay-y", extra="release: false\n")
        self.stub()
        self.build()
        self.assertFalse((self.root / "build" / "outputs" / "relay-y.zip").exists())
        self.assertTrue((self.root / "build" / "outputs" / "led-x.zip").exists())

    def test_gerbers_are_one_fixed_layer_set_and_drills_split_plated_holes(self):
        self.widget("led-x")
        self.stub()
        self.build()
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        gerbers = next(c for c in calls if c[:3] == ["pcb", "export", "gerbers"])
        drill = next(c for c in calls if c[:3] == ["pcb", "export", "drill"])
        self.assertNotIn("--board-plot-params", gerbers)
        self.assertEqual(gerbers[gerbers.index("--layers") + 1], ",".join(build_outputs.LAYERS))
        self.assertIn("Edge.Cuts", build_outputs.LAYERS)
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
        self.stub(edge="G04 empty*\nM02*\n")
        with self.assertRaisesRegex(RuntimeError, "the board outline \\(Edge.Cuts\\) draws nothing"):
            self.build()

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
