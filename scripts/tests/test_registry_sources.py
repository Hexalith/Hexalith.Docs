import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from registry_sources import (
    CHECKER, DOCS, EXTERNAL, GitTree, check_packages, check_rule_references, check_source, source_pins,
)
from validate_registry import ROOT, audit, rule_catalog, validate


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.project = "src/Example/Example.csproj"
        self.packages = {"ids": ["Example"], "inventorySource": "src", "projectReadmes": []}
        self.contents = {self.project: "<Project><IsPackable>true</IsPackable></Project>",
                         "README.md": "Root"}
        self.tree = GitTree.__new__(GitTree)
        self.tree.files = self.contents.keys()
        self.tree.read = self.contents.__getitem__

    def test_pinned_docs_tree_is_read_by_sha_and_missing_files_are_reported(self):
        pins = source_pins(ROOT)
        self.assertEqual(len(pins), 21)
        tree = GitTree(ROOT, pins["Hexalith.Docs"], ["README.md"])
        self.assertIn("### Start here", tree.read("README.md"))
        with self.assertRaisesRegex(ValueError, "missing source file"):
            tree.read("unknown.md")

    def test_missing_external_repository_fails_instead_of_checking_the_parent(self):
        with self.assertRaisesRegex(ValueError, "missing local repository"):
            check_source(ROOT / "absent/docs", {"name": EXTERNAL}, "a" * 40, ["LICENSE"], set())

    @patch("registry_sources.git")
    def test_missing_external_revision_is_an_error(self, git):
        git.side_effect = ["a" * 40,
                           "\n".join(f"path references/R{i}" for i in range(19)),
                           "\n".join(f"160000 commit {'b'*40}\tR{i}" for i in range(19)),
                           "| Hexalith.BmadSkills | Pending |"]
        with self.assertRaisesRegex(ValueError, "external source revision"):
            source_pins(ROOT)

    def catalog_fixture(self, approved=True):
        """Create a registry and ledger independent of actual owner decisions."""
        rows, ledger = [], {}
        for name, revision in source_pins(ROOT).items():
            packages = {"ids": [], "count": 0, "primary": None, "inventorySource": None, "projectReadmes": []}
            status = "confirmed" if approved else "proposed"
            if approved:
                packages["ownerConfirmation"] = {"status": status, "sourceRevision": revision, "ids": []}
            rows.append({
                "name": name, "checkout": {DOCS: "self", EXTERNAL: "external"}.get(name, "direct"),
                "description": "A test module.", "descriptionStatus": status,
                "category": "technical", "categoryStatus": status, "quickstarts": [],
                "ciOwnerTarget": "self", "packages": packages, "appHost": None,
                "development": None, "operations": None, "devContainer": None,
                "badges": {"workflow": None, "licenseFile": None, "sonarKey": None},
            })
            review = ["Confirmed (0)", "Not applicable"] if approved else ["Pending (0 proposed)", "Pending"]
            ledger[name] = ["Pending", "Pending", "Unverified", *review]
        return {"schemaVersion": 1, "modules": rows}, ledger

    def test_source_mode_reads_all_rows_at_the_pins(self):
        registry, ledger = self.catalog_fixture()
        with patch("validate_registry.check_source") as check, patch("validate_registry.ledger_rows", return_value=ledger):
            self.assertEqual(validate(registry, ROOT, True), [])
        calls = {call.args[1]["name"]: call.args[2] for call in check.call_args_list}
        self.assertEqual(calls, source_pins(ROOT))
        self.assertIn(EXTERNAL, calls)

    def test_complete_project_readmes_take_precedence_over_the_root(self):
        check_packages(self.tree, self.packages)
        self.contents["src/Example/README.md"] = "Local"
        with self.assertRaisesRegex(ValueError, "README mappings"):
            check_packages(self.tree, self.packages)
        self.packages["projectReadmes"].append("src/Example/README.md")
        check_packages(self.tree, self.packages)

    def test_root_readme_required_for_each_fallback(self):
        del self.contents["README.md"]
        with self.assertRaisesRegex(ValueError, "root README"):
            check_packages(self.tree, self.packages)

    def test_empty_project_readme_cannot_override_a_valid_root(self):
        local = "src/Example/README.md"
        self.contents[local] = " \n"
        self.packages["projectReadmes"] = [local]
        with self.assertRaisesRegex(ValueError, "empty project README"):
            check_packages(self.tree, self.packages)

    def test_project_source_requires_the_complete_packable_set(self):
        self.contents["src/Extra.csproj"] = self.contents[self.project]
        with self.assertRaisesRegex(ValueError, "Extra"):
            check_packages(self.tree, self.packages)

    def test_manifest_and_project_must_identify_the_same_package(self):
        source = "tools/release-packages.json"
        self.packages["inventorySource"] = source
        self.contents[source] = json.dumps({"packages": [{"id": "Other", "project": self.project}]})
        with self.assertRaisesRegex(ValueError, "does not identify"):
            check_packages(self.tree, self.packages)
        self.contents[source] = json.dumps({"packages": [{"id": "Example", "project": self.project}]})
        check_packages(self.tree, self.packages)
        self.packages["ids"] = ["Other"]
        with self.assertRaisesRegex(ValueError, "IDs differ"):
            check_packages(self.tree, self.packages)

    def test_manifest_rejects_unconditionally_nonpackable_project(self):
        source = "tools/release-packages.json"
        self.packages["inventorySource"] = source
        self.contents[source] = json.dumps({"packages": [{"id": "Example", "project": self.project}]})
        self.contents[self.project] = "<Project><PropertyGroup><IsPackable>False</IsPackable></PropertyGroup></Project>"
        with self.assertRaisesRegex(ValueError, "IsPackable"):
            check_packages(self.tree, self.packages)
        self.contents[self.project] = self.contents[self.project].replace("<PropertyGroup>", '<PropertyGroup Condition="debug">')
        check_packages(self.tree, self.packages)

    def test_catalog_gate_requires_approval_without_blocking_offline_checks(self):
        for approved in (False, True):
            registry, ledger = self.catalog_fixture(approved)
            with self.subTest(approved=approved), patch("validate_registry.ledger_rows", return_value=ledger):
                self.assertEqual(validate(registry, ROOT), [])
                problems, report = audit(registry, ROOT, check_catalog=True)
                self.assertEqual(report["inventoryComplete"], approved)
                if approved:
                    self.assertEqual(problems, [])
                else:
                    self.assertTrue(any("confirmed description and category" in p for p in problems))
                    self.assertIn("catalog requires owner-confirmed inventories", problems)

    def test_only_default_validation_allows_shallow_docs_history(self):
        registry, ledger = self.catalog_fixture()
        docs = next(row for row in registry["modules"] if row["name"] == DOCS)
        docs["packages"]["ownerConfirmation"]["sourceRevision"] = "a" * 40
        pins = source_pins(ROOT)
        with (patch("validate_registry.ledger_rows", return_value=ledger),
              patch("validate_registry.source_pins", side_effect=lambda root: pins.copy()),
              patch("validate_registry.check_source"),
              patch("registry_sources.git", side_effect=ValueError("missing prior commit")) as git):
            self.assertEqual(validate(registry, ROOT), [])
            git.assert_not_called()
            for mode in ("check_sources", "check_catalog", "include_forecast"):
                with self.subTest(mode=mode):
                    problems, _ = audit(registry, ROOT, **{mode: True})
                    self.assertEqual(problems, ["missing prior commit"])

    def test_single_rule_table_rejects_duplicate_or_stray_ids_and_multiple_tables(self):
        table = "| Rule | Requirement | Verification |\n|---|---|---|\n"
        row = "| D-README | Write it | Review |\n"
        self.assertEqual(rule_catalog(table + row), {"D-README"})
        for addition in (row, "\nD-OTHER", "\n" + table + row, "| D-OTHER | No check |"):
            with self.subTest(addition=addition), self.assertRaises(ValueError):
                rule_catalog(table + row + addition)

    def test_unknown_checker_and_instruction_ids_report_the_origin(self):
        for path in (CHECKER, "hexalith-llm-instructions.md"):
            self.contents[path] = "D-README D-UNKNOWN"
            with self.assertRaisesRegex(ValueError, path + ".*D-UNKNOWN"):
                check_rule_references(self.tree, {path}, {"D-README"})
