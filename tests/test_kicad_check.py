import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import kicad_check  # noqa: E402

PCB = "widgets/led-x/led-x.kicad_pcb:drc"
SCH = "widgets/led-x/led-x.kicad_sch:erc"


class Runner:
    """Stands in for kicad-cli: each key returns its scripted counts in turn, the last one repeated."""

    def __init__(self, script):
        self.script = {k: list(v) for k, v in script.items()}
        self.calls = []

    def __call__(self, key, path):
        self.calls.append(key)
        runs = self.script[key]
        return runs.pop(0) if len(runs) > 1 else runs[0]


class KicadCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        item = self.root / "widgets" / "led-x"
        item.mkdir(parents=True)
        (item / "led-x.kicad_pcb").write_text("")
        (item / "led-x.kicad_sch").write_text("")

    def tearDown(self):
        self.tmp.cleanup()

    def baseline(self, data):
        (self.root / "checks").mkdir(exist_ok=True)
        (self.root / "checks" / "kicad-baseline.json").write_text(json.dumps(data))

    def run_main(self, runner, *args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = kicad_check.main(list(args), root=self.root, run_one=runner)
        return code, err.getvalue()

    def new_baseline(self):
        return json.loads((self.root / "build" / "kicad-baseline.new.json").read_text())

    def test_projects_are_every_board_and_schematic(self):
        self.assertEqual(sorted(kicad_check.projects(self.root)), [PCB, SCH])

    def test_dot_folders_are_skipped(self):
        hidden = self.root / "widgets" / "led-x" / ".backup"
        hidden.mkdir()
        (hidden / "old.kicad_pcb").write_text("")
        self.assertEqual(sorted(kicad_check.projects(self.root)), [PCB, SCH])

    def test_write_records_the_highest_of_three_runs(self):
        runner = Runner({PCB: [{"error:clearance": 3}, {"error:clearance": 5}, {"error:clearance": 4}],
                         SCH: [{"warning:pin": 1}]})
        self.assertEqual(self.run_main(runner, "--write"), (0, ""))
        written = json.loads((self.root / "checks" / "kicad-baseline.json").read_text())
        self.assertEqual(written[PCB], {"error:clearance": 5})

    def test_within_the_baseline_passes(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {"warning:pin": 1}})
        runner = Runner({PCB: [{"error:clearance": 4}], SCH: [{"warning:pin": 1}]})
        self.assertEqual(self.run_main(runner), (0, ""))

    def test_a_new_violation_type_fails(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 5, "error:shorting_items": 1}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("error:shorting_items is 1 in every one of 3 runs, the baseline has 0 and allows 0", err)

    def test_a_count_above_the_baseline_in_every_run_fails(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 9}, {"error:clearance": 8}, {"error:clearance": 10}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("error:clearance is 8 in every one of 3 runs, the baseline has 5 and allows 7", err)

    def test_a_count_above_the_baseline_once_passes(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 8}, {"error:clearance": 5}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertEqual(runner.calls.count(PCB), 2)

    def test_a_count_within_the_margin_passes(self):
        self.baseline({PCB: {"error:clearance": 500}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 510}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertEqual(runner.calls.count(PCB), 1)

    def test_the_margin_is_two_percent_on_a_large_count(self):
        self.baseline({PCB: {"error:clearance": 500}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 511}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("the baseline has 500 and allows 510", err)

    def test_the_margin_is_at_least_two(self):
        self.assertEqual(kicad_check.allowed(1), 3)
        self.assertEqual(kicad_check.allowed(0), 0)

    def test_a_project_missing_from_the_baseline_fails_and_is_measured(self):
        self.baseline({PCB: {}})
        runner = Runner({PCB: [{}], SCH: [{"warning:pin": 2}, {"warning:pin": 3}, {"warning:pin": 1}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn(f"{SCH}: not in the baseline", err)
        self.assertEqual(self.new_baseline()[SCH], {"warning:pin": 3})

    def test_a_baseline_entry_with_no_project_fails(self):
        self.baseline({PCB: {}, SCH: {}, "widgets/gone/gone.kicad_pcb:drc": {}})
        runner = Runner({PCB: [{}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("widgets/gone/gone.kicad_pcb:drc: in the baseline, but no such project", err)
        self.assertNotIn("widgets/gone/gone.kicad_pcb:drc", self.new_baseline())


STUB = """\
import json, sys
args = sys.argv[1:]
out = args[args.index("-o") + 1]
report = {report!r}
if report is not None:
    open(out, "w").write(json.dumps(report))
sys.exit({code})
"""


class MeasureTest(unittest.TestCase):
    """measure() against a stand-in kicad-cli named by $KICAD_CLI."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.saved = kicad_check.os.environ.get("KICAD_CLI")

    def tearDown(self):
        if self.saved is None:
            kicad_check.os.environ.pop("KICAD_CLI", None)
        else:
            kicad_check.os.environ["KICAD_CLI"] = self.saved
        self.tmp.cleanup()

    def stub(self, report, code=0):
        script = self.dir / "kicad_cli_stub.py"
        script.write_text(STUB.format(report=report, code=code))
        kicad_check.os.environ["KICAD_CLI"] = f"{sys.executable} {script}"

    def test_drc_counts_violations_and_unconnected(self):
        self.stub({"violations": [{"severity": "error", "type": "clearance"}] * 2
                   + [{"severity": "warning", "type": "silk_overlap"}],
                   "unconnected_items": [{}, {}, {}]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"error:clearance": 2, "unconnected": 3, "warning:silk_overlap": 1})

    def test_erc_counts_violations_on_every_sheet(self):
        self.stub({"sheets": [{"violations": [{"severity": "warning", "type": "pin_not_driven"}]},
                              {"violations": [{"severity": "warning", "type": "pin_not_driven"}]}]})
        counts = kicad_check.measure("s.kicad_sch:erc", self.dir / "s.kicad_sch")
        self.assertEqual(counts, {"warning:pin_not_driven": 2})

    def test_kicad_cli_failing_is_an_error(self):
        self.stub(None, code=2)
        with self.assertRaisesRegex(RuntimeError, "kicad-cli failed"):
            kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")


if __name__ == "__main__":
    unittest.main()
