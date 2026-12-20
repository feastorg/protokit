import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import catalog  # noqa: E402

OWN = """\
name: led-x
kind: widget
summary: "An LED"
source: kicad
origin: null
licence: GPL-3.0-or-later
status: concept
"""

PORT = """\
name: led-x
kind: widget
summary: "An LED"
source: kicad
origin:
  - author: someone
    url: https://github.com/someone/leds
    licence: {origin_licence}
licence: {licence}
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

    def errors(self, text):
        (self.item / "item.yaml").write_text(text)
        return "\n".join(catalog.load(self.root)[1])

    def assert_rejected(self, text, message):
        self.assertIn(message, self.errors(text))

    def run_main(self, *args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = catalog.main(list(args), root=self.root)
        return code, err.getvalue()

    # Items that pass

    def test_own_design_passes(self):
        self.assertEqual(self.errors(OWN), "")

    def test_port_keeps_upstream_licence(self):
        self.assertEqual(self.errors(PORT.format(origin_licence="CC0-1.0", licence="CC0-1.0")), "")

    def test_port_of_unlicensed_design_passes_as_noassertion(self):
        self.assertEqual(self.errors(PORT.format(origin_licence="NOASSERTION", licence="NOASSERTION")), "")

    # Fields

    def test_missing_field_fails(self):
        self.assert_rejected(OWN.replace("status: concept\n", ""), "missing status")

    def test_unknown_field_fails(self):
        self.assert_rejected(OWN + "colour: red\n", "unknown colour")

    def test_duplicate_key_fails(self):
        self.assert_rejected(OWN + "status: released\n", "duplicate key 'status'")

    def test_name_must_match_folder(self):
        self.assert_rejected(OWN.replace("name: led-x", "name: led-y"), "the folder is 'led-x'")

    def test_kind_must_match_top_folder(self):
        self.assert_rejected(OWN.replace("kind: widget", "kind: board"), "an item in widgets/ is 'widget'")

    def test_summary_with_a_pipe_fails(self):
        self.assert_rejected(OWN.replace('"An LED"', '"An LED | red"'), "summary must be one line")

    def test_summary_over_two_lines_fails(self):
        self.assert_rejected(OWN.replace('"An LED"', '"An LED\\r\\nred"'), "summary must be one line")

    def test_unknown_source_fails(self):
        self.assert_rejected(OWN.replace("source: kicad", "source: eagle"), "source is 'eagle'")

    def test_unknown_status_fails(self):
        self.assert_rejected(OWN.replace("status: concept", "status: done"), "status is 'done'")

    def test_licence_outside_the_list_fails(self):
        self.assert_rejected(OWN.replace("GPL-3.0-or-later", "GPL"), "licence 'GPL' is not one of")

    def test_kicad_item_without_a_project_fails(self):
        (self.item / "led-x.kicad_pro").unlink()
        self.assert_rejected(OWN, "holds no .kicad_pro")

    # Origins

    def test_origin_that_is_not_a_list_fails(self):
        self.assert_rejected(OWN.replace("origin: null", "origin: someone"), "origin must be null or a list")

    def test_origin_entry_with_wrong_keys_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("    licence: MIT", "    note: x")
        self.assert_rejected(text, "origin 1 must have exactly")

    def test_origin_author_with_markdown_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("author: someone", "author: a](https://x)")
        self.assert_rejected(text, "is not a plain name")

    def test_origin_url_that_is_not_plain_https_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("https://github.com/someone/leds", "http://x")
        self.assert_rejected(text, "is not a plain https URL")

    def test_origin_licence_outside_the_list_fails(self):
        self.assert_rejected(PORT.format(origin_licence="BSD", licence="MIT"), "origin 1: licence 'BSD'")

    # Licence rules

    def test_relicensing_an_unlicensed_design_fails(self):
        self.assert_rejected(PORT.format(origin_licence="NOASSERTION", licence="MIT"), "cannot be MIT")

    def test_own_design_without_a_licence_fails(self):
        self.assert_rejected(OWN.replace("GPL-3.0-or-later", "NOASSERTION"), "an item of our own states its licence")

    # Folders and the catalog

    def test_folder_without_item_yaml_fails(self):
        self.assertIn("no item.yaml", "\n".join(catalog.load(self.root)[1]))

    def test_dot_folders_are_not_items(self):
        (self.root / "widgets" / ".hidden").mkdir()
        self.assertEqual(self.errors(OWN), "")

    def test_good_item_writes_then_checks_clean(self):
        (self.item / "item.yaml").write_text(OWN)
        self.assertEqual(self.run_main("--write"), (0, ""))
        self.assertEqual(self.run_main("--check"), (0, ""))

    def test_stale_catalog_fails(self):
        (self.item / "item.yaml").write_text(OWN)
        self.run_main("--write")
        (self.item / "item.yaml").write_text(OWN.replace("An LED", "A red LED"))
        code, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("run `just catalog`", err)


if __name__ == "__main__":
    unittest.main()
