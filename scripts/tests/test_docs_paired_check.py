import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docs_paired_check import (
    Finding,
    TreeResolver,
    extract_links,
    heading_slugs,
    load_repo_config,
    main,
    run_paired_check,
    should_fail,
    slugify_heading,
)
from registry_sources import DOCS, GitTree
from validate_registry import ROOT


def make_tree(files: dict[str, str]) -> GitTree:
    tree = GitTree.__new__(GitTree)
    tree.files = set(files)
    tree.read = files.__getitem__
    return tree


def make_row(
    name: str,
    *,
    description: str = "Sample module description.",
    description_status: str = "confirmed",
    quickstarts: list[str] | None = None,
    package_ids: list[str] | None = None,
    project_readmes: list[str] | None = None,
    workflow: str | None = "ci.yml",
    sonar_key: str | None = None,
    ci_owner_target: str = "caller",
) -> dict[str, object]:
    ids = list(package_ids or [])
    return {
        "name": name,
        "checkout": "self" if name == DOCS else "direct",
        "category": "technical",
        "categoryStatus": "confirmed",
        "description": description,
        "descriptionStatus": description_status,
        "quickstarts": list(quickstarts or []),
        "packages": {
            "ids": ids,
            "count": len(ids),
            "primary": ids[0] if ids else None,
            "inventorySource": "src" if ids else None,
            "projectReadmes": list(project_readmes or []),
        },
        "appHost": None,
        "development": None,
        "operations": None,
        "devContainer": None,
        "ciOwnerTarget": ci_owner_target,
        "badges": {
            "workflow": workflow,
            "licenseFile": "LICENSE",
            "sonarKey": sonar_key,
        },
    }


def init_temp_git_repo(root: Path, files: dict[str, str]) -> str:
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "test@hexalith.invalid"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
    for rel, content in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=root, check=True)
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True
    ).stdout.strip()


