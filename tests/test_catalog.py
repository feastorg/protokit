import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import catalog  # noqa: E402

GOOD = """\
name: led-x
kind: widget
summary: "An LED"
source: kicad
origin: null
licence: GPL-3.0-or-later
status: concept
"""


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.item = self.root / "widgets" / "led-x"
        self.item.mkdir(parents=True)
        (self.item / "led-x.kicad_pro").write_text("{}")
        (self.root / "docs").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = catalog.main(list(args), root=self.root)
        return code, err.getvalue()

    def test_good_item_writes_then_checks_clean(self):
        (self.item / "item.yaml").write_text(GOOD)
        self.assertEqual(self.run_main("--write"), (0, ""))
        self.assertEqual(self.run_main("--check"), (0, ""))

    def test_missing_field_fails(self):
        (self.item / "item.yaml").write_text(GOOD.replace("status: concept\n", ""))
        code, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("missing status", err)

    def test_name_must_match_folder(self):
        (self.item / "item.yaml").write_text(GOOD.replace("name: led-x", "name: led-y"))
        code, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("the folder is 'led-x'", err)

    def test_bad_enums_and_licence_fail(self):
        bad = GOOD.replace("status: concept", "status: done").replace("licence: GPL-3.0-or-later", "licence: GPL 3")
        (self.item / "item.yaml").write_text(bad)
        code, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("status is 'done'", err)
        self.assertIn("not an SPDX id", err)

    def test_folder_without_item_yaml_fails(self):
        code, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("no item.yaml", err)

    def test_dot_folders_are_not_items(self):
        (self.root / "widgets" / ".hidden").mkdir()
        (self.item / "item.yaml").write_text(GOOD)
        self.assertEqual(self.run_main("--write"), (0, ""))

    def test_stale_catalog_fails(self):
        (self.item / "item.yaml").write_text(GOOD)
        self.run_main("--write")
        (self.item / "item.yaml").write_text(GOOD.replace("An LED", "A red LED"))
        code, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("run `just catalog`", err)


if __name__ == "__main__":
    unittest.main()
