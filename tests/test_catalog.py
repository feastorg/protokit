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
licence: CERN-OHL-S-2.0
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


CHAIN = """\
name: led-x
kind: widget
summary: "An LED"
source: kicad
origin:
  - author: first
    url: https://github.com/first/leds
    licence: {first}
  - author: second
    url: https://github.com/second/leds
    licence: {second}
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
        (self.root / "LICENSES").mkdir()
        for spdx in ("CC0-1.0", "CERN-OHL-S-2.0", "MIT"):
            (self.root / "LICENSES" / f"{spdx}.txt").write_text(spdx)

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

    def test_release_false_passes_and_is_marked_in_the_catalog(self):
        (self.item / "item.yaml").write_text(OWN + "release: false\n")
        self.assertEqual(self.run_main("--write"), (0, ""))
        self.assertIn("| concept, not released |", (self.root / "docs" / "catalog.md").read_text())

    def test_release_true_or_absent_is_not_marked(self):
        for extra in ("", "release: true\n"):
            with self.subTest(extra=extra):
                (self.item / "item.yaml").write_text(OWN + extra)
                self.assertEqual(self.run_main("--write"), (0, ""))
                catalog = (self.root / "docs" / "catalog.md").read_text()
                self.assertIn("| concept |", catalog)
                self.assertNotIn("concept, not released", catalog)

    def test_release_that_is_not_a_boolean_fails(self):
        self.assert_rejected(OWN + "release: no-thanks\n", "release is 'no-thanks', not true or false")

    def test_unreleased_naming_a_folder_here_passes(self):
        (self.item / "cell").mkdir()
        self.assertEqual(self.errors(OWN + "unreleased: [cell]\n"), "")

    def test_unreleased_naming_no_folder_here_fails(self):
        self.assert_rejected(OWN + "unreleased: [cell]\n", "unreleased names 'cell', which is not a folder here")

    def test_unreleased_that_is_not_a_list_of_names_fails(self):
        (self.item / "cell").mkdir()
        for value in ("cell", "[]", "[../x]", "[1]", "[.]", "[..]", "[cell, cell]"):
            with self.subTest(value=value):
                self.assert_rejected(OWN + f"unreleased: {value}\n", "unreleased must be a list of the item's folder names")

    def test_unreleased_folders_are_marked_in_the_catalog(self):
        (self.item / "cell").mkdir()
        (self.item / "item.yaml").write_text(OWN + "unreleased: [cell]\n")
        self.assertEqual(self.run_main("--write"), (0, ""))
        self.assertIn("| concept, not released: cell |", (self.root / "docs" / "catalog.md").read_text())

    def test_unreleased_on_an_item_not_released_fails(self):
        (self.item / "cell").mkdir()
        self.assert_rejected(OWN + "release: false\nunreleased: [cell]\n", "not released at all")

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
        self.assert_rejected(OWN.replace('"An LED"', '"An LED\\nred"'), "summary must be one line")

    def test_summary_with_a_carriage_return_fails(self):
        self.assert_rejected(OWN.replace('"An LED"', '"An LED\\rred"'), "summary must be one line")

    def test_empty_summary_fails(self):
        self.assert_rejected(OWN.replace('"An LED"', '"  "'), "summary must be one line")

    def test_summary_that_is_not_text_fails(self):
        self.assert_rejected(OWN.replace('"An LED"', "5"), "summary must be one line")

    def test_list_value_gives_a_message(self):
        self.assert_rejected(OWN.replace("licence: CERN-OHL-S-2.0", "licence: [MIT]"), "licence ['MIT'] has no text in LICENSES/")

    def test_list_as_a_key_gives_a_message(self):
        self.assert_rejected(OWN + "[a]: 1\n", "is not a plain value")

    def test_unknown_source_fails(self):
        self.assert_rejected(OWN.replace("source: kicad", "source: eagle"), "source is 'eagle'")

    def test_unknown_status_fails(self):
        self.assert_rejected(OWN.replace("status: concept", "status: done"), "status is 'done'")

    def test_licence_with_no_text_file_fails(self):
        self.assert_rejected(OWN.replace("CERN-OHL-S-2.0", "GPL"), "licence 'GPL' has no text in LICENSES/")

    def test_licence_without_its_text_fails(self):
        (self.root / "LICENSES" / "CERN-OHL-S-2.0.txt").unlink()
        self.assert_rejected(OWN, "licence 'CERN-OHL-S-2.0' has no text in LICENSES/")

    def test_stray_file_in_licenses_fails(self):
        (self.root / "LICENSES" / "notes.md").write_text("x")
        self.assert_rejected(OWN, "LICENSES/notes.md: LICENSES/ holds licence texts")

    def test_folder_named_like_a_text_is_not_a_licence(self):
        (self.root / "LICENSES" / "CERN-OHL-S-2.0.txt").unlink()
        (self.root / "LICENSES" / "CERN-OHL-S-2.0.txt").mkdir()
        self.assert_rejected(OWN, "licence 'CERN-OHL-S-2.0' has no text in LICENSES/")

    def test_subfolder_in_licenses_fails(self):
        (self.root / "LICENSES" / "more").mkdir()
        self.assert_rejected(OWN, "LICENSES/more: LICENSES/ holds licence texts")

    def test_kicad_item_without_a_project_fails(self):
        (self.item / "led-x.kicad_pro").unlink()
        self.assert_rejected(OWN, "holds no .kicad_pro")

    def test_pkidl_item_with_its_board_file_and_rules_passes(self):
        (self.item / "board.py").write_text("")
        self.assertEqual(self.errors(OWN.replace("source: kicad", "source: pkidl")), "")

    def test_pkidl_item_without_its_board_file_or_rules_fails(self):
        pkidl = OWN.replace("source: kicad", "source: pkidl")
        self.assert_rejected(pkidl, "source is pkidl, and the folder holds no board.py")
        (self.item / "board.py").write_text("")
        (self.item / "led-x.kicad_pro").rename(self.item / "other.kicad_pro")
        self.assert_rejected(pkidl, "source is pkidl, and the folder holds no led-x.kicad_pro")

    # Origins

    def test_origin_that_is_not_a_list_fails(self):
        self.assert_rejected(OWN.replace("origin: null", "origin: someone"), "origin must be null or a list")

    def test_origin_entry_with_wrong_keys_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("    licence: MIT", "    note: x")
        self.assert_rejected(text, "origin 1 must have exactly")

    def test_empty_origin_list_fails(self):
        self.assert_rejected(OWN.replace("origin: null", "origin: []"), "origin must be null or a list")

    def test_origin_entry_with_an_extra_key_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("    licence: MIT", "    licence: MIT\n    note: x")
        self.assert_rejected(text, "origin 1 must have exactly")

    def test_origin_author_that_is_not_text_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("author: someone", "author: 42")
        self.assert_rejected(text, "author 42 is not a plain name")

    def test_origin_url_with_brackets_fails(self):
        text = PORT.format(origin_licence="MIT", licence="MIT").replace("someone/leds", "someone/(leds)")
        self.assert_rejected(text, "is not a plain https URL")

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

    def test_chain_keeps_the_last_designs_licence(self):
        self.assertEqual(self.errors(CHAIN.format(first="CC0-1.0", second="MIT", licence="MIT")), "")

    def test_chain_through_an_unlicensed_port_cannot_take_the_original_licence(self):
        text = CHAIN.format(first="CC0-1.0", second="NOASSERTION", licence="CC0-1.0")
        self.assert_rejected(text, "cannot be CC0-1.0")

    def test_chain_from_an_unlicensed_original_cannot_be_relicensed(self):
        self.assert_rejected(CHAIN.format(first="NOASSERTION", second="MIT", licence="MIT"), "cannot be MIT")

    def test_port_relicensed_fails(self):
        self.assert_rejected(PORT.format(origin_licence="MIT", licence="CC0-1.0"), "a port keeps the licence")

    def test_own_design_without_a_licence_fails(self):
        self.assert_rejected(OWN.replace("CERN-OHL-S-2.0", "NOASSERTION"), "an item of our own is CERN-OHL-S-2.0, not NOASSERTION")

    def test_own_design_under_another_licence_fails(self):
        self.assert_rejected(OWN.replace("CERN-OHL-S-2.0", "MIT"), "an item of our own is CERN-OHL-S-2.0, not MIT")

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