class DocsPairedCheckTests(unittest.TestCase):
    def test_r12_jsonl_schema_modes_and_report_level_never_fail(self):
        repo = "Hexalith.Sample"
        sha = "a" * 40
        registry = {"schemaVersion": 1, "modules": [make_row(repo)]}

        # Case 1: Only report-level findings (on an unlinked docs/ page) -> fail mode still exits 0.
        report_only_tree = make_tree({
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "Hello.\n"
            ),
            "docs/unlinked.md": "# Notes\n\nSee Story 1.2 in _bmad-output/notes.md.\n",
            ".github/workflows/ci.yml": "name: CI\n",
        })
        findings, suppressed, modes = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: sha}, trees={repo: report_only_tree}
        )
        self.assertGreater(len(findings), 0)
        self.assertTrue(all(f.level == "report" and not f.checked_page for f in findings))
        self.assertEqual(suppressed, 0)
        self.assertFalse(should_fail(findings, "fail", modes))
        self.assertFalse(should_fail(findings, "warn", modes))

        # Case 2: Both fail-level (checked page) and report-level findings -> warn=0, fail=1.
        mixed_tree = make_tree({
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "See Epic 2 for details.\n"
            ),
            "docs/unlinked.md": "# Notes\n\nSee Story 1.2.\n",
            ".github/workflows/ci.yml": "name: CI\n",
        })
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            reg_path = tmp_path / "registry.json"
            reg_path.write_text(json.dumps(registry), encoding="utf-8")
            summary_path = tmp_path / "summary.md"
            with patch("docs_paired_check.run_paired_check") as runner:
                mixed_findings, mixed_suppressed, mixed_modes = run_paired_check(
                    ROOT, registry, repos=[repo], mode="warn", pins={repo: sha}, trees={repo: mixed_tree}
                )
                runner.return_value = (mixed_findings, mixed_suppressed, mixed_modes)
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc_warn = main(["--registry", str(reg_path), "--repo", repo, "--mode", "warn",
                                    "--summary", str(summary_path)])
                self.assertEqual(rc_warn, 0)
                lines = buf.getvalue().splitlines()
                jsonl_records = [json.loads(line) for line in lines[:-1]]
                self.assertGreaterEqual(len(jsonl_records), 2)
                for record in jsonl_records:
                    self.assertEqual(set(record.keys()), {"repository", "file", "line", "rule", "level", "hint"})
                    self.assertGreaterEqual(record["line"], 1)
                    self.assertIn(record["level"], ("report", "fail"))
                    self.assertTrue(record["hint"].endswith("."))
                self.assertIn("0 suppressed", lines[-1])
                self.assertIn("Docs paired check (warn):", summary_path.read_text(encoding="utf-8"))

                buf_fail = io.StringIO()
                with redirect_stdout(buf_fail):
                    rc_fail = main(["--registry", str(reg_path), "--repo", repo, "--mode", "fail"])
                self.assertEqual(rc_fail, 1)

    def test_r14_suppression_rules_exact_sha_only_and_badge_never_suppressed(self):
        repo = "Hexalith.Sample"
        pinned_sha = "3d3c42e5aac5ba805825da76410c181273ba90b1"
        other_sha = "acefd8f54695ad722e0a339881a90906c9dc173d"
        registry = {"schemaVersion": 1, "modules": [make_row(repo, workflow="ci.yml")]}
        config = {
            "mode": "fail",
            "profile": "module",
            "suppressions": [
                {
                    "file": "README.md",
                    "rule": "D-PLANNING",
                    "match": pinned_sha,
                    "reason": "Pinned actions/checkout v7.0.1 commit SHA",
                },
                {
                    "file": "README.md",
                    "rule": "D-PLANNING",
                    "match": "Epic 2",
                    "reason": "Non-SHA suppression must be rejected",
                },
                {
                    "file": "README.md",
                    "rule": "D-BADGE",
                    "match": "missing.yml",
                    "reason": "Badge suppression must never be permitted",
                },
            ],
        }
        tree = make_tree({
            ".github/hexalith-docs.json": json.dumps(config),
            ".github/workflows/ci.yml": "name: CI\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "![CI](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/missing.yml/badge.svg)\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                f"Uses actions/checkout@{pinned_sha} and mentions {other_sha} and Epic 2.\n"
            ),
        })
        findings, suppressed, modes = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "b" * 40}, trees={repo: tree}
        )
        # Exactly one finding suppressed (the valid 40-char SHA).
        self.assertEqual(suppressed, 1)
        rules = [f.rule for f in findings]
        # Two invalid suppressions -> two D-ENFORCEMENT findings.
        self.assertEqual(rules.count("D-ENFORCEMENT"), 2)
        # D-BADGE finding remains visible and unsuppressed.
        self.assertIn("D-BADGE", rules)
        # Unsuppressed Epic 2 and other_sha D-PLANNING findings remain visible.
        planning_matches = [f.match_text for f in findings if f.rule == "D-PLANNING"]
        self.assertNotIn(pinned_sha, planning_matches)
        self.assertIn(other_sha, planning_matches)
        self.assertIn("Epic 2", planning_matches)
        self.assertTrue(should_fail(findings, "fail", modes))

    def test_r14_valid_only_suppression_clears_finding_and_passes_fail_mode(self):
        repo = "Hexalith.Sample"
        pinned_sha = "3d3c42e5aac5ba805825da76410c181273ba90b1"
        registry = {"schemaVersion": 1, "modules": [make_row(repo)]}
        tree = make_tree({
            ".github/hexalith-docs.json": json.dumps({
                "mode": "fail",
                "profile": "module",
                "suppressions": [{
                    "file": "README.md",
                    "rule": "D-PLANNING",
                    "match": pinned_sha,
                    "reason": "Pinned action commit SHA",
                }],
            }),
            ".github/workflows/ci.yml": "name: CI\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                f"Pin action commit `{pinned_sha}`.\n"
            ),
        })
        findings, suppressed, modes = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "b" * 40}, trees={repo: tree}
        )
        self.assertEqual(findings, [])
        self.assertEqual(suppressed, 1)
        self.assertFalse(should_fail(findings, "fail", modes))

    def test_r13_offline_cross_repo_links_and_heading_slugs(self):
        repo_a = "Hexalith.Alpha"
        repo_b = "Hexalith.Beta"
        registry = {"schemaVersion": 1, "modules": [make_row(repo_a), make_row(repo_b)]}
        tree_b = make_tree({
            "README.md": (
                "# Hexalith.Beta\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "## Setup & Run\n\n"
                "### Step One\n\n"
                "### Step One\n"
            ),
            "docs/guide.md": "# Guide\n\n## Caf\u00e9 Options\n\nLine 4.\n",
        })
        tree_a = make_tree({
            "README.md": (
                "# Hexalith.Alpha\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                # Valid blob + slug with punctuation & duplicate heading slug
                f"[Setup](https://github.com/Hexalith/{repo_b}/blob/main/README.md#setup--run)\n"
                f"[Dup](https://github.com/Hexalith/{repo_b}/blob/main/README.md#step-one-1)\n"
                # Valid Unicode slug + tree + raw
                f"[Guide](https://github.com/Hexalith/{repo_b}/blob/main/docs/guide.md#caf\u00e9-options)\n"
                f"[Dir](https://github.com/Hexalith/{repo_b}/tree/main/docs)\n"
                f"[Raw](https://raw.githubusercontent.com/Hexalith/{repo_b}/main/docs/guide.md)\n"
                # Invalid: non-main ref
                f"[OldRef](https://github.com/Hexalith/{repo_b}/blob/develop/README.md)\n"
                # Invalid: missing file
                f"[MissingFile](https://github.com/Hexalith/{repo_b}/blob/main/docs/nope.md)\n"
                # Invalid: missing heading slug
                f"[BadSlug](https://github.com/Hexalith/{repo_b}/blob/main/docs/guide.md#nonexistent)\n"
                # Invalid: unpinned repo
                "[Unknown](https://github.com/Hexalith/Hexalith.Unpinned/blob/main/README.md)\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT,
            registry,
            repos=[repo_a],
            mode="fail",
            pins={repo_a: "a" * 40, repo_b: "b" * 40},
            trees={repo_a: tree_a, repo_b: tree_b},
        )
        link_findings = [f for f in findings if f.rule == "D-LINK"]
        self.assertEqual(len(link_findings), 4)
        self.assertTrue(all(f.level == "fail" for f in link_findings))
        hints = " ".join(f.hint for f in link_findings)
        self.assertIn("main branch", hints)
        self.assertIn("broken target path", hints)
        self.assertIn("heading slug", hints)
        self.assertIn("pinned Hexalith", hints)

    def test_decision3_org_repo_optional_when_unused_and_enforced_when_linked(self):
        repo = "Hexalith.Sample"
        registry = {"schemaVersion": 1, "modules": [make_row(repo)]}

        # Unused -> passes cleanly without org-repo pin.
        clean_tree = make_tree({
            "README.md": "# Hexalith.Sample\n\nSample module description.\n\n## Quickstart\n\n### Start here\n",
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: clean_tree}
        )
        self.assertEqual(findings, [])

        # Linked without org-repo pin -> emits blocking D-LINK.
        org_linked_tree = make_tree({
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "[Security](https://github.com/Hexalith/.github/blob/main/SECURITY.md#reporting)\n"
            ),
        })
        findings, _, modes = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: org_linked_tree}
        )
        self.assertEqual([f.rule for f in findings], ["D-LINK"])
        self.assertTrue(should_fail(findings, "fail", modes))

        # Linked WITH valid pinned local Hexalith/.github Git repo -> resolves offline and passes!
        with tempfile.TemporaryDirectory() as tmp:
            org_path = Path(tmp) / "org-github"
            org_sha = init_temp_git_repo(org_path, {"SECURITY.md": "# Security\n\n## Reporting\n\nEmail us.\n"})
            findings, _, _ = run_paired_check(
                ROOT,
                registry,
                repos=[repo],
                mode="fail",
                org_repo_sha=org_sha,
                org_repo_path=org_path,
                pins={repo: "a" * 40},
                trees={repo: org_linked_tree},
            )
            self.assertEqual(findings, [])

    def test_heading_slug_generation_rules(self):
        md = (
            "# `Code` & **Bold** Heading!\n"
            "## Repeated\n"
            "## Repeated\n"
            "## Repeated\n"
            "```md\n"
            "# Not A Heading\n"
            "```\n"
        )
        slugs = heading_slugs(md)
        self.assertIn("code--bold-heading", slugs)
        self.assertIn("repeated", slugs)
        self.assertIn("repeated-1", slugs)
        self.assertIn("repeated-2", slugs)
        self.assertNotIn("not-a-heading", slugs)
        self.assertEqual(slugify_heading("Protection verification at 18:38 UTC"), "protection-verification-at-1838-utc")

    def test_extract_links_handles_linked_badges_and_angle_bracket_destinations(self):
        md = (
            "[![CI](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg)]"
            "(https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml)\n"
            "[Docs](<https://docs.dapr.io/>) and <https://learn.microsoft.com/>\n"
        )
        links = list(extract_links(md))
        self.assertEqual(
            links,
            [
                (1, "https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg", True),
                (1, "https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml", False),
                (2, "https://docs.dapr.io/", False),
                (2, "https://learn.microsoft.com/", False),
            ],
        )

    def test_extract_links_handles_parentheses_and_bare_urls(self):
        md = (
            "[Actor](https://en.wikipedia.org/wiki/Actor_model_(computer_science)) "
            "and [Angle](<docs/guide_(1).md>) "
            "and [Titled](https://docs.dapr.io/ \"Dapr (docs)\")\n"
            "[![Badge](https://img.shields.io/badge/a_(b)-blue.svg)](https://example.org/path_(1))\n"
            "See https://docs.dapr.io/concepts/, (https://en.wikipedia.org/wiki/Actor_model_(computer_science)).\n"
            "Ignore `https://ignored.example/code` and <svg xmlns=\"http://www.w3.org/2000/svg\"></svg>.\n"
        )
        links = list(extract_links(md))
        self.assertEqual(
            links,
            [
                (1, "https://en.wikipedia.org/wiki/Actor_model_(computer_science)", False),
                (1, "docs/guide_(1).md", False),
                (1, "https://docs.dapr.io/", False),
                (2, "https://img.shields.io/badge/a_(b)-blue.svg", True),
                (2, "https://example.org/path_(1)", False),
                (3, "https://docs.dapr.io/concepts/", False),
                (3, "https://en.wikipedia.org/wiki/Actor_model_(computer_science)", False),
            ],
        )

    def test_fully_qualified_main_refs_and_bare_cross_repo_links(self):
        repo_a = "Hexalith.Alpha"
        repo_b = "Hexalith.Beta"
        registry = {"schemaVersion": 1, "modules": [make_row(repo_a), make_row(repo_b)]}
        tree_b = make_tree({
            "README.md": "# Hexalith.Beta\n\nSample module description.\n\n## Quickstart\n\n### Start here\n",
            "docs/guide_(1).md": "# Guide\n",
        })
        tree_a = make_tree({
            "README.md": (
                "# Hexalith.Alpha\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                f"[Blob](https://github.com/Hexalith/{repo_b}/blob/refs/heads/main/docs/guide_(1).md)\n"
                f"[Tree](https://github.com/Hexalith/{repo_b}/tree/refs/heads/main/docs)\n"
                f"[Raw](https://github.com/Hexalith/{repo_b}/raw/refs/heads/main/README.md)\n"
                f"See https://github.com/Hexalith/{repo_b}/blob/main/README.md for info.\n"
                # Invalid: tag ref named main
                f"[Tag](https://github.com/Hexalith/{repo_b}/blob/refs/tags/main/README.md)\n"
                # Invalid: non-main heads ref
                f"[Dev](https://github.com/Hexalith/{repo_b}/blob/refs/heads/develop/README.md)\n"
                # Invalid: broken bare cross-repo file link
                f"Broken bare: https://github.com/Hexalith/{repo_b}/blob/main/docs/missing.md.\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT,
            registry,
            repos=[repo_a],
            mode="fail",
            pins={repo_a: "a" * 40, repo_b: "b" * 40},
            trees={repo_a: tree_a, repo_b: tree_b},
        )
        link_findings = [f for f in findings if f.rule == "D-LINK"]
        self.assertEqual(len(link_findings), 3)
        hints = [f.hint for f in link_findings]
        self.assertEqual(sum("main branch" in h for h in hints), 2)
        self.assertEqual(sum("broken target path" in h for h in hints), 1)

    def test_cicd_managed_repo_rejects_docs_json_and_validates_ci_json(self):
        repo = "Hexalith.Managed"
        pinned_sha = "3d3c42e5aac5ba805825da76410c181273ba90b1"
        registry = {"schemaVersion": 1, "modules": [make_row(repo, ci_owner_target="CiCd")]}

        # CiCd-managed repo with unauthorized .github/hexalith-docs.json cannot override mode or inject suppressions.
        override_tree = make_tree({
            ".github/hexalith-ci.json": json.dumps({"docs": "fail"}),
            ".github/hexalith-docs.json": json.dumps({
                "mode": "warn",
                "profile": "module",
                "suppressions": [{
                    "file": "README.md",
                    "rule": "D-PLANNING",
                    "match": pinned_sha,
                    "reason": "Unauthorized override",
                }],
            }),
            ".github/workflows/ci.yml": "name: CI\n",
            "README.md": (
                "# Hexalith.Managed\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                f"Uses `{pinned_sha}`.\n"
            ),
        })
        findings, suppressed, modes = run_paired_check(
            ROOT, registry, repos=[repo], mode="config", pins={repo: "a" * 40}, trees={repo: override_tree}
        )
        self.assertEqual(modes[repo], "fail")
        self.assertEqual(suppressed, 0)
        self.assertIn("D-ENFORCEMENT", [f.rule for f in findings])
        self.assertIn("D-PLANNING", [f.rule for f in findings])
        self.assertTrue(should_fail(findings, "config", modes))

        # Valid modes ("off", "warn", "fail") in .github/hexalith-ci.json pass without D-ENFORCEMENT.
        for valid_mode in ("off", "warn", "fail"):
            cfg_tree = make_tree({".github/hexalith-ci.json": json.dumps({"docs": valid_mode})})
            cfg = load_repo_config(cfg_tree, repo, ci_owner_target="CiCd")
            self.assertEqual(cfg.mode, valid_mode)
            self.assertEqual(cfg.findings, ())

        # Invalid JSON, non-object root, and invalid docs mode each emit D-ENFORCEMENT (fail).
        for bad_content in ("{not-json", "[]", json.dumps({"docs": "strict"}), json.dumps({"docs": {"mode": "bogus"}})):
            with self.subTest(bad_content=bad_content):
                bad_tree = make_tree({".github/hexalith-ci.json": bad_content})
                cfg = load_repo_config(bad_tree, repo, ci_owner_target="CiCd")
                self.assertEqual([f.rule for f in cfg.findings], ["D-ENFORCEMENT"])
                self.assertEqual(cfg.findings[0].level, "fail")

    def test_package_id_check_enforces_identifier_boundaries_against_prefix_siblings(self):
        repo = "Hexalith.Commons"
        registry = {
            "schemaVersion": 1,
            "modules": [make_row(repo, package_ids=["Hexalith.Commons", "Hexalith.Commons.Aspire"])],
        }
        # Only longer sibling appears -> shorter ID must still fail D-PACKAGE.
        prefix_only_tree = make_tree({
            "README.md": (
                "# Commons Library\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "| Package |\n| --- |\n| Hexalith.Commons.Aspire |\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: prefix_only_tree}
        )
        self.assertEqual([f.rule for f in findings], ["D-PACKAGE"])

        # Listing both distinct IDs passes D-PACKAGE.
        both_tree = make_tree({
            "README.md": (
                "# Commons Library\n\n"
                "Sample module description.\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "| Package |\n| --- |\n| `Hexalith.Commons` |\n| `Hexalith.Commons.Aspire` |\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: both_tree}
        )
        self.assertEqual(findings, [])

    def test_workflow_badge_rejects_nested_workflow_subdirectories(self):
        repo = "Hexalith.Sample"
        registry = {"schemaVersion": 1, "modules": [make_row(repo, workflow="ci.yml")]}
        nested_tree = make_tree({
            ".github/workflows/nested/ci.yml": "name: Nested\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "![CI](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg)\n\n"
                "## Quickstart\n\n"
                "### Start here\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: nested_tree}
        )
        self.assertEqual([f.rule for f in findings], ["D-BADGE"])


if __name__ == "__main__":
    unittest.main()
