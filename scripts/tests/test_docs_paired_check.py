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
    check_prompts_and_run_it,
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
        # 5 disallowed badges + 1 over-limit on badge #6 = 6 D-BADGE fail findings.
        self.assertEqual(len(badge_findings), 6)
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
                "[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)\n\n"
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
                f"![QG](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=alert_status)\n"
                f"![Cov](https://sonarcloud.io/api/project_badges/measure?project={sonar_key}&metric=coverage)\n\n"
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


if __name__ == "__main__":
    unittest.main()
