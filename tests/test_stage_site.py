import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import stage_site  # noqa: E402

ITEM = """\
name: {name}
kind: {kind}
summary: "An item"
source: kicad
origin: null
licence: CERN-OHL-S-2.0
status: concept
{extra}"""
HUB = "https://feastorg.github.io/projects/protokit/"


class StageSiteTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.site = Path(tmp.name) / "repo", Path(tmp.name) / "site"
        self.write(self.root / "LICENSES" / "CERN-OHL-S-2.0.txt")
        for page in ("README.md", "index.md", "catalog.md", "widgets/naming.md"):
            self.write(self.root / "docs" / page)
        self.item("boards", "grid")
        self.item("widgets", "led")
        self.item("widgets", "led-x")
        self.item("widgets", "held", "release: false\n")
        self.outputs("boards/grid/6x28", "boards/grid/10x24", "widgets/led", "widgets/led-x")

    def write(self, path, text="x"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def item(self, top, name, extra=""):
        d = self.root / top / name
        self.write(d / "item.yaml", ITEM.format(name=name, kind=top[:-1], extra=extra))
        self.write(d / f"{name}.kicad_pro", "{}")

    def outputs(self, *paths, commit="abc"):
        projects = []
        for p in paths:
            entry = {"path": p, "board": Path(p).name, "outputs": [f"{p}/kibot/PCB.pdf"],
                     "renders": [f"{p}/renders/board_top.png"]}
            for f in entry["outputs"] + entry["renders"]:
                self.write(self.site / f)
            projects.append(entry)
        self.write(self.site / "outputs.json", json.dumps({"commit": commit, "projects": projects}))

    def stage(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return stage_site.main([str(self.site), "--tag", "2026.12.0", "--commit", "abc"], self.root)

    def refused(self, *messages):
        with self.assertRaises(SystemExit) as e:
            self.stage()
        self.assertEqual(sorted(str(e.exception).splitlines()), sorted(messages))
        self.assertFalse((self.site / "catalog.json").exists())

    def test_the_catalog_holds_each_released_item_with_its_boards(self):
        self.assertEqual(self.stage(), 0)
        catalog = json.loads((self.site / "catalog.json").read_text())
        self.assertEqual(catalog["release"], "2026.12.0")
        self.assertEqual({i["path"]: i["boards"] for i in catalog["items"]}, {
            "boards/grid": ["boards/grid/6x28", "boards/grid/10x24"],
            "widgets/led": ["widgets/led"], "widgets/led-x": ["widgets/led-x"]})
        self.assertEqual(catalog["items"][0], {
            "name": "grid", "kind": "board", "summary": "An item", "status": "concept",
            "licence": "CERN-OHL-S-2.0", "origin": None, "path": "boards/grid",
            "boards": ["boards/grid/6x28", "boards/grid/10x24"]})

    def test_old_pages_and_item_folders_redirect_to_the_hub(self):
        self.stage()
        pages = {p.relative_to(self.site).as_posix(): p.read_text() for p in self.site.rglob("*.html")}
        want = {"index.html": "", "docs/index.html": "", "docs/catalog.html": "catalog/",
                "docs/widgets/naming.html": "widgets/naming/", "boards/grid/index.html": "grid/",
                "widgets/led/index.html": "led/", "widgets/led-x/index.html": "led-x/"}
        self.assertEqual(set(pages), set(want))
        for page, target in want.items():
            with self.subTest(page=page):
                self.assertIn(f'content="0; url={HUB}{target}"', pages[page])
                self.assertIn(f'<a href="{HUB}{target}">', pages[page])

    def test_outputs_of_another_commit_are_refused(self):
        self.outputs("boards/grid/6x28", "widgets/led", "widgets/led-x", commit="def")
        self.refused("the outputs are of def, not abc")

    def test_a_released_item_with_no_board_is_refused(self):
        self.outputs("boards/grid/6x28", "widgets/led-x")
        self.refused("widgets/led: no board in outputs.json")

    def test_a_board_of_no_released_item_is_refused(self):
        self.outputs("boards/grid/6x28", "widgets/led", "widgets/led-x", "widgets/held")
        self.refused("widgets/held: a board of no released item")

    def test_a_listed_file_that_is_missing_is_refused(self):
        for f in ("widgets/led/kibot/PCB.pdf", "widgets/led-x/renders/board_top.png"):
            with self.subTest(file=f):
                (self.site / f).unlink()
                self.refused(f"{f}: listed in outputs.json, and missing")
                self.write(self.site / f)


if __name__ == "__main__":
    unittest.main()
