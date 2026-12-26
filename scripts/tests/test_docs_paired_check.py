import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docs_paired_check import (
    Finding,
    TreeResolver,
    check_badges,
    check_links_in_file,
    check_prompts_and_run_it,
    check_registry_rules,
    checked_and_other_pages,
    check_vocabulary,
    extract_badges,
    extract_links,
    has_admitted_sonar_workflow,
    heading_slugs,
    load_repo_config,
    main,
    run_paired_check,
    should_fail,
    slugify_heading,
    workflow_runs_on_default_branch_push,
    write_summary,
)
from registry_sources import DOCS, GitTree, source_pins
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

    def test_r6_badge_limit_disallowed_types_html_badges_and_diagram_exclusion(self):
        repo = "Hexalith.Sample"
        registry = {
            "schemaVersion": 1,
            "modules": [make_row(repo, package_ids=["Hexalith.Sample"], workflow="ci.yml", sonar_key=f"Hexalith_{repo}")],
        }
        sonar_ci = (
            "name: CI\n"
            "on:\n"
            "  push:\n"
            "    branches: [main]\n"
            "jobs:\n"
            "  build:\n"
            "    steps:\n"
            "      - uses: SonarSource/sonarcloud-github-action@v3\n"
        )
        # Exactly 5 valid badges + 2 non-badge diagram images -> 0 findings!
        five_valid_tree = make_tree({
            "LICENSE": "MIT\n",
            ".github/workflows/ci.yml": sonar_ci,
            "docs/assets/demo.gif": "gif",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "![Demo](docs/assets/demo.gif)\n"
                "![Architecture](https://raw.githubusercontent.com/Hexalith/Hexalith.Sample/main/docs/assets/demo.gif)\n"
                "[![CI](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg?branch=main)]"
                "(https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml)\n"
                "[![License](https://img.shields.io/github/license/Hexalith/Hexalith.Sample)]"
                "(https://github.com/Hexalith/Hexalith.Sample/blob/main/LICENSE)\n"
                "[![NuGet](https://img.shields.io/nuget/v/Hexalith.Sample.svg)]"
                "(https://www.nuget.org/packages/Hexalith.Sample)\n"
                f"[![QG](https://sonarcloud.io/api/project_badges/measure?project=Hexalith_{repo}&metric=alert_status)]"
                f"(https://sonarcloud.io/summary/new_code?id=Hexalith_{repo})\n"
                f'<a href="https://sonarcloud.io/summary/new_code?id=Hexalith_{repo}">'
                f'<img src="https://sonarcloud.io/api/project_badges/measure?project=Hexalith_{repo}&metric=coverage" alt="Coverage"></a>\n\n'
                "## Quickstart\n\n"
                "### Start here\n\n"
                "Uses `Hexalith.Sample`.\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: five_valid_tree}
        )
        self.assertEqual(findings, [])

        # 6+ badges and disallowed badge hosts/types (Coverity, Codacy, Discord, stars, tag).
        over_and_disallowed_tree = make_tree({
            "LICENSE": "MIT\n",
            ".github/workflows/ci.yml": sonar_ci,
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "![Coverity](https://scan.coverity.com/projects/1/badge.svg)\n"
                "![Codacy](https://app.codacy.com/project/badge/Grade/abc)\n"
                "![Discord](https://img.shields.io/discord/12345)\n"
                "![Stars](https://img.shields.io/github/stars/Hexalith/Hexalith.Sample)\n"
                "![Tag](https://img.shields.io/github/v/tag/Hexalith/Hexalith.Sample)\n"
                '<img src="https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg" alt="CI">\n\n'
                "## Quickstart\n\n"
                "### Start here\n\n"
                "Uses `Hexalith.Sample`.\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: over_and_disallowed_tree}
        )
        badge_findings = [f for f in findings if f.rule == "D-BADGE"]
        # Five disallowed badges, one over the limit and one missing a link.
        self.assertEqual(len(badge_findings), 7)
        self.assertTrue(all(f.level == "fail" for f in badge_findings))
        self.assertTrue(any("at most five" in f.hint for f in badge_findings))

    def test_r7_workflow_triggers_shields_ci_nuget_and_license_traceability(self):
        # Unit-test YAML default-branch push detector directly.
        self.assertTrue(workflow_runs_on_default_branch_push("on: push\n"))
        self.assertTrue(workflow_runs_on_default_branch_push("on: [push, pull_request]\n"))
        self.assertTrue(workflow_runs_on_default_branch_push("on:\n  push:\n    branches: [main]\n"))
        self.assertTrue(workflow_runs_on_default_branch_push("on:\n  push:\n    branches:\n      - main\n      - next\n"))
        self.assertTrue(workflow_runs_on_default_branch_push("on:\n  push:\n    branches-ignore: [develop]\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on:\n  pull_request:\n    branches: [main]\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on:\n  push:\n    branches: [develop]\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on:\n  push:\n    branches-ignore: [main]\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on:\n  push:\n    tags: ['v*']\n"))

        repo = "Hexalith.Sample"
        # CiCd-managed repo: shields.io workflow badge passes for ci.yml on main push; fails for non-ci.yml or PR-only.
        registry = {
            "schemaVersion": 1,
            "modules": [make_row(repo, package_ids=["Hexalith.Sample"], workflow="ci.yml", ci_owner_target="CiCd")],
        }
        good_tree = make_tree({
            "LICENSE": "MIT\n",
            ".github/workflows/ci.yml": "name: CI\non:\n  push:\n    branches: [main]\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "[![CI](https://img.shields.io/github/actions/workflow/status/Hexalith/Hexalith.Sample/ci.yml?branch=main)]"
                "(https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml)\n"
                "[![NuGet](https://img.shields.io/nuget/v/Hexalith.Sample)]"
                "(https://www.nuget.org/packages/Hexalith.Sample)\n"
                "[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/Hexalith/Hexalith.Sample/blob/main/LICENSE)\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "Uses `Hexalith.Sample`.\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: good_tree}
        )
        self.assertEqual(findings, [])

        # Failing cases: PR-only workflow, vpre NuGet, mismatched NuGet link, wrong-repo license link.
        bad_tree = make_tree({
            "LICENSE": "MIT\n",
            ".github/workflows/ci.yml": "name: CI\non:\n  pull_request:\n    branches: [main]\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "![CI](https://img.shields.io/github/actions/workflow/status/Hexalith/Hexalith.Sample/ci.yml?branch=main)\n"
                "![Pre](https://img.shields.io/nuget/vpre/Hexalith.Sample)\n"
                "[![WrongLink](https://img.shields.io/nuget/v/Hexalith.Sample)](https://www.nuget.org/packages/Other.Pkg)\n"
                "[![BadLic](https://img.shields.io/github/license/Hexalith/Hexalith.Sample)]"
                "(https://github.com/Hexalith/OtherRepo/blob/main/LICENSE)\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "Uses `Hexalith.Sample`.\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: bad_tree}
        )
        badge_findings = [f for f in findings if f.rule == "D-BADGE"]
        self.assertEqual(len(badge_findings), 4)
        hints = " ".join(f.hint for f in badge_findings)
        self.assertIn("default-branch push", hints)
        self.assertIn("stable NuGet", hints)
        self.assertIn("matching package page", hints)
        self.assertIn("configured license file", hints)

    def test_r8_sonar_requires_allowed_metric_matching_key_and_admitted_workflow(self):
        repo = "Hexalith.Sample"
        sonar_key = f"Hexalith_{repo}"
        registry = {"schemaVersion": 1, "modules": [make_row(repo, sonar_key=sonar_key)]}

        # Legacy sonarKey is set, metric is alert_status, but NO workflow runs Sonar (commented out doesn't count!).
        no_sonar_wf_tree = make_tree({
            ".github/workflows/ci.yml": "name: CI\non:\n  push:\n    branches: [main]\n# uses: sonarsource/sonarcloud-github-action\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                f"![QG](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=alert_status)\n"
                f"![Sec](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=security_rating)\n\n"
                "## Quickstart\n\n"
                "### Start here\n"
            ),
        })
        self.assertFalse(has_admitted_sonar_workflow(no_sonar_wf_tree))
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: no_sonar_wf_tree}
        )
        badge_findings = [f for f in findings if f.rule == "D-BADGE"]
        self.assertEqual(len(badge_findings), 2)
        hints = " ".join(f.hint for f in badge_findings)
        self.assertIn("admitted SonarQube Cloud analysis", hints)
        self.assertIn("alert_status", hints)

        # With admitted sonar-scanner workflow, alert_status and coverage pass!
        admitted_tree = make_tree({
            ".github/workflows/ci.yml": "name: CI\non:\n  push:\n    branches: [main]\njobs:\n  s:\n    steps:\n      - run: dotnet sonarscanner begin\n",
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                f"[![QG](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=alert_status)]"
                f"(https://sonarcloud.io/summary/new_code?id={sonar_key})\n"
                f"[![Cov](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=coverage)]"
                f"(https://sonarcloud.io/summary/new_code?id={sonar_key})\n\n"
                "## Quickstart\n\n"
                "### Start here\n"
            ),
        })
        self.assertTrue(has_admitted_sonar_workflow(admitted_tree))
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: admitted_tree}
        )
        self.assertEqual(findings, [])

    def test_r18_domain_module_vocabulary_mapping_and_report_level(self):
        # Unmapped 'domain module' -> D-IDENTITY report.
        unmapped = "# Module\n\nThis domain module handles orders.\n"
        findings = check_vocabulary("Hexalith.Sample", "README.md", unmapped, checked_page=True)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].rule, "D-IDENTITY")
        self.assertEqual(findings[0].level, "report")
        self.assertFalse(should_fail(findings, "fail"))

        # Paired with 'business module' mapping -> 0 findings!
        mapped = (
            "# Overview\n\n"
            "Public documentation uses 'business module' for what internal guides call a 'domain module'.\n"
        )
        self.assertEqual(check_vocabulary("Hexalith.Docs", "docs/overview.md", mapped, checked_page=True), [])

    def test_r19_nfr9_quickstart_prompts_and_run_it_rules(self):
        # Valid prompt (<=10 lines, prefix, confinement cue, safe secret cue) -> 0 findings.
        valid_md = (
            "# Sample\n\n"
            "## Quickstart\n\n"
            "### Run it\n\n"
            "```sh\n"
            "dotnet tool run hexalith-module -- run --manifest module/hexalith.module-manifest.v2.json\n"
            "```\n\n"
            "```text\n"
            "You are running a Hexalith quickstart.\n"
            "Keep changes inside the container.\n"
            "Wait for me to enter credentials in a hidden prompt and never print them.\n"
            "Run dotnet tool run hexalith-module -- run --manifest module/hexalith.module-manifest.v2.json.\n"
            "Report whether it matched or stop at the first failed step.\n"
            "```\n"
        )
        self.assertEqual(check_prompts_and_run_it("Hexalith.Tenants", "README.md", valid_md, checked_page=True), [])

        # Platform is allowed to run aspire run.
        platform_md = (
            "# Platform\n\n"
            "## Quickstart\n\n"
            "### Run it\n\n"
            "```text\n"
            "You are running a Hexalith quickstart.\n"
            "Open the dev container and keep changes inside it.\n"
            "Run aspire run from the AppHost directory.\n"
            "```\n"
        )
        self.assertEqual(check_prompts_and_run_it("Hexalith.Platform", "README.md", platform_md, checked_page=True), [])

        # Non-Platform violations: >10 lines, missing prefix, aspire run, missing confinement, unsafe secret handling.
        bad_md = (
            "# Module\n\n"
            "## Quickstart\n\n"
            "### Run it\n\n"
            "Paste this prompt into your agent:\n\n"
            "```text\n"
            "Please set up the module for me.\n"
            "Run aspire run locally.\n"
            "Ask for the API key in chat.\n"
            "Line 4\n"
            "Line 5\n"
            "Line 6\n"
            "Line 7\n"
            "Line 8\n"
            "Line 9\n"
            "Line 10\n"
            "Line 11\n"
            "```\n"
        )
        findings = check_prompts_and_run_it("Hexalith.Tenants", "README.md", bad_md, checked_page=True)
        rules_levels = {(f.rule, f.level) for f in findings}
        self.assertIn(("D-QUICKSTART", "fail"), rules_levels)
        self.assertIn(("D-PROMPT", "fail"), rules_levels)
        self.assertIn(("D-PROMPT", "report"), rules_levels)
        hints = " ".join(f.hint for f in findings)
        self.assertIn("You are running a Hexalith quickstart.", hints)
        self.assertIn("at most 10 lines", hints)
        self.assertIn("aspire run", hints)
        self.assertIn("confinement", hints)
        self.assertIn("hidden prompt", hints)

    def test_prompt_prose_resets_across_fences_and_negated_secret_instructions_pass(self):
        # Prose mentioning 'prompt' before a csharp fence must not leak onto the following output text fence.
        md = (
            "# Sample\n\n"
            "## Quickstart\n\n"
            "### Use the package\n\n"
            "Run the sample below (or use the prompt after the expected output):\n\n"
            "```csharp\n"
            "Console.WriteLine(\"Hello\");\n"
            "```\n\n"
            "```text\n"
            "Hello\n"
            "```\n\n"
            "```text\n"
            "You are running a Hexalith quickstart.\n"
            "Keep changes inside the container.\n"
            "Do not paste secrets into chat. Never enter credentials in chat.\n"
            "Use a hidden prompt or .env.local file instead.\n"
            "```\n"
        )
        self.assertEqual(check_prompts_and_run_it("Hexalith.Sample", "README.md", md, checked_page=True), [])

    def test_yaml_zero_offset_sequences_and_inline_flow_push_mappings(self):
        self.assertTrue(workflow_runs_on_default_branch_push("on:\n- push\n- pull_request\njobs:\n  build:\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on:\n- pull_request\njobs:\n  build:\n"))
        self.assertTrue(workflow_runs_on_default_branch_push("on:\n  push:\n    branches:\n    - main\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on:\n  push:\n    branches:\n    - develop\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on: { push: { branches: [develop] } }\n"))
        self.assertTrue(workflow_runs_on_default_branch_push("on: { push: { branches: [main] } }\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on: { push: { branches-ignore: [main] } }\n"))
        self.assertFalse(workflow_runs_on_default_branch_push("on: { push: { tags: ['v*'] } }\n"))

    def test_html_entity_unescaping_ci_and_sonar_link_checks_and_reference_badges(self):
        repo = "Hexalith.Sample"
        sonar_key = f"Hexalith_{repo}"
        registry = {
            "schemaVersion": 1,
            "modules": [make_row(repo, workflow="ci.yml", sonar_key=sonar_key)],
        }
        sonar_ci = (
            "name: CI\n"
            "on:\n"
            "  push:\n"
            "    branches: [main]\n"
            "jobs:\n"
            "  build:\n"
            "    steps:\n"
            "      - uses: SonarSource/sonarcloud-github-action@v3\n"
        )

        # Valid HTML-escaped &amp; badge attributes + valid reference-style CI & Sonar badges -> 0 findings!
        valid_tree = make_tree({
            ".github/workflows/ci.yml": sonar_ci,
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                '<a href="https://github.com/Hexalith/Hexalith.Sample/actions">'
                '<img src="https://img.shields.io/github/actions/workflow/status/Hexalith/Hexalith.Sample/ci.yml?branch=main&amp;label=CI" alt="CI &amp; Build"></a>\n'
                f'<a href="https://sonarcloud.io/summary/new_code?id={sonar_key}&amp;branch=main">'
                f'<img src="https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&amp;metric=coverage" alt="Coverage"></a>\n'
                "[![CI][ci-badge]][ci-url]\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "[ci-badge]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg?branch=main\n"
                "[ci-url]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml\n"
            ),
        })
        badges = extract_badges(valid_tree.read("README.md"))
        self.assertEqual(len(badges), 3)
        self.assertEqual(badges[0].alt, "CI & Build")
        self.assertIn("&label=CI", badges[0].image_url)
        self.assertIn("&metric=coverage", badges[1].image_url)
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: valid_tree}
        )
        self.assertEqual(findings, [])

        # Invalid CI link, Sonar non-sonarcloud link, Sonar missing id=, and disallowed reference badge -> 4 D-BADGE fails!
        bad_tree = make_tree({
            ".github/workflows/ci.yml": sonar_ci,
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "[![CI][ci-badge]][bad-ci-url]\n"
                f"[![QG](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=alert_status)](https://example.com/sonar)\n"
                f"[![Cov](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=coverage)](https://sonarcloud.io/summary/new_code)\n"
                "![Discord][disc-badge]\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "[ci-badge]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg\n"
                "[bad-ci-url]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/other.yml\n"
                "[disc-badge]: https://img.shields.io/discord/12345\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: bad_tree}
        )
        badge_findings = [f for f in findings if f.rule == "D-BADGE"]
        self.assertEqual(len(badge_findings), 4)
        hints = " ".join(f.hint for f in badge_findings)
        self.assertIn("GitHub Actions workflow page", hints)
        self.assertIn("https://sonarcloud.io", hints)
        self.assertIn("disallowed badge", hints)

    def test_multiline_yaml_flow_filters_and_branch_globs(self):
        # Multiline flow mappings for on: and push:
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on: {\n"
            "  push: {\n"
            "    branches: [develop]\n"
            "  }\n"
            "}\n"
        ))
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on: {\n"
            "  push: {\n"
            "    branches: [\n"
            "      develop,\n"
            "      main\n"
            "    ]\n"
            "  }\n"
            "}\n"
        ))
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on: [\n"
            "  pull_request,\n"
            "  push\n"
            "]\n"
        ))
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on:\n"
            "  push: {\n"
            "    branches: [develop]\n"
            "  }\n"
        ))
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on:\n"
            "  push: {\n"
            "    branches-ignore: [main]\n"
            "  }\n"
        ))
        # Multiline flow sequences for branches:
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on:\n"
            "  push:\n"
            "    branches: [\n"
            "      develop,\n"
            "      main\n"
            "    ]\n"
        ))
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on:\n"
            "  push:\n"
            "    branches: [\n"
            "      develop,\n"
            "      release\n"
            "    ]\n"
        ))
        # Branch glob patterns and negative-only branch lists
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches: [main*]\n"
        ))
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches: [m*]\n"
        ))
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches-ignore: [m*]\n"
        ))
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches: ['!develop']\n"
        ))
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches: ['!main*']\n"
        ))
        self.assertFalse(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches: ['*', '!main']\n"
        ))
        self.assertTrue(workflow_runs_on_default_branch_push(
            "on:\n  push:\n    branches: ['!main', '*']\n"
        ))

    def test_nuget_badge_case_insensitive_and_shortcut_badge_links(self):
        repo = "Hexalith.Sample"
        registry = {
            "schemaVersion": 1,
            "modules": [make_row(repo, workflow="ci.yml", package_ids=["Hexalith.Sample"])],
        }
        ci_yaml = "name: CI\non:\n  push:\n    branches: [main]\n"

        # Case-insensitive NuGet badge ID + valid shortcut/collapsed CI badges -> 0 findings.
        valid_tree = make_tree({
            ".github/workflows/ci.yml": ci_yaml,
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "[![NuGet](https://img.shields.io/nuget/v/hexalith.sample)](https://www.nuget.org/packages/HEXALITH.SAMPLE)\n"
                "[![CI](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg)]\n"
                "[![CI2](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg)][]\n"
                "[![CI3][ci-img]]\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "[CI]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml\n"
                "[CI2]: https://github.com/Hexalith/Hexalith.Sample/actions\n"
                "[CI3]: https://github.com/Hexalith/Hexalith.Sample/actions\n"
                "[ci-img]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg\n"
            ),
        })
        badges = extract_badges(valid_tree.read("README.md"))
        self.assertEqual(len(badges), 4)
        self.assertTrue(all(b.link_url is not None for b in badges))
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: valid_tree}
        )
        self.assertEqual(findings, [])

        # Wrong destinations on shortcut and collapsed badges MUST trigger D-BADGE failures.
        bad_tree = make_tree({
            ".github/workflows/ci.yml": ci_yaml,
            "README.md": (
                "# Hexalith.Sample\n\n"
                "Sample module description.\n\n"
                "[![CI](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg)]\n"
                "[![CI2](https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg)][]\n"
                "[![CI3][ci-img]]\n\n"
                "## Quickstart\n\n"
                "### Start here\n\n"
                "[CI]: https://example.com/wrong1\n"
                "[CI2]: https://example.com/wrong2\n"
                "[CI3]: https://example.com/wrong3\n"
                "[ci-img]: https://github.com/Hexalith/Hexalith.Sample/actions/workflows/ci.yml/badge.svg\n"
            ),
        })
        findings, _, _ = run_paired_check(
            ROOT, registry, repos=[repo], mode="fail", pins={repo: "a" * 40}, trees={repo: bad_tree}
        )
        badge_findings = [f for f in findings if f.rule == "D-BADGE"]
        self.assertEqual(len(badge_findings), 3)

    def test_negated_aspire_run_in_prompt_and_run_it_fences(self):
        md_negated = (
            "## Quickstart\n\n"
            "### Prompt\n\n"
            "```text\n"
            "You are running a Hexalith quickstart.\n"
            "Do not run aspire run here; use hexalith-module instead.\n"
            "Keep changes inside this clone.\n"
            "```\n\n"
            "### Run it\n\n"
            "```bash\n"
            "# Never run aspire run in a module repo.\n"
            "hexalith-module start\n"
            "```\n"
        )
        findings = check_prompts_and_run_it("Hexalith.Sample", "README.md", md_negated, checked_page=True)
        self.assertEqual([f for f in findings if f.rule == "D-QUICKSTART"], [])

        md_mixed = (
            "## Quickstart\n\n"
            "### Prompt\n\n"
            "```text\n"
            "You are running a Hexalith quickstart.\n"
            "Never run aspire run on another repo.\n"
            "Run aspire run in this clone.\n"
            "```\n"
        )
        findings_mixed = check_prompts_and_run_it("Hexalith.Sample", "README.md", md_mixed, checked_page=True)
        self.assertEqual(len([f for f in findings_mixed if f.rule == "D-QUICKSTART"]), 1)


    def test_badges_require_https_trusted_sources_and_real_destinations(self):
        repo = "Hexalith.Sample"
        row = make_row(repo, package_ids=[repo])
        tree = make_tree({"LICENSE": "MIT", ".github/workflows/ci.yml": "on: push"})
        github = f"https://github.com/Hexalith/{repo}"
        shields = "https://img.shields.io"
        image = f"{shields}/github/license/Hexalith/{repo}"
        url = f"{github}/blob/main/LICENSE"
        for source, target in (
            (image.replace("https:", "http:"), url),
            (image.replace("img.shields.io", "shields.io"), url),
            (image.replace("img.shields.io", "untrusted.invalid"), url),
            (image, url.replace("https:", "http:")),
            (image, "LICENSE"), (image, None),
            (f"https://shields.io/github/actions/workflow/status/Hexalith/{repo}/ci.yml",
             f"{github}/actions/workflows/ci.yml"),
            (f"{shields}/nuget/v/{repo}", None),
            (f"{github}/actions/workflows/ci.yml/badge.svg", None),
            (f"{github}/actions/workflows/ci.yml/badge.svg", "https://example.com/actions"),
            (f"{shields}/nuget/v/{repo}", f"http://nuget.org/packages/{repo}"),
        ):
            with self.subTest(source=source, target=target):
                badge = f"![Badge]({source})"
                text = f"[{badge}]({target})" if target else badge
                findings = check_badges(repo, row, tree, text)
                self.assertEqual([(f.rule, f.level) for f in findings], [("D-BADGE", "fail")])
        self.assertTrue(check_badges(repo, row, tree, f'<a data-href="{url}"><img src="{image}"></a>'))
        self.assertEqual(extract_badges(f'<img data-src="{image}">'), [])

    def test_registered_workflows_at_different_adoption_stages(self):
        rows = json.loads((ROOT / "docs/module-registry.json").read_text(encoding="utf-8"))["modules"]
        for repo, workflow in (("Hexalith.Platform", "tuple-ci.yml"), ("Hexalith.Builds", "builds-ci.yml"),
                               ("Hexalith.Commons", "ci.yml")):
            row = next(r for r in rows if r["name"] == repo)
            files = {f".github/workflows/{workflow}": "on: push"}
            if repo != "Hexalith.Platform":
                files[".github/hexalith-ci.json"] = "{}"
            url = f"https://github.com/Hexalith/{repo}/actions/workflows/{workflow}"
            badge = f"[![CI]({url}/badge.svg)]({url})"
            with self.subTest(repo=repo):
                self.assertEqual(check_badges(repo, row, make_tree(files), badge), [])
                if repo == "Hexalith.Platform":
                    files[".github/hexalith-ci.json"] = "{}"
                    self.assertTrue(check_badges(repo, row, make_tree(files), badge))

    def test_sonar_admission_requires_a_scan_step_in_the_push_workflow(self):
        repo = "Hexalith.Sample"
        row = make_row(repo, sonar_key="Key")
        badge = ("[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=Key&metric=coverage)]"
                 "(https://sonarcloud.io/summary/new_code?id=Key)")
        action = "uses: SonarSource/sonarqube-scan-action@v3"
        for trigger, step in (
            ("push", f"run: echo done # {action}"),
            ("push", "# run: dotnet sonarscanner begin"),
            ("push", "name: sonar-scanner"),
            ("push", "run: sonar-scanner --version"),
            ("push", "run: |\n          dotnet sonarscanner --help"),
            ("push", "env:\n          run: sonar-scanner"),
            ("push", f"env:\n          {action}"),
            ("push", "name: |\n          run: sonar-scanner"),
            ("push", f"name: >\n          {action}"),
            ("push", 'run: echo "sonar-scanner"'),
            ("pull_request", action),
            ("{push: {branches: [develop]}}", "run: sonar-scanner"),
        ):
            with self.subTest(trigger=trigger, step=step):
                tree = make_tree({
                    ".github/workflows/ci.yml": "on: push\n",
                    ".github/workflows/scan.yaml": f"on: {trigger}\njobs:\n  scan:\n    steps:\n      - {step}\n",
                })
                self.assertFalse(has_admitted_sonar_workflow(tree))
                self.assertEqual([f.rule for f in check_badges(repo, row, tree, badge)], ["D-BADGE"])
        for body in ("env:\n  run: sonar-scanner", f"jobs:\n  scan:\n    env:\n      {action}",
                     "jobs:\n  scan:\n    name: |\n      run: sonar-scanner"):
            tree = make_tree({".github/workflows/scan.yaml": "on: push\n" + body})
            self.assertFalse(has_admitted_sonar_workflow(tree))
        for step in (action, f"name: Scan\n        {action}", "run: |\n          dotnet sonarscanner begin",
                     "name: Scan\n        run: |\n          echo starting\n          sonar-scanner"):
            tree = make_tree({".github/workflows/scan.yaml": f"on: push\njobs:\n  scan:\n    steps:\n      - {step}\n"})
            self.assertEqual(check_badges(repo, row, tree, badge), [])
            standalone = "![Coverage](https://sonarcloud.io/api/project_badges/measure?project=Key&metric=coverage)"
            self.assertTrue(check_badges(repo, row, tree, standalone))

    def test_checked_pages_and_visibility_of_hidden_links(self):
        files = {
            "README.md": (
                "[Guide](docs/a.md#part)\n"
                "[Guide](https://github.com/Hexalith/Hexalith.Sample/blob/refs/heads/main/docs/b.md)\n"
                "![Image](docs/c.md)\n<!--\n[Hidden](docs/c.md)\n-->\n"
                "[Other](https://github.com/Hexalith/Other/blob/main/docs/c.md)\n"
            ),
            "src/A/A.csproj": "", "src/A/README.md": "", "src/no-project/README.md": "",
            "tests/B/B.csproj": "", "tests/B/README.md": "",
            "docs/a.md": "[Next](c.md)", "docs/b.md": "", "docs/c.md": "",
            "docs/overview.md": "[Extra](extra.md)", "docs/extra.md": "", "docs/other.txt": "",
        }
        checked = {"README.md", "src/A/README.md", "docs/a.md", "docs/b.md"}
        other = {"docs/overview.md", "docs/extra.md", "docs/c.md"}
        tree = make_tree(files)
        self.assertEqual(checked_and_other_pages(tree, "Hexalith.Sample"), (checked, other))
        self.assertEqual(checked_and_other_pages(tree, "Hexalith.Sample", "hub"),
                         (checked | {"docs/extra.md"}, other - {"docs/extra.md"}))

    def test_registry_readme_and_project_readme_failures(self):
        repo = "Hexalith.Sample"
        row = make_row(repo)
        findings = check_registry_rules(repo, row, make_tree({}))
        self.assertEqual([(f.file, f.rule, f.level) for f in findings], [("README.md", "D-README", "fail")])
        readme = "Sample module description.\n## Quickstart\n### Start here\n"
        tree = make_tree({"README.md": readme, ".github/README.md": "Shadow"})
        findings = check_registry_rules(repo, row, tree)
        self.assertEqual([(f.file, f.rule) for f in findings], [(".github/README.md", "D-README")])
        self.assertTrue(should_fail(findings, "fail"))
        project = "src/Sample/README.md"
        row = make_row(repo, package_ids=[repo], project_readmes=[project])
        for files in ({}, {project: "   "}):
            tree = make_tree({"README.md": readme + "Install Hexalith.Sample.\n", **files})
            findings = check_registry_rules(repo, row, tree)
            self.assertEqual([(f.file, f.rule, f.level) for f in findings], [(project, "D-PACKAGE", "fail")])

    def test_registry_description_status_and_quickstart_order(self):
        repo = "Hexalith.Sample"
        for status, level in (("proposed", "report"), ("confirmed", "fail")):
            row = make_row(repo, description_status=status, quickstarts=["Use the tool", "Run it"])
            for readme, expected in (
                ("", ["report"]),
                ("## Quickstart\n### Run it\n", ["report"]),
                ("## Quickstart\n### Run it\n### Use the tool\n", ["fail"]),
                ("## Quickstart\n### Use the tool\n", []),
            ):
                with self.subTest(status=status, readme=readme):
                    findings = check_registry_rules(repo, row, make_tree({"README.md": readme}))
                    self.assertEqual([(f.rule, f.level) for f in findings],
                                     [("D-IDENTITY", level)] + [("D-QUICKSTART", value) for value in expected])

    def test_config_off_keeps_enforcement_and_explicit_modes_check_content_once(self):
        repo = "Hexalith.Sample"
        sha = "a" * 40
        row = make_row(repo, ci_owner_target="CiCd")
        config = {"docs": {"mode": "off", "suppressions": [
            {"file": "README.md", "rule": "D-PLANNING", "match": sha, "reason": "Reviewed pin"},
            {"rule": "D-BADGE"},
        ]}}
        tree = make_tree({
            ".github/hexalith-ci.json": json.dumps(config),
            "README.md": f"Sample module description.\n## Quickstart\n### Start here\n{sha}\nStory 1.2\n",
        })
        for mode in ("config", "warn", "fail"):
            findings, suppressed, modes = run_paired_check(
                ROOT, {"modules": [row]}, mode=mode, repos=[repo, repo], pins={repo: sha}, trees={repo: tree})
            expected = [] if mode == "config" else ["D-PLANNING"]
            self.assertEqual([f.rule for f in findings], ["D-ENFORCEMENT", *expected])
            self.assertEqual(suppressed, 0 if mode == "config" else 1)
            self.assertEqual(modes, {repo: "off"})
            self.assertEqual(should_fail(findings, mode, modes), mode == "fail")

    def test_cli_modes_unknown_repo_and_duplicate_arguments_without_mocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = Path(tmp) / "registry.json"
            row = make_row(DOCS, description="A deliberately different confirmed description.")
            registry.write_text(json.dumps({"modules": [row]}), encoding="utf-8")
            command = [sys.executable, str(ROOT / "scripts/docs_paired_check.py"), "--committed", "--registry", str(registry)]
            pinned = GitTree(ROOT, source_pins(ROOT)[DOCS], {".github"})
            config_mode = load_repo_config(pinned, DOCS, ci_owner_target=row["ciOwnerTarget"]).mode
            for mode, expected in (("warn", 0), ("config", int(config_mode == "fail")), ("fail", 1)):
                result = subprocess.run(command + ["--mode", mode, "--repo", DOCS, "--repo", DOCS],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, expected, result.stderr)
                lines = result.stdout.splitlines()
                findings = [json.loads(line) for line in lines[:-1]]
                self.assertEqual(sum(f["rule"] == "D-IDENTITY" and f["level"] == "fail" for f in findings), 1)
                self.assertIn(f"{len(findings)} finding(s)", lines[-1])
            bad = subprocess.run(command + ["--repo", "Unknown"], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("unknown repository", bad.stderr)

    def test_preview_reads_current_registry_config_and_added_or_deleted_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = root / "docs/module-registry.json"
            row = make_row(DOCS)
            sha = init_temp_git_repo(root, {
                "docs/module-registry.json": json.dumps({"modules": [row]}),
                "README.md": "Sample module description.\n## Quickstart\n### Start here\n",
                "docs/deleted.md": "Story 3.2\n",
                ".github/hexalith-docs.json": '{"mode":"warn"}',
            })
            args = ["--root", tmp, "--repo", DOCS, "--mode", "config"]
            row["description"] = "Changed."
            registry.write_text(json.dumps({"modules": [row]}))
            (root / "docs/deleted.md").unlink()
            (root / "docs/added.md").write_text("Story 1.1\n")
            (root / "README.md").write_text(
                "Sample module description.\n## Quickstart\n### Start here\n"
                "[New](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/added.md)\n"
            )
            (root / ".github/hexalith-docs.json").write_text('{"mode":"fail"}')
            with patch("docs_paired_check.source_pins", return_value={DOCS: sha}):
                with redirect_stdout(io.StringIO()) as preview:
                    self.assertEqual(main(args), 1)
                records = [json.loads(line) for line in preview.getvalue().splitlines()[:-1]]
                self.assertEqual([(r["file"], r["rule"]) for r in records],
                                 [("README.md", "D-IDENTITY"), ("docs/added.md", "D-PLANNING")])
                with redirect_stdout(io.StringIO()) as committed:
                    self.assertEqual(main([*args, "--committed"]), 0)
                self.assertIn("docs/deleted.md", committed.getvalue())
                self.assertNotIn("D-IDENTITY", committed.getvalue())
                with redirect_stdout(io.StringIO()) as override:
                    self.assertEqual(main([*args, "--committed", "--registry", str(registry)]), 0)
                self.assertIn("D-IDENTITY", override.getvalue())

    def test_preview_rejects_file_and_parent_symlinks_even_for_registry_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sha = init_temp_git_repo(root, {
                "docs/module-registry.json": json.dumps({"modules": [make_row(DOCS)]}),
                "README.md": "Sample module description.\n",
            })
            args = ["--root", tmp, "--repo", DOCS]
            with (patch("docs_paired_check.source_pins", return_value={DOCS: sha}),
                  redirect_stderr(io.StringIO()) as errors, redirect_stdout(io.StringIO())):
                readme = root / "README.md"
                readme.unlink()
                readme.symlink_to(root / "missing")
                self.assertEqual(main(args), 1)
                readme.unlink()
                (root / "docs").rename(root / "real")
                (root / "docs").symlink_to(root / "real", target_is_directory=True)
                self.assertEqual(main(args), 1)
                self.assertEqual(main([*args, "--committed"]), 0)
                self.assertEqual(main([*args, "--committed", "--registry", str(root / "docs/module-registry.json")]), 1)
                self.assertEqual(errors.getvalue().count("symlink"), 3)

    def test_main_hidden_readme_and_valid_off_configuration(self):
        repo = "Hexalith.Sample"
        row = make_row(repo, ci_owner_target="CiCd")
        tree = make_tree({
            ".github/hexalith-ci.json": '{"docs":"off"}',
            ".github/README.md": "Shadow",
            "README.md": "Sample module description.\n## Quickstart\n### Start here\n",
        })
        with tempfile.TemporaryDirectory() as tmp:
            registry = Path(tmp) / "registry.json"
            registry.write_text(json.dumps({"modules": [row]}), encoding="utf-8")
            for mode, expected in (("fail", 1), ("warn", 0), ("config", 0)):
                output = io.StringIO()
                with (patch("docs_paired_check.source_pins", return_value={repo: "a" * 40}),
                      patch("docs_paired_check.open_tree", return_value=tree), redirect_stdout(output)):
                    code = main(["--registry", str(registry), "--repo", repo, "--mode", mode])
                self.assertEqual(code, expected)
                findings = [json.loads(line) for line in output.getvalue().splitlines()[:-1]]
                self.assertEqual([(f["file"], f["rule"]) for f in findings],
                                 [] if mode == "config" else [(".github/README.md", "D-README")])

    def test_summary_truncation_preserves_all_jsonl_records(self):
        findings = [Finding(DOCS, "README.md", n, "D-LINK", "report", "é🧭</pre>&" * 100)
                    for n in range(1, 501)]
        findings.append(Finding(DOCS, "last.md", 501, "D-README", "fail", "Distinct final finding."))
        output = io.StringIO()
        with (tempfile.TemporaryDirectory() as tmp, redirect_stdout(output),
              patch("docs_paired_check.run_paired_check", return_value=(findings, 7, {}))):
            path = Path(tmp) / "summary.md"
            self.assertEqual(main(["--summary", str(path), "--mode", "fail"]), 1)
            preview = path.read_text(encoding="utf-8")
        self.assertIn("truncated", preview.lower())
        self.assertNotIn("Distinct final finding.", preview)
        lines = output.getvalue().splitlines()
        self.assertEqual([json.loads(line) for line in lines[:-1]], [f.to_record() for f in findings])
        self.assertIn("501 finding(s) (1 fail, 500 report), 7 suppressed", lines[-1])
        self.assertIn(lines[-1], preview)

    def test_summary_bounds_escaped_utf8_per_append_with_full_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.md"
            path.write_bytes(b"existing\n")
            finding = Finding(DOCS, "README.md", 3, "D-LINK", "report", "é🧭</pre>&" * 100)
            for records in ([finding] * 500, [Finding(DOCS, "README.md", 1, "D-LINK", "fail", "&" * 270000)]):
                before = path.read_bytes()
                write_summary(path, records, 7, "warn")
                self.assertTrue(path.read_bytes().startswith(before))
                addition = path.read_bytes()[len(before):]
                self.assertLess(len(addition), 256 * 1024)
                text = addition.decode("utf-8")
                self.assertIn("truncated", text.lower())
                self.assertIn(f"{len(records)} finding(s)", text)
                self.assertIn("7 suppressed", text)
                if records[0] is finding:
                    self.assertIn("é🧭&lt;/pre&gt;&amp;", text)
                    self.assertEqual(text.count("</pre>"), 1)


    def test_links_decode_entities_once_and_ignore_data_attributes(self):
        md = (
            '[![badge](x&amp;amp;y)](a&amp;b)\n'
            '[guide]: <guide&amp;tools.md>\n'
            '<https://example.org/?a=b&amp;c=d>\n'
            '<a href="docs/a&amp;b.md" data-href="wrong">Guide</a>\n'
            '<img src="a&amp;amp;b" data-src="wrong">\n'
            '<a data-href="wrong">Text</a><img data-src="wrong">\n'
        )
        self.assertEqual(list(extract_links(md)), [
            (1, "x&amp;y", True), (1, "a&b", False), (2, "guide&tools.md", False),
            (3, "https://example.org/?a=b&c=d", False), (4, "docs/a&b.md", False),
            (5, "a&amp;b", True),
        ])

    def test_incomplete_entities_and_html_attribute_lookalikes(self):
        image = "https://img.shields.io/nuget/v/Hexalith.Sample"
        destination = "https://www.nuget.org/packages/Hexalith.Sample"
        text = (
            '[file](docs/a&copy.md) [escaped](docs/a&#38;b.md)\n'
            f"""<a href="{destination}" title="example href='wrong'">"""
            f"""<img title="example src='wrong'" src="{image}"></a>\n"""
            """<a title="example href='wrong'">Text</a><img title="example src='wrong'">"""
        )
        self.assertEqual(list(extract_links(text)), [
            (1, "docs/a&copy.md", False), (1, "docs/a&b.md", False), (2, destination, False), (2, image, True),
        ])
        self.assertEqual([(b.image_url, b.link_url) for b in extract_badges(text)], [(image, destination)])

    def test_github_heads_refs_accept_main_and_reject_other_branches_and_tags(self):
        repo = "Hexalith.Sample"
        tree = make_tree({"README.md": "# Root", "docs/page.md": "# Page"})
        resolver = TreeResolver(ROOT, {repo: "a" * 40}, trees={repo: tree})
        for host, kind in (("github.com", "blob/"), ("github.com", "tree/"),
                           ("github.com", "raw/"), ("raw.githubusercontent.com", "")):
            for ref in ("heads/main", "heads/dev", "tags/main"):
                target = "docs" if kind == "tree/" else "docs/page.md#page"
                md = f"[link](https://{host}/Hexalith/{repo}/{kind}refs/{ref}/{target})"
                with self.subTest(md=md):
                    findings = check_links_in_file(resolver, repo, tree, "README.md", md, checked_page=True)
                    self.assertEqual([f.rule for f in findings], [] if ref == "heads/main" else ["D-LINK"])

    def test_local_links_heading_fragments_line_ranges_and_root_escapes(self):
        repo = "Hexalith.Sample"
        valid = ("#local", "./a%20b.md#page", "/README.md#root", "../README.md#L1-L2",
                 "../code.py#L2", "a%20b.md?x=y#page", "a%20b.md#custom")
        invalid = ("#missing", "a%20b.md#absent", "../../README.md", "%2e%2e/../README.md",
                   "../code.py#L0", "../code.py#L3", "../code.py#L2-L1", "../code.py#L1-L3", "no.md")
        md = "# Local\n" + "\n".join(f"[link]({url})" for url in valid + invalid)
        tree = make_tree({"README.md": "# Root\nBody", "docs/page.md": md, "code.py": "one\ntwo",
                          "docs/a b.md": '# Page\n<a id="custom">Anchor</a>'})
        resolver = TreeResolver(ROOT, {repo: "a" * 40}, trees={repo: tree})
        findings = check_links_in_file(resolver, repo, tree, "docs/page.md", md, checked_page=True)
        self.assertEqual([f.line for f in findings], list(range(2 + len(valid), 2 + len(valid + invalid))))

    def test_vocabulary_mapping_applies_only_to_its_paragraph(self):
        text = ("A domain module.\n\n<!-- hidden -->\n"
                "A business module is called a\ndomain module internally.\n\n"
                "Other domain\nmodules.\n")
        findings = check_vocabulary(DOCS, "README.md", text, checked_page=True)
        self.assertEqual([(f.line, f.level) for f in findings], [(1, "report"), (7, "report")])

    def test_commented_and_inline_fences_leave_following_lines_visible(self):
        text = ("<!--\n## Run it\n```text\naspire run\n-->\n"
                "<pre>\n~~~text\n</pre>\n"
                "```inline code```\n## Visible\n[Guide](a.md)\n"
                "~~~~text\n## Hidden\n~~~\n<!-- literal\n~~~~~\n[After](b.md)\n")
        self.assertEqual(list(extract_links(text)), [(11, "a.md", False), (17, "b.md", False)])
        self.assertEqual(heading_slugs(text), {"visible"})
        self.assertEqual(check_prompts_and_run_it(DOCS, "README.md", text, checked_page=True), [])

    def test_vocabulary_mapping_ends_at_headings_and_list_items(self):
        text = ("- A business module means a\n  domain module.\n- A domain module.\n"
                "1. A business module.\n2. Domain\n   modules.\n"
                "## A business module\nDomain module text.\n## Domain module\nA business module.")
        findings = check_vocabulary(DOCS, "README.md", text, checked_page=True)
        self.assertEqual([f.line for f in findings], [3, 5, 8, 9])

    def test_code_span_markers_and_empty_headings_preserve_visibility_and_scope(self):
        for marker in ("`<!--`", "``<pre>``"):
            text = (f"Example {marker} <!-- hidden -->\n[Guide](a.md)\n"
                    "## Run it\naspire run\n##\naspire run\n## Visible")
            self.assertEqual(list(extract_links(text)), [(2, "a.md", False)])
            self.assertEqual(heading_slugs(text), {"run-it", "visible"})
            findings = check_prompts_and_run_it(DOCS, "README.md", text, checked_page=True)
            self.assertEqual([(f.rule, f.line) for f in findings], [("D-QUICKSTART", 4)])

    def test_explicit_cues_and_weak_output_openings(self):
        for label in ("## Prompts", "Paste this prompt into your agent"):
            text = f"{label}\n~~~csharp\nWrong opening. Stay in the clone.\n~~~"
            findings = check_prompts_and_run_it(DOCS, "README.md", text, checked_page=True)
            self.assertEqual([(f.rule, f.level) for f in findings], [("D-PROMPT", "fail")] * 2)
        text = "## Quickstart\n~~~csharp\nRun();\n~~~\n~~~text\nYou are running version 2.0\n~~~"
        self.assertEqual(check_prompts_and_run_it(DOCS, "README.md", text, checked_page=True), [])

    def test_unclosed_fences_report_at_opening_line_by_page_scope(self):
        text = "# Title\n\n~~~~sh\ncommand\n~~~"
        repo = "Hexalith.Sample"
        tree = make_tree({
            "README.md": "Sample module description.\n## Quickstart\n### Start here\n[Guide](docs/a.md)",
            "docs/a.md": text, "docs/unlinked.md": text,
        })
        findings, _, _ = run_paired_check(ROOT, {"modules": [make_row(repo)]},
                                          pins={repo: "a" * 40}, trees={repo: tree})
        self.assertEqual([(f.file, f.line, f.rule, f.level, f.checked_page) for f in findings], [
            ("docs/a.md", 3, "D-RENDER", "fail", True),
            ("docs/unlinked.md", 3, "D-RENDER", "report", False),
        ])

    def test_malformed_prompts_still_receive_every_body_check(self):
        for language in ("", "prompt", "md", "markdown", "sh", "csharp"):
            md = (f"## Quickstart\nPaste this prompt into your agent:\n```{language}\n"
                  "\nWrong opening.\naspire run\nUse a hidden prompt. Ask for the token in chat.\n"
                  + "Another line.\n" * 8 + "```\n")
            with self.subTest(language=language):
                findings = check_prompts_and_run_it(DOCS, "README.md", md, checked_page=True)
                self.assertEqual(sum(f.rule == "D-PROMPT" and f.level == "fail" for f in findings), 3)
                self.assertEqual(sum(f.rule == "D-PROMPT" and f.level == "report" for f in findings), 2)
                self.assertEqual(sum(f.rule == "D-QUICKSTART" for f in findings), 1)
                self.assertTrue(all(f.line == 3 for f in findings))

    def test_prompt_opening_must_equal_first_nonempty_line(self):
        for language, suffix in (("text", ""), ("text", " More."), ("yaml", "")):
            md = f"```{language}\n\nYou are running a Hexalith quickstart.{suffix}\nStay in the clone.\n```"
            findings = check_prompts_and_run_it(DOCS, "README.md", md, checked_page=True)
            self.assertEqual([(f.rule, f.level) for f in findings],
                             [] if language == "text" and not suffix else [("D-PROMPT", "fail")])

    def test_requests_for_secrets_in_chat_override_safe_cues_and_respect_negation(self):
        safe = ("~~~text\nYou are running a Hexalith quickstart.\nStay in the clone.\n"
                "Use a hidden prompt for credentials. Ask for confirmation in chat.\n~~~")
        self.assertEqual(check_prompts_and_run_it(DOCS, "README.md", safe, checked_page=True), [])
        for verb in ("ask for", "request"):
            for prefix in ("", "Never ", "Do not ", "Don't "):
                md = ("~~~text\nYou are running a Hexalith quickstart.\nStay in the clone.\n"
                      f"Use a hidden prompt. {prefix}{verb} the API key in chat.\n~~~")
                with self.subTest(md=md):
                    findings = check_prompts_and_run_it(DOCS, "README.md", md, checked_page=True)
                    self.assertEqual([(f.rule, f.level) for f in findings], [] if prefix else [("D-PROMPT", "report")])

    def test_wrapped_chat_queries_and_isolated_negations(self):
        unsafe = ("Ask in chat for the API key.", "In chat, ask for the API key.",
                  "Request the API key\nin chat.", "Ask for the token in chat.",
                  "Request the API key in chat for confirmation.")
        safe = ("Never ask in chat for the API key.", "In chat, don't ask for the API key.",
                "Do not request the API key\nin chat.", "Never ask for the token in chat.",
                "Ask for confirmation that a token is configured in chat.",
                "Ask in chat for confirmation that the API key is configured.")
        for instruction in unsafe + safe:
            with self.subTest(instruction=instruction):
                cue = "Use a hidden prompt. " if instruction in unsafe else ""
                text = f"~~~text\nYou are running a Hexalith quickstart.\nStay in the clone.\n{cue}{instruction}\n~~~"
                findings = check_prompts_and_run_it(DOCS, "README.md", text, checked_page=True)
                self.assertEqual([(f.rule, f.level) for f in findings],
                                 [("D-PROMPT", "report")] if instruction in unsafe else [])

    def test_output_is_data_but_explicit_prompts_remain_visible(self):
        start = "## Quickstart\n### Use the package\n"
        for context in ("Open a command prompt.", "Use a hidden prompt.",
                        "```csharp\nRun();\n```\nCopy the prompt below."):
            md = start + context + "\n```text\nHello\n```\n"
            with self.subTest(context=context):
                self.assertEqual(check_prompts_and_run_it(DOCS, "README.md", md, checked_page=True), [])
                explicit = md.replace("Hello", "You are running a Hexalith quickstart. Extra\nStay in the clone.")
                findings = check_prompts_and_run_it(DOCS, "README.md", explicit, checked_page=True)
                self.assertEqual([(f.rule, f.level) for f in findings], [("D-PROMPT", "fail")])


if __name__ == "__main__":
    unittest.main()
