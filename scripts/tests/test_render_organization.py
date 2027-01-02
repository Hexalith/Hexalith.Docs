import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from registry_sources import DOCS, EXTERNAL
from render_organization import BEGIN, END, PROFILE, CONTRIBUTING, main, render, sections


class OrganizationTests(unittest.TestCase):
    def setUp(self):
        self.pins = {f"Hexalith.Module{i}": "b" * 40 for i in range(19)}
        self.pins.update({DOCS: "a" * 40, EXTERNAL: "c" * 40})
        self.registry = {"schemaVersion": 1, "modules": [
            dict(name=name, checkout={DOCS: "self", EXTERNAL: "external"}.get(name, "direct"),
                 description="A test module.", descriptionStatus="confirmed",
                 category="technical", categoryStatus="confirmed", ciOwnerTarget="caller",
                 development="docs/development.md" if name == DOCS else None,
                 appHost=None, operations=None, devContainer=None, quickstarts=[],
                 packages=dict(ids=[], count=0, primary=None, inventorySource=None, projectReadmes=[]),
                 badges=dict(workflow=None, licenseFile=None, sonarKey=None))
            for name in self.pins
        ]}
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "profile").mkdir()
        for name in (PROFILE, CONTRIBUTING):
            (self.root / name).write_bytes(f"Intro\r\n{BEGIN}\r\nold\r\n{END}\r\nFooter".encode())

    def test_confirmed_catalog_and_only_registered_guides(self):
        row = self.registry["modules"][0]
        row.update(description="One confirmed sentence.", category="business", development="docs/A guide.md")
        content = sections(self.registry, self.pins)
        profile = "\n".join(content[PROFILE])
        self.assertIn(f"- [{row['name']}](https://github.com/Hexalith/{row['name']}) — One confirmed sentence.",
                      profile.split("## Technical modules")[0])
        self.assertEqual(profile.count("- [Hexalith."), 21)
        self.assertNotIn("Hexalith.Docs/blob/main", profile)
        self.assertIn(f"Hexalith.Docs/blob/{self.pins[DOCS][:16]}/docs/overview.md", profile)
        self.assertIn(f"- [{row['name']} development guide](https://github.com/Hexalith/{row['name']}/blob/main/docs/A%20guide.md)",
                      content[CONTRIBUTING])
        self.assertEqual(len(content[CONTRIBUTING]), sum(r["development"] is not None for r in self.registry["modules"]))
        self.registry["modules"].reverse()
        self.assertEqual(content, sections(self.registry, self.pins))

    def test_unconfirmed_or_invalid_rows_block_the_whole_render(self):
        for changes in ({"descriptionStatus": "proposed"}, {"categoryStatus": "proposed"},
                        {"category": None, "categoryStatus": "unconfirmed"}, {"development": "../README.md"},
                        {"name": "Hexalith.Unknown"}, {"description": "First.\nSecond."}):
            with self.subTest(changes=changes):
                with patch.dict(self.registry["modules"][0], changes), self.assertRaises(ValueError):
                    sections(self.registry, self.pins)

    def test_preserves_surrounding_bytes_checks_both_files_and_never_fixes_in_check_mode(self):
        content = sections(self.registry, self.pins)
        render(self.root, content, write=True)
        render(self.root, content)
        for name in content:
            path = self.root / name
            original = path.read_bytes()
            self.assertTrue(original.startswith(f"Intro\r\n{BEGIN}\r\n".encode()))
            self.assertTrue(original.endswith(f"\r\n{END}\r\nFooter".encode()))
            path.write_bytes(original.replace(b"development.md" if name == CONTRIBUTING else b"overview.md", b"edited"))
            with self.assertRaisesRegex(ValueError, name):
                render(self.root, content)
            self.assertIn(b"edited", path.read_bytes())
            render(self.root, content, write=True)
            self.assertEqual(path.read_bytes(), original)

    def test_malformed_second_file_never_changes_first(self):
        content = sections(self.registry, self.pins)
        original = (self.root / PROFILE).read_bytes()
        for markers in ([], [END, BEGIN], [BEGIN], [BEGIN, BEGIN, END], [BEGIN, END, END]):
            (self.root / CONTRIBUTING).write_text("\n".join(markers))
            with self.assertRaisesRegex(ValueError, "markers"):
                render(self.root, content, write=True)
            self.assertEqual((self.root / PROFILE).read_bytes(), original)

    def test_markers_cannot_hide_generated_links_in_a_code_example(self):
        content = sections(self.registry, self.pins)
        render(self.root, content, write=True)
        for name in content:
            path = self.root / name
            original = path.read_bytes()
            path.write_bytes(b"~~~markdown\n" + original + b"\n~~~\n")
            with self.assertRaisesRegex(ValueError, "visible"):
                render(self.root, content)
            path.write_bytes(original)

    def test_premature_link_and_excess_length_block_profile(self):
        for extra in ("[Try it](https://example.org)", "line\n" * 60):
            (self.root / PROFILE).write_text(f"{extra}\n{BEGIN}\n{END}\n")
            with self.assertRaisesRegex(ValueError, "profile"):
                render(self.root, sections(self.registry, self.pins), write=True)

    def test_cli_requires_reviewed_pin_and_uses_committed_registry(self):
        docs = self.root / "references" / DOCS
        (docs / ".git").mkdir(parents=True)
        approved = self.root / ".github/docs-revision"
        approved.parent.mkdir()
        approved.write_text("main")
        args = ["--repo-path", str(self.root)]
        with (patch("render_organization.source_pins", return_value=self.pins),
              patch("render_organization.docs_inputs", return_value=(self.registry, None)) as read,
              redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO())):
            self.assertEqual(main(args + ["--write"]), 1)
            read.assert_not_called()
            approved.write_text(self.pins[DOCS])
            self.assertEqual(main(args + ["--check"]), 1)
            read.assert_called_once_with(docs, self.pins, committed=True)
            self.assertEqual(main(args + ["--write"]), 0)
            self.assertEqual(main(args + ["--check"]), 0)
