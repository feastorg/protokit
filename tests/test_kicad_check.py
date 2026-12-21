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
VERSION = "10.0.4"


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

    def baseline(self, projects, kicad=VERSION):
        (self.root / "checks").mkdir(exist_ok=True)
        (self.root / "checks" / "kicad-baseline.json").write_text(json.dumps({"kicad": kicad, "projects": projects}))

    def run_main(self, runner, *args, version=VERSION):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            code = kicad_check.main(list(args), root=self.root, run_one=runner, version=lambda: version)
        self.out = out.getvalue()
        return code, err.getvalue()

    def new_baseline(self):
        return json.loads((self.root / "build" / "kicad-baseline.new.json").read_text())

    # Projects

    def test_a_stale_or_unexplained_exclusion_fails_whatever_the_baseline_holds(self):
        for k in ("stale_exclusions", "unexplained_exclusions"):
            with self.subTest(k=k):
                self.baseline({PCB: {k: 5}, SCH: {}})
                code, err = self.run_main(Runner({PCB: [{k: 1}], SCH: [{}]}))
                self.assertEqual(code, 1)
                self.assertIn(f"{k} is 1 in every one of 3 runs, the baseline has 5 and allows 0", err)

    def test_every_run_lists_the_excluded_types(self):
        self.baseline({PCB: {"excluded:annular_width": 4}, SCH: {}})
        self.assertEqual(self.run_main(Runner({PCB: [{"excluded:annular_width": 4}], SCH: [{}]})), (0, ""))
        self.assertIn(f"{PCB}: 4 annular_width excluded in its .kicad_pro", self.out)

    def test_a_strict_count_at_the_report_ceiling_is_still_guarded(self):
        self.baseline({PCB: {"stale_exclusions": 199}, SCH: {}})
        code, err = self.run_main(Runner({PCB: [{"stale_exclusions": 199}], SCH: [{}]}))
        self.assertEqual(code, 1)
        self.assertIn("stale_exclusions is 199 in every one of 3 runs, the baseline has 199 and allows 0", err)

    def test_write_and_a_new_project_still_fail_a_strict_count(self):
        for args in (["--write"], []):
            with self.subTest(args=args):
                self.baseline({SCH: {}})
                code, err = self.run_main(Runner({PCB: [{"erc_exclusions": 1}], SCH: [{}]}), *args)
                self.assertEqual(code, 1)
                self.assertIn(f"{PCB}: erc_exclusions is 1, and allows 0", err)

    def test_projects_are_every_board_and_schematic(self):
        self.assertEqual(sorted(kicad_check.projects(self.root)), [PCB, SCH])

    def test_dot_folders_are_skipped(self):
        hidden = self.root / "widgets" / "led-x" / ".backup"
        hidden.mkdir()
        (hidden / "old.kicad_pcb").write_text("")
        self.assertEqual(sorted(kicad_check.projects(self.root)), [PCB, SCH])

    # Recording

    def test_write_records_the_highest_of_three_runs_and_the_version(self):
        runner = Runner({PCB: [{"error:clearance": 3}, {"error:clearance": 5}, {"error:clearance": 4}],
                         SCH: [{"warning:pin": 1}]})
        self.assertEqual(self.run_main(runner, "--write"), (0, ""))
        written = json.loads((self.root / "checks" / "kicad-baseline.json").read_text())
        self.assertEqual(written["kicad"], VERSION)
        self.assertEqual(written["projects"][PCB], {"error:clearance": 5})

    def test_the_artifact_records_what_an_existing_project_measured(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 3}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertEqual(self.new_baseline()["projects"][PCB], {"error:clearance": 3})
        self.assertIn(f"{PCB}: error:clearance 5 -> 3 (below the baseline)", self.out)

    # Versions

    def test_a_baseline_of_another_kicad_version_is_refused(self):
        self.baseline({PCB: {}, SCH: {}}, kicad="10.0.8")
        runner = Runner({PCB: [{}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("measured with KiCad 10.0.8, and kicad-cli is 10.0.4", err)
        self.assertEqual(runner.calls, [])

    # Counts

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

    def test_a_count_above_the_margin_in_every_run_fails(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 9}, {"error:clearance": 8}, {"error:clearance": 10}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("error:clearance is 8 in every one of 3 runs, the baseline has 5 and allows 7", err)

    def test_a_count_above_the_margin_once_passes(self):
        self.baseline({PCB: {"error:clearance": 5}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 8}, {"error:clearance": 5}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertEqual(runner.calls.count(PCB), 2)

    def test_a_count_within_the_margin_passes(self):
        self.baseline({PCB: {"error:clearance": 150}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 153}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertEqual(runner.calls.count(PCB), 1)

    def test_the_margin_is_two_percent_rounded_up_and_at_least_two(self):
        self.assertEqual(kicad_check.allowed(151), 155)
        self.assertEqual(kicad_check.allowed(1), 3)
        self.assertEqual(kicad_check.allowed(0), 0)

    def test_a_type_at_the_report_ceiling_is_not_guarded_and_is_listed(self):
        self.baseline({PCB: {"error:annular_width": 199}, SCH: {}})
        runner = Runner({PCB: [{"error:annular_width": 260}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertIn(f"{PCB}: error:annular_width is at KiCad's report ceiling (199) and is not guarded", self.out)
        self.assertNotIn("annular_width 199 -> 260", self.out)

    def test_erc_counts_have_no_ceiling(self):
        self.baseline({PCB: {}, SCH: {"error:pin_not_connected": 1522}})
        runner = Runner({PCB: [{}], SCH: [{"error:pin_not_connected": 2500}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("error:pin_not_connected is 2500 in every one of 3 runs, the baseline has 1522", err)

    def test_clearance_is_guarded_below_its_own_ceiling(self):
        self.baseline({PCB: {"error:clearance": 209}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 459}], SCH: [{}]})
        self.assertEqual(self.run_main(runner)[0], 1)

    def test_clearance_at_its_ceiling_is_not_guarded(self):
        self.baseline({PCB: {"error:clearance": 500}, SCH: {}})
        runner = Runner({PCB: [{"error:clearance": 530}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertIn("error:clearance is at KiCad's report ceiling (500) and is not guarded", self.out)

    def test_a_guarded_count_reaching_the_ceiling_fails(self):
        self.baseline({PCB: {"error:annular_width": 197}, SCH: {}})
        runner = Runner({PCB: [{"error:annular_width": 199}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("the baseline has 197 and allows 198", err)

    def test_a_ceiling_type_that_falls_below_the_ceiling_is_listed(self):
        self.baseline({PCB: {"error:annular_width": 199}, SCH: {}})
        runner = Runner({PCB: [{"error:annular_width": 50}], SCH: [{}]})
        self.assertEqual(self.run_main(runner), (0, ""))
        self.assertIn("error:annular_width was at KiCad's report ceiling (199) and is now 50, below it", self.out)

    def test_a_type_just_under_the_ceiling_is_guarded(self):
        self.baseline({PCB: {"error:annular_width": 198}, SCH: {}})
        runner = Runner({PCB: [{"error:annular_width": 260}], SCH: [{}]})
        self.assertEqual(self.run_main(runner)[0], 1)

    # Projects in and out of the baseline

    def test_a_project_missing_from_the_baseline_fails_and_is_measured(self):
        self.baseline({PCB: {}})
        runner = Runner({PCB: [{}], SCH: [{"warning:pin": 2}, {"warning:pin": 3}, {"warning:pin": 1}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn(f"{SCH}: not in the baseline", err)
        self.assertEqual(self.new_baseline()["projects"][SCH], {"warning:pin": 3})

    def test_a_baseline_entry_with_no_project_fails(self):
        self.baseline({PCB: {}, SCH: {}, "widgets/gone/gone.kicad_pcb:drc": {}})
        runner = Runner({PCB: [{}], SCH: [{}]})
        code, err = self.run_main(runner)
        self.assertEqual(code, 1)
        self.assertIn("widgets/gone/gone.kicad_pcb:drc: in the baseline, but no such project", err)
        self.assertNotIn("widgets/gone/gone.kicad_pcb:drc", self.new_baseline()["projects"])


STUB = """\
import json, sys, time
args = sys.argv[1:]
open({log!r}, "a").write(json.dumps(args) + "\\n")
if args == ["version"]:
    print("10.0.4")
    sys.exit(0)
time.sleep({sleep})
out = args[args.index("-o") + 1]
report = {report!r}
if report is not None:
    open(out, "w").write(json.dumps(report))
sys.exit({code})
"""


class MeasureTest(unittest.TestCase):
    """measure() and kicad_version() against a stand-in kicad-cli named by $KICAD_CLI."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.log = self.dir / "argv.log"
        self.saved = kicad_check.os.environ.get("KICAD_CLI")
        self.saved_timeout = kicad_check.TIMEOUT

    def tearDown(self):
        if self.saved is None:
            kicad_check.os.environ.pop("KICAD_CLI", None)
        else:
            kicad_check.os.environ["KICAD_CLI"] = self.saved
        kicad_check.TIMEOUT = self.saved_timeout
        self.tmp.cleanup()

    def stub(self, report, code=0, sleep=0):
        script = self.dir / "kicad_cli_stub.py"
        script.write_text(STUB.format(report=report, code=code, sleep=sleep, log=str(self.log)))
        kicad_check.os.environ["KICAD_CLI"] = f"{sys.executable} {script}"

    def argv(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def test_drc_counts_violations_and_unconnected(self):
        self.stub({"violations": [{"severity": "error", "type": "clearance"}] * 2
                   + [{"severity": "warning", "type": "silk_overlap"}],
                   "unconnected_items": [{}, {}, {}]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"error:clearance": 2, "unconnected": 3, "warning:silk_overlap": 1})

    def test_drc_runs_pcb_drc_with_every_severity_on_refilled_zones(self):
        self.stub({"violations": []})
        kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        args = self.argv()[0]
        self.assertEqual(args[:2], ["pcb", "drc"])
        self.assertIn("--severity-all", args)
        self.assertIn("--refill-zones", args)
        self.assertNotIn("--save-board", args)
        self.assertEqual(args[-1], str(self.dir / "b.kicad_pcb"))

    def test_erc_runs_sch_erc_and_counts_every_sheet(self):
        self.stub({"sheets": [{"violations": [{"severity": "warning", "type": "pin_not_driven"}]},
                              {"violations": [{"severity": "warning", "type": "pin_not_driven"}]}]})
        counts = kicad_check.measure("s.kicad_sch:erc", self.dir / "s.kicad_sch")
        self.assertEqual(counts, {"warning:pin_not_driven": 2})
        self.assertEqual(self.argv()[0][:2], ["sch", "erc"])
        self.assertIn("--severity-all", self.argv()[0])

    def project(self, name, drc=None, erc=None):
        data = {"board": {"design_settings": {"drc_exclusions": drc or []}}, "erc": {"erc_exclusions": erc or []}}
        (self.dir / name).write_text(json.dumps(data))

    def test_an_excluded_violation_is_counted_as_excluded_not_by_severity(self):
        self.project("b.kicad_pro", drc=[["annular_width|1|2|a|0", "Peg hole, not a pad"]])
        self.stub({"violations": [{"severity": "error", "type": "annular_width", "excluded": True,
                                   "comment": "Peg hole, not a pad", "items": [{"uuid": "a"}]},
                                  {"severity": "error", "type": "annular_width", "items": [{"uuid": "b"}]}]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"error:annular_width": 1, "excluded:annular_width": 1, "unconnected": 0})

    def test_an_excluded_unconnected_item_is_not_counted_as_unconnected(self):
        self.project("b.kicad_pro", drc=[["unconnected_items|1|2|F.Cu|0|a|b", "Joined by a wire"]])
        self.stub({"violations": [], "unconnected_items": [{"excluded": True, "items": [{"uuid": "a"}, {"uuid": "b"}]},
                                                           {"items": [{"uuid": "c"}, {"uuid": "d"}]}]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"excluded:unconnected_items": 1, "unconnected": 1})

    def test_a_drc_exclusion_that_matches_nothing_is_stale(self):
        self.project("b.kicad_pro", drc=[["annular_width|1|2|a|0", "Peg hole"], ["annular_width|9|9|z|0", "Gone"]])
        self.stub({"violations": [{"severity": "error", "type": "annular_width", "excluded": True,
                                   "items": [{"uuid": "a"}]}]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"excluded:annular_width": 1, "stale_exclusions": 1, "unconnected": 0})

    def test_one_key_matching_two_identical_markers_does_not_hide_a_stale_key(self):
        self.project("b.kicad_pro", drc=[["lib_footprint_issues|1|2|a|0", "One-off"], ["annular_width|9|9|z|0", "Gone"]])
        same = {"severity": "warning", "type": "lib_footprint_issues", "excluded": True,
                "items": [{"uuid": "a", "pos": {"x": 1.0, "y": 2.0}}]}
        self.stub({"violations": [same, dict(same)]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"excluded:lib_footprint_issues": 2, "stale_exclusions": 1, "unconnected": 0})

    def test_markers_of_one_violation_on_two_layers_each_take_a_key(self):
        self.project("b.kicad_pro", drc=[["starved_thermal|1|2|z|p|F.Cu", "One spoke by design"],
                                         ["starved_thermal|1|2|z|p|B.Cu", "One spoke by design"]])
        v = {"severity": "error", "type": "starved_thermal", "excluded": True, "items": [{"uuid": "z"}, {"uuid": "p"}]}
        self.stub({"violations": [dict(v, description="Thermal relief connection to zone incomplete (layer F.Cu)"),
                                  dict(v, description="Thermal relief connection to zone incomplete (layer B.Cu)")]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"excluded:starved_thermal": 2, "unconnected": 0})

    def test_two_types_excluded_on_one_item_each_take_a_key(self):
        self.project("b.kicad_pro", drc=[["annular_width|1|2|a|0", "Peg hole"], ["padstack|1|2|a|0", "Peg hole"]])
        self.stub({"violations": [{"severity": "error", "type": t, "excluded": True, "description": "x",
                                   "items": [{"uuid": "a"}]} for t in ("annular_width", "padstack")]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"excluded:annular_width": 1, "excluded:padstack": 1, "unconnected": 0})

    def test_any_erc_exclusion_is_refused_matched_or_not(self):
        self.project("s.kicad_pro", erc=[["power_pin_not_driven|1|2|a|0|/r|/r|", "Flag elsewhere"],
                                         ["pin_not_connected|3|4|gone|0|/r|/r|", "Fixed long ago"]])
        v = {"severity": "error", "excluded": True}
        self.stub({"sheets": [{"violations": [dict(v, type="power_pin_not_driven", items=[{"uuid": "a"}]),
                                              dict(v, type="pin_not_connected", items=[{"uuid": "gone"}])]}]})
        counts = kicad_check.measure("s.kicad_sch:erc", self.dir / "s.kicad_sch")
        self.assertEqual(counts, {"erc_exclusions": 2, "excluded:pin_not_connected": 1,
                                  "excluded:power_pin_not_driven": 1})

    def test_an_exclusion_without_a_reason_is_unexplained(self):
        self.project("b.kicad_pro", drc=["annular_width|1|2|a|0", ["annular_width|3|4|b|0", " "]])
        v = {"severity": "error", "type": "annular_width", "excluded": True}
        self.stub({"violations": [dict(v, items=[{"uuid": "a", "pos": {"x": 1, "y": 2}}]),
                                  dict(v, items=[{"uuid": "b", "pos": {"x": 3, "y": 4}}])]})
        counts = kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")
        self.assertEqual(counts, {"excluded:annular_width": 2, "unconnected": 0, "unexplained_exclusions": 2})

    def test_kicad_cli_failing_is_an_error(self):
        self.stub(None, code=2)
        with self.assertRaisesRegex(RuntimeError, "kicad-cli failed"):
            kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")

    def test_kicad_cli_hanging_is_an_error(self):
        self.stub({"violations": []}, sleep=5)
        kicad_check.TIMEOUT = 1
        with self.assertRaisesRegex(RuntimeError, "took more than 1 s"):
            kicad_check.measure("b.kicad_pcb:drc", self.dir / "b.kicad_pcb")

    def test_version_is_what_kicad_cli_prints(self):
        self.stub(None)
        self.assertEqual(kicad_check.kicad_version(), "10.0.4")


if __name__ == "__main__":
    unittest.main()
