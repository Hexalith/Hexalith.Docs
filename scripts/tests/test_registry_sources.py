import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from registry_sources import (
    CATALOG, CHECKER, COPILOT, DOCS, DOCS_CHECKERS, EXTERNAL, LEDGER, REGISTRY, GitTree, check_docs_review,
    check_packages, check_rule_references, check_source, docs_inventory_revision, preview_inputs,
    source_pins,
)
from validate_registry import ROOT, audit, check_hub, rule_catalog, validate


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

    def test_swapping_project_directories_misdirects_both_readmes(self):
        project = self.contents.pop(self.project)
        self.contents["src/Other/Example.csproj"] = project
        self.contents["src/Example/Other.csproj"] = project
        self.packages["ids"].append("Other")
        for package in self.packages["ids"]:
            readme = f"src/{package}/README.md"
            self.contents[readme] = package
            self.packages["projectReadmes"].append(readme)
        with self.assertRaisesRegex(ValueError, "README mappings"):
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

    @patch("registry_sources.git")
    def test_docs_root_project_invalidates_empty_approval_and_is_checked_at_the_pin(self, git):
        earlier, current = "a" * 40, "b" * 40
        packages = {"inventorySource": None, "ids": [], "projectReadmes": [],
                    "ownerConfirmation": {"status": "confirmed", "sourceRevision": earlier, "ids": []}}
        git.side_effect = [earlier, "docs/overview.md\0New.csproj\0"]
        self.assertEqual(docs_inventory_revision(ROOT, packages, current), current)
        for name in (DOCS, "Hexalith.Platform", EXTERNAL):
            with self.subTest(name=name), patch.object(Path, "exists", return_value=True):
                git.reset_mock()
                git.side_effect = ["commit", "New.csproj\0README.md\0", "100644 blob abc\tNew.csproj\0",
                                   self.contents[self.project]]
                with self.assertRaisesRegex(ValueError, "IDs differ.*New"):
                    check_source(ROOT, {"name": name, "packages": packages}, current, [], set())
                self.assertIn("New.csproj", git.call_args_list[2].args)

    def test_manifest_and_project_must_identify_the_same_package(self):
        source = "tools/release-packages.json"
        self.packages["inventorySource"] = source
        self.contents[source] = json.dumps({"packages": [{"id": "Other", "project": self.project}]})
        with self.assertRaisesRegex(ValueError, "does not identify"):
            check_packages(self.tree, self.packages)
        self.contents[source] = json.dumps({"packages": [{"id": "Example", "project": self.project}]})
        self.contents["Extra.csproj"] = self.contents[self.project]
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

    def test_manifest_uses_last_effective_package_id(self):
        source = "tools/release-packages.json"
        self.packages["inventorySource"] = source
        self.contents[source] = json.dumps({"packages": [{"id": "Example", "project": self.project}]})
        first = "<PropertyGroup><PackageId>Example</PackageId></PropertyGroup>"
        last = "<PropertyGroup><PackageId>Other</PackageId></PropertyGroup>"
        for override in (last, last.replace("PackageId", "PackageID")):
            self.contents[self.project] = f'<Project xmlns="urn:test">{first}{override}</Project>'
            with self.assertRaisesRegex(ValueError, "does not identify"):
                check_packages(self.tree, self.packages)
            self.contents[self.project] = f"<Project>{override}{first}</Project>"
            check_packages(self.tree, self.packages)

    def test_unresolved_conditional_package_id_fails_until_superseded(self):
        stable = "<PropertyGroup><PackageId>Example</PackageId><IsPackable>true</IsPackable></PropertyGroup>"
        for override in (
            '<PropertyGroup Condition="debug"><PackageId>Other</PackageId></PropertyGroup>',
            '<PropertyGroup><PackageId Condition="debug">Other</PackageId></PropertyGroup>',
            '<Choose><When Condition="debug"><PropertyGroup><PackageId>Other</PackageId></PropertyGroup></When></Choose>',
        ):
            with self.subTest(override=override):
                self.contents[self.project] = f"<Project>{stable}{override}</Project>"
                with self.assertRaisesRegex(ValueError, "conditional PackageId"):
                    check_packages(self.tree, self.packages)
                self.contents[self.project] = f"<Project>{override}{stable}</Project>"
                check_packages(self.tree, self.packages)

    @patch("validate_registry.preview_inputs", return_value=[])
    def test_catalog_gate_requires_approval_without_blocking_offline_checks(self, _preview):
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

    @patch("registry_sources.GitTree")
    @patch("registry_sources.git_bytes")
    @patch("registry_sources.git")
    def test_preview_identifies_changed_files_and_alternate_or_injected_registry(self, git, blob, tree):
        tree.return_value.files = set(CATALOG)
        blob.side_effect = lambda root, *args: (root / args[-1].split(":", 1)[1]).read_bytes()
        registry = {"modules": []}
        git.side_effect = ["", "{}"]
        self.assertEqual(preview_inputs(ROOT, "sha", registry, None), [REGISTRY])
        git.side_effect = [""]
        self.assertEqual(preview_inputs(ROOT, "sha", registry, ROOT / "copy.json"),
                         [f"alternate registry {ROOT / 'copy.json'}"])
        for path in (LEDGER, REGISTRY, "docs/documentation-standard.md"):
            with self.subTest(path=path):
                git.reset_mock()
                git.side_effect = [path + "\n", json.dumps(registry)]
                self.assertEqual(preview_inputs(ROOT, "sha", registry, ROOT / REGISTRY), [path])
                self.assertIn(path, git.call_args_list[0].args)

    def test_clean_diff_cannot_hide_missing_nonregular_or_modified_catalog_inputs(self):
        self.assertTrue({"scripts/validate_registry.py", "scripts/registry_sources.py", "scripts/inventory.py",
                         "scripts/verify_published_readmes.py"}.issubset(CATALOG))
        responses = {"diff": "", "show": "{}", "cat-file": "commit"}
        with (tempfile.TemporaryDirectory() as temp,
              patch("registry_sources.git", side_effect=lambda _, command, *args: responses[command]),
              patch("registry_sources.git_bytes", return_value=b"{}")):
            root = Path(temp)
            (root / ".git").mkdir()
            for path in CATALOG:
                (root / path).parent.mkdir(exist_ok=True, parents=True)
                (root / path).write_bytes(b"{}")
            for path in CATALOG:
                for mode in ("", "120000", "100644"):
                    responses["ls-tree"] = "".join(
                        f"{mode if name == path else '100644'} blob abc\t{name}\0"
                        for name in CATALOG if name != path or mode)
                    if mode == "100644":
                        self.assertEqual(preview_inputs(root, "sha", {}, None), [])
                        (root / path).write_bytes(b"{}\n")
                    with self.subTest(path=path, mode=mode):
                        self.assertEqual(preview_inputs(root, "sha", {}, None), [path])
                    (root / path).write_bytes(b"{}")

    def test_even_fully_confirmed_preview_is_not_a_committed_catalog(self):
        registry, ledger = self.catalog_fixture()
        with patch("validate_registry.ledger_rows", return_value=ledger):
            problems, report = audit(registry, ROOT, include_forecast=True, registry_path=ROOT / "copy.json")
            self.assertEqual(problems, [])
            self.assertTrue(report["inventoryComplete"])
            self.assertIn(f"alternate registry {ROOT / 'copy.json'}", report["previewInputs"])
            problems, _ = audit(registry, ROOT, check_catalog=True, registry_path=ROOT / "copy.json")
            self.assertIn("requires committed inputs", problems[0])

    def test_offline_checks_history_and_accepts_pending_after_a_source_change(self):
        registry, ledger = self.catalog_fixture()
        docs = next(row for row in registry["modules"] if row["name"] == DOCS)
        earlier = "a" * 40
        docs["packages"]["ownerConfirmation"]["sourceRevision"] = earlier
        pins = source_pins(ROOT)
        with (patch("validate_registry.ledger_rows", return_value=ledger),
              patch("validate_registry.source_pins", side_effect=lambda root: pins.copy()),
              patch("validate_registry.preview_inputs", return_value=[]),
              patch("registry_sources.git", side_effect=[earlier, "src/Changed.csproj"] * 2)):
            self.assertIn("Pending (0 proposed)", validate(registry, ROOT)[0])
            ledger[DOCS][3:] = ["Pending (0 proposed)", "Pending"]
            problems, report = audit(registry, ROOT)
            self.assertEqual(problems, [])
            self.assertEqual(report["pendingInventories"], 1)
            self.assertFalse(report["repositories"][DOCS]["packageExempt"])

    def test_inventory_reset_preview_requires_changed_package_input_and_grants_no_credit(self):
        registry, ledger = self.catalog_fixture()
        ledger[DOCS][3:] = ["Pending (0 proposed)", "Pending"]
        with (patch("validate_registry.ledger_rows", return_value=ledger),
              patch("validate_registry.preview_inputs") as preview):
            preview.return_value = [LEDGER, "scripts/docs_paired_check.py"]
            self.assertIn("Confirmed (0)", validate(registry, ROOT)[0])
            preview.return_value = [LEDGER, ".github/workflows/documentation.yml"]
            problems, report = audit(registry, ROOT)
            self.assertEqual(problems, [])
            self.assertEqual(report["pendingInventories"], 1)
            self.assertFalse(report["repositories"][DOCS]["packageExempt"])
            problems, _ = audit(registry, ROOT, check_catalog=True)
            self.assertIn("catalog requires owner-confirmed inventories", problems)

    def test_only_default_validation_allows_shallow_docs_history_without_credit(self):
        registry, ledger = self.catalog_fixture()
        docs = next(row for row in registry["modules"] if row["name"] == DOCS)
        docs["packages"]["ownerConfirmation"]["sourceRevision"] = "a" * 40
        pins = source_pins(ROOT)
        with (patch("validate_registry.ledger_rows", return_value=ledger),
              patch("validate_registry.source_pins", side_effect=lambda root: pins.copy()),
              patch("validate_registry.check_source"),
              patch("validate_registry.preview_inputs", return_value=[]),
              patch("registry_sources.git") as git):
            missing = ValueError("missing prior commit")
            git.side_effect = [missing, "true"]
            problems, report = audit(registry, ROOT)
            self.assertEqual(problems, [])
            self.assertFalse(report["inventoryComplete"])
            self.assertEqual(report["unknownPackageCounts"], 1)
            self.assertFalse(report["repositories"][DOCS]["packageExempt"])
            git.side_effect = [missing, "false"]
            self.assertIn("missing prior commit", validate(registry, ROOT)[0])
            git.side_effect = missing
            for mode in ("check_sources", "check_catalog", "include_forecast"):
                with self.subTest(mode=mode):
                    problems, _ = audit(registry, ROOT, **{mode: True})
                    self.assertIn("missing prior commit", problems[0])

    def docs_review_fixture(self, ledger, reviewed):
        ledger[DOCS][:3] = [
            "2026-12-19 / owner",
            f"Passed {reviewed} [Docs](https://github.com/Hexalith/Hexalith.Docs/actions/runs/12)",
            f"Passed {reviewed} [fail-mode](https://github.com/Hexalith/Hexalith.Docs/actions/runs/34)",
        ]

    def test_docs_review_can_follow_inventory_approval_and_precede_ledger_entry(self):
        registry, ledger = self.catalog_fixture()
        approved, reviewed, current = "a" * 40, "b" * 40, "c" * 40
        docs = next(row for row in registry["modules"] if row["name"] == DOCS)
        docs["packages"]["ownerConfirmation"]["sourceRevision"] = approved
        self.docs_review_fixture(ledger, reviewed)
        pins = source_pins(ROOT)
        pins[DOCS] = current
        external = f"| Hexalith.BmadSkills | `{pins[EXTERNAL]}` |"
        with (patch("validate_registry.source_pins", return_value=pins),
              patch("validate_registry.preview_inputs", return_value=[]),
              patch("validate_registry.ledger_rows", return_value=ledger),
              patch("registry_sources.git") as git):
            git.side_effect = [approved, f"docs/overview.md\0{REGISTRY}\0", reviewed, LEDGER, external]
            problems, report = audit(registry, ROOT, include_forecast=True)
            self.assertEqual(problems, [])
            self.assertEqual(report["docsRevision"], current)
            self.assertEqual(report["repositories"][DOCS]["sourceRevision"], approved)
            self.assertEqual(report["repositories"][DOCS]["reviewRevision"], reviewed)
            self.assertFalse(report["repositories"][DOCS]["migrationOpen"])
            self.assertEqual(report["openMigrations"], 20)
            for index in (1, 2):
                self.docs_review_fixture(ledger, reviewed)
                ledger[DOCS][index] = ledger[DOCS][index].replace(reviewed, approved)
                git.side_effect = [approved, ""]
                self.assertIn("reviewed source SHA", validate(registry, ROOT)[0])
            self.docs_review_fixture(ledger, approved)
            git.side_effect = [approved, "docs/overview.md", approved, "docs/overview.md"]
            self.assertIn("docs/overview.md", validate(registry, ROOT)[0])

    @patch("registry_sources.git")
    def test_docs_review_requires_unchanged_pages_pins_and_validation_inputs(self, git):
        reviewed, current, external = "a" * 40, "b" * 40, "c" * 40
        for path in ("README.md", "docs/development.md", "docs/documentation-standard.md", REGISTRY,
                     ".gitmodules", "references/Hexalith.Builds", ".github/workflows/docs.yml",
                     "scripts/inventory.py", "templates/readme.md", "New.csproj"):
            git.side_effect = [reviewed, path]
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "predates a change"):
                check_docs_review(ROOT, reviewed, current, external)
        git.side_effect = [reviewed, LEDGER, f"| Hexalith.BmadSkills | `{'d' * 40}` |"]
        with self.assertRaisesRegex(ValueError, "BmadSkills pin"):
            check_docs_review(ROOT, reviewed, current, external)
        git.side_effect = ["d" * 40]
        with self.assertRaisesRegex(ValueError, "not an earlier Docs commit"):
            check_docs_review(ROOT, reviewed, current, external)

    def test_shallow_history_withholds_docs_review_independently_of_package_approval(self):
        registry, ledger = self.catalog_fixture()
        self.docs_review_fixture(ledger, "b" * 40)
        with (patch("validate_registry.ledger_rows", return_value=ledger),
              patch("validate_registry.source_pins", return_value=source_pins(ROOT)),
              patch("validate_registry.preview_inputs", return_value=[]),
              patch("validate_registry.check_source"),
              patch("registry_sources.git") as git):
            missing = ValueError("missing review commit")
            git.side_effect = [missing, "true"]
            problems, report = audit(registry, ROOT)
            self.assertEqual(problems, [])
            self.assertTrue(report["repositories"][DOCS]["packageExempt"])
            self.assertIsNone(report["repositories"][DOCS]["reviewRevision"])
            self.assertEqual(report["openMigrations"], 21)
            git.side_effect = missing
            for mode in ("check_sources", "check_catalog", "include_forecast"):
                with self.subTest(mode=mode):
                    problems, _ = audit(registry, ROOT, **{mode: True})
                    self.assertIn("missing review commit", problems[0])

    def test_module_reviews_require_a_docs_commit_that_pins_the_hosted_revision(self):
        pins = source_pins(ROOT)
        reviewed = "f" * 40
        for name in ("Hexalith.Platform", EXTERNAL):
            registry, ledger = self.catalog_fixture()
            ledger[name][:3] = [
                "2026-12-19 / owner",
                f"Passed {reviewed} [Docs](https://github.com/Hexalith/Hexalith.Docs/actions/runs/12)",
                f"Passed {pins[name]} [fail-mode](https://github.com/Hexalith/{name}/actions/runs/34)",
            ]
            with (self.subTest(name=name),
                  patch("validate_registry.ledger_rows", return_value=ledger),
                  patch("validate_registry.preview_inputs", return_value=[]),
                  patch("validate_registry.source_pins", return_value=pins),
                  patch("registry_sources.source_pins", return_value=pins) as at_commit,
                  patch("registry_sources.git") as git):
                git.side_effect = [reviewed, "docs/overview.md"]
                problems, report = audit(registry, ROOT, include_forecast=True)
                self.assertEqual(problems, [])
                self.assertEqual(report["repositories"][name]["reviewRevision"], reviewed)
                self.assertEqual(report["openMigrations"], 20)
                at_commit.assert_called_once_with(ROOT, reviewed)
                git.side_effect = [reviewed, ""]
                at_commit.return_value = {**pins, name: "e" * 40}
                self.assertIn("must pin", validate(registry, ROOT)[0])
                git.side_effect = [ValueError("missing commit"), "true"]
                problems, report = audit(registry, ROOT)
                self.assertEqual(problems, [])
                self.assertEqual(report["openMigrations"], 21)
                git.side_effect = ValueError("missing commit")
                self.assertIn("need history", audit(registry, ROOT, include_forecast=True)[0][0])
                ledger[name][2] = ledger[name][2].replace(pins[name], reviewed)
                self.assertIn("hosted docs check", validate(registry, ROOT)[0])

    def test_single_rule_table_rejects_duplicate_or_stray_ids_and_multiple_tables(self):
        table = "| Rule | Requirement | Verification |\n|---|---|---|\n"
        row = "| D-README | Write it | Review |\n"
        self.assertEqual(rule_catalog(table + row), {"D-README"})
        for addition in (row, "\nD-OTHER", "\n" + table + row, "| D-OTHER | No check |"):
            with self.subTest(addition=addition), self.assertRaises(ValueError):
                rule_catalog(table + row + addition)

    def test_rule_table_must_be_visible_outside_comments_and_code(self):
        table = "| Rule | Requirement | Verification |\n|---|---|---|\n| D-ID | Name | Check |\n"
        for start, end in (("```markdown", "```"), ("  ~~~~", "~~~~~"), ("text <!--", "-->"),
                           ("<!--\n```", "-->"), ("````\n```", "````"),
                           ("<pre>", "</pre>"), ('<PRE class="example">', "</PRE>")):
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, "one Markdown"):
                rule_catalog(start + "\n" + table + end)
        self.assertEqual(rule_catalog("```\n<!--\n```\n" + table), {"D-ID"})

    def test_hidden_start_here_and_overview_links_are_not_navigation(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        overview = "[Registry](module-registry.json)"
        for start, end in (("<!--", "-->"), ("```", "```"), ("<pre>", "</pre>")):
            hidden = readme.replace("### Start here", f"### Start here\n{start}") + "\n" + end
            with self.subTest(start=start), patch.object(Path, "read_text", return_value=hidden):
                with self.assertRaisesRegex(ValueError, "Start here"):
                    check_hub(ROOT)
            hidden = f"{start}\n{overview}\n{end}"
            with self.subTest(start=start), patch.object(Path, "read_text", side_effect=[readme, hidden]):
                with self.assertRaisesRegex(ValueError, "overview needs"):
                    check_hub(ROOT)

    def test_navigation_requires_visible_markdown_links_with_text(self):
        base = "https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/"
        readme = f"""### Start here
[Overview]({base}overview.md)
[Registry]({base}module-registry.json)
[Standard]({base}documentation-standard.md)
"""
        for template in ("`[Overview]({})`", "``[Overview]({})``", "![Overview]({})", "[]({})",
                         "[   ]({})", "[&nbsp;]({})", "missing]({})", r"\[Overview]({})",
                         "[Registry]<!-- note -->({})"):
            hidden = readme.replace(f"[Overview]({base}overview.md)", template.format(base + "overview.md"))
            with self.subTest(template=template), patch.object(Path, "read_text", return_value=hidden):
                with self.assertRaisesRegex(ValueError, "Start here"):
                    check_hub(ROOT)
            overview = template.format("module-registry.json")
            with self.subTest(template=template), patch.object(Path, "read_text", side_effect=[readme, overview]):
                with self.assertRaisesRegex(ValueError, "overview needs"):
                    check_hub(ROOT)

    @patch("registry_sources.git", return_value="hexalith-llm-instructions.md\n.github\n")
    def test_ai_tools_requires_and_reads_the_pinned_copilot_file(self, _git):
        row = {"name": "Hexalith.AI.Tools", "packages": self.packages}
        self.contents["hexalith-llm-instructions.md"] = "D-README"
        self.contents[COPILOT] = "D-UNKNOWN"
        with patch("registry_sources.GitTree", return_value=self.tree) as tree:
            with self.assertRaisesRegex(ValueError, COPILOT + ".*D-UNKNOWN"):
                check_source(ROOT, row, "a" * 40, [], {"D-README"})
            self.assertIn(COPILOT, tree.call_args.args[2])

    def test_builds_audits_pinned_runtime_helpers_including_new_emitters(self):
        row = {"name": "Hexalith.Builds", "packages": self.packages}
        rules = rule_catalog((ROOT / "docs/documentation-standard.md").read_text(encoding="utf-8"))
        helper = "Github/lib/checks/new_helper.py"
        self.contents.update({
            CHECKER: "D-README",
            "Github/lib/readme_samples.py": "D-PACKAGE D-QUICKSTART",
            helper: "D-PLANNING",
            "Github/lib/tests/test_docs_check.py": "D-UNKNOWN",
            "Github/lib/tests/fixtures/negative.py": "D-UNKNOWN",
        })
        with tempfile.TemporaryDirectory() as tmp, patch("registry_sources.GitTree", return_value=self.tree) as tree:
            preview = Path(tmp)
            local = preview / helper
            local.parent.mkdir(parents=True)
            local.write_text("D-UNKNOWN", encoding="utf-8")
            check_source(ROOT, row, "a" * 40, [], rules, preview_root=preview)
            self.assertIn("Github/lib", tree.call_args.args[2])

            # A local edit cannot repair an undefined rule at the Builds gitlink.
            local.write_text("D-PLANNING", encoding="utf-8")
            self.contents[helper] = "D-UNKNOWN"
            with self.assertRaisesRegex(ValueError, helper + ".*D-UNKNOWN"):
                check_source(ROOT, row, "a" * 40, [], rules, preview_root=preview)

    def test_unknown_checker_and_instruction_ids_report_the_origin(self):
        for path in (CHECKER, "hexalith-llm-instructions.md", *DOCS_CHECKERS):
            self.contents[path] = "D-README D-UNKNOWN"
            with self.assertRaisesRegex(ValueError, path + ".*D-UNKNOWN"):
                check_rule_references(self.tree, {path}, {"D-README"})

    def test_real_docs_checkers_cite_only_rules_in_the_standard(self):
        rules = rule_catalog((ROOT / "docs/documentation-standard.md").read_text(encoding="utf-8"))
        expected = {
            "scripts/docs_paired_check.py", "scripts/calibrate_planning.py", "scripts/live_link_check.py",
            "scripts/verify_published_readmes.py", "scripts/verify_readme_samples.py",
            "scripts/verify_agent_rules.py", "scripts/markdown_utils.py", "scripts/check_output.py",
        }
        self.assertLessEqual(expected, set(DOCS_CHECKERS))
        # No committed blob can stand in for a missing working file.
        check_rule_references(self.tree, DOCS_CHECKERS, rules, preview_root=ROOT)

    def test_only_adopted_cicd_repositories_must_register_ci_yml(self):
        config = ".github/hexalith-ci.json"
        row = {"name": "Hexalith.Platform", "packages": self.packages,
               "badges": {"workflow": "tuple-ci.yml"}, "ciOwnerTarget": "CiCd"}
        with patch("registry_sources.GitTree", return_value=self.tree) as tree:
            check_source(ROOT, row, "a" * 40, [], set())
            self.assertIn(config, tree.call_args.args[2])
            self.contents[config] = "{}"
            for workflow in ("tuple-ci.yml", None):
                row["badges"]["workflow"] = workflow
                with self.subTest(workflow=workflow), self.assertRaisesRegex(ValueError, "ci.yml"):
                    check_source(ROOT, row, "a" * 40, [], set())
            row["badges"]["workflow"] = "ci.yml"
            check_source(ROOT, row, "a" * 40, [], set())
            row.update(ciOwnerTarget="self", badges={"workflow": "builds-ci.yml"})
            check_source(ROOT, row, "a" * 40, [], set())

    def test_docs_source_checks_docs_checker_scripts_against_16_rule_catalog(self):
        self.assertTrue(set(DOCS_CHECKERS).issubset(CATALOG))
        self.assertEqual(len(CATALOG), len(set(CATALOG)))
        rules = rule_catalog((ROOT / "docs/documentation-standard.md").read_text(encoding="utf-8"))
        self.assertEqual(len(rules), 16)
        self.assertIn("D-PLANNING", rules)

        row = {"name": DOCS, "packages": {"ids": [], "inventorySource": None, "projectReadmes": []}}
        base_contents = dict.fromkeys(DOCS_CHECKERS, "D-PLANNING")
        base_contents["README.md"] = "Root"
        for target in DOCS_CHECKERS:
            contents = {**base_contents, target: base_contents[target] + " D-BOGUS"}
            tree = GitTree.__new__(GitTree)
            tree.files = set(contents)
            tree.read = contents.__getitem__
            with self.subTest(target=target), patch("registry_sources.GitTree", return_value=tree):
                with self.assertRaisesRegex(ValueError, rf"{target.replace('.', r'\.')}.*D-BOGUS"):
                    check_source(ROOT, row, "a" * 40, [], rules)

    def test_rule_references_default_strictly_immutable_and_preview_checks_local_regular_files(self):
        rules = {"D-README", "D-PLANNING"}
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            outside = tmp_root / "outside.py"
            outside.write_text("D-PLANNING", encoding="utf-8")
            scripts_dir = tmp_root / "scripts"
            scripts_dir.mkdir()
            clean_local = scripts_dir / "docs_paired_check.py"
            clean_local.write_text("D-PLANNING", encoding="utf-8")

            # Missing from tree: default preview_root=None fails even though file exists locally.
            empty_tree = GitTree.__new__(GitTree)
            empty_tree.files = set()
            empty_tree.read = lambda p: (_ for _ in ()).throw(ValueError(f"missing source file {p}"))
            with self.assertRaisesRegex(ValueError, "missing source file"):
                check_rule_references(empty_tree, {"scripts/docs_paired_check.py"}, rules)

            # Preview mode reads the regular contained local file when uncommitted.
            check_rule_references(empty_tree, {"scripts/docs_paired_check.py"}, rules, preview_root=tmp_root)

            # A directory junction redirects resolve() without being a symlink.
            with patch.object(Path, "resolve", side_effect=[outside, tmp_root]):
                with self.assertRaisesRegex(ValueError, "unsafe preview path"):
                    check_rule_references(empty_tree, {"scripts/docs_paired_check.py"}, rules, preview_root=tmp_root)

            # Preview mode ALSO catches local edits even when tree already has a clean committed copy.
            committed_tree = GitTree.__new__(GitTree)
            committed_tree.files = {"scripts/docs_paired_check.py"}
            committed_tree.read = {"scripts/docs_paired_check.py": "D-PLANNING"}.__getitem__
            clean_local.write_text("D-PLANNING D-BOGUS", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"scripts/docs_paired_check\.py.*D-BOGUS"):
                check_rule_references(committed_tree, {"scripts/docs_paired_check.py"}, rules, preview_root=tmp_root)

            # A local correction takes precedence over an invalid committed copy.
            committed_tree.read = {"scripts/docs_paired_check.py": "D-BOGUS"}.__getitem__
            clean_local.write_text("D-PLANNING", encoding="utf-8")
            check_rule_references(committed_tree, committed_tree.files, rules, preview_root=tmp_root)
            with self.assertRaisesRegex(ValueError, "D-BOGUS"):
                check_rule_references(committed_tree, committed_tree.files, rules)

            committed_tree.read = {"scripts/docs_paired_check.py": "D-README"}.__getitem__
            clean_local.unlink()
            check_rule_references(committed_tree, committed_tree.files, rules, preview_root=tmp_root)
            clean_local.symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "symlink"):
                check_rule_references(committed_tree, committed_tree.files, rules, preview_root=tmp_root)

            # Symlinked file or symlinked parent directory is rejected in preview mode.
            sym_file = scripts_dir / "sym.py"
            sym_file.symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "missing source file"):
                check_rule_references(empty_tree, {"scripts/sym.py"}, rules, preview_root=tmp_root)

            real_dir = tmp_root / "real_scripts"
            real_dir.mkdir()
            (real_dir / "linked.py").write_text("D-PLANNING", encoding="utf-8")
            (tmp_root / "linked_dir").symlink_to(real_dir)
            with self.assertRaisesRegex(ValueError, "missing source file"):
                check_rule_references(empty_tree, {"linked_dir/linked.py"}, rules, preview_root=tmp_root)

    @patch("validate_registry.preview_inputs", return_value=[])
    def test_check_catalog_disables_preview_root_fallback_for_check_source(self, _preview):
        registry, ledger = self.catalog_fixture(approved=True)
        with patch("validate_registry.check_source") as check, patch("validate_registry.ledger_rows", return_value=ledger):
            audit(registry, ROOT, check_sources=True, check_catalog=True)
            self.assertTrue(all(call.kwargs.get("preview_root") is None for call in check.call_args_list))
            check.reset_mock()
            audit(registry, ROOT, check_sources=True, check_catalog=False)
            self.assertTrue(all(call.kwargs.get("preview_root") == ROOT for call in check.call_args_list))
