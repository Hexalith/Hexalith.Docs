import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from registry_sources import DOCS, GitTree
from validate_registry import ROOT, rule_catalog
from verify_agent_rules import (
    AI_TOOLS_REPO,
    check_ai_tools_doc_rules,
    check_repo_entry_points,
    extract_marker_blocks,
    generate_audit_report,
    has_quickstart_exception,
    load_canonical_baseline,
    main,
    normalize_text,
    run_agent_rules_check,
)


def make_tree(files: dict[str, str]) -> GitTree:
    tree = GitTree.__new__(GitTree)
    tree.files = set(files)
    tree.read = files.__getitem__
    return tree


CANONICAL_WITH_EXCEPTION = (
    "# AI Assistant Instructions\n\n"
    "## Required Hexalith LLM Baseline\n\n"
    "Before working in a Hexalith repository, locate, read, and follow `hexalith-llm-instructions.md`.\n"
    "Stopping on a missing baseline applies only to repository work; running a README quickstart is not repository work.\n\n"
    "## Shared Entry Points\n\n"
    "Keep AGENTS.md, CLAUDE.md, and .github/copilot-instructions.md synchronized.\n"
)

CANONICAL_WITHOUT_EXCEPTION = (
    "# AI Assistant Instructions\n\n"
    "## Required Hexalith LLM Baseline\n\n"
    "Before working in a Hexalith repository, locate, read, and follow `hexalith-llm-instructions.md`.\n"
    "If no permitted location exists, stop and report the missing baseline as a blocker.\n"
)

CICD_BLOCK = (
    "<!-- hexalith-cicd:begin -->\n"
    "CI/CD is owned by Hexalith.CiCd.\n"
    "<!-- hexalith-cicd:end -->\n"
)

BMAD_BLOCK = (
    "<!-- bmad:context -->\n"
    "## Repo Context\n"
    "Repository notes.\n"
    "<!-- /bmad:context -->\n"
)


def make_row(name: str, *, ci_owner_target: str = "CiCd") -> dict[str, object]:
    return {
        "name": name,
        "checkout": "self" if name == DOCS else "direct",
        "category": "technical",
        "categoryStatus": "confirmed",
        "description": f"{name} description.",
        "descriptionStatus": "confirmed",
        "quickstarts": [],
        "packages": {
            "ids": [],
            "count": 0,
            "primary": None,
            "inventorySource": None,
            "projectReadmes": [],
        },
        "appHost": None,
        "development": None,
        "operations": None,
        "devContainer": None,
        "ciOwnerTarget": ci_owner_target,
        "badges": {
            "workflow": "ci.yml",
            "licenseFile": "LICENSE",
            "sonarKey": None,
        },
    }


class VerifyAgentRulesTests(unittest.TestCase):
    def setUp(self):
        self.catalog = rule_catalog((ROOT / "docs/documentation-standard.md").read_text(encoding="utf-8"))

    def test_r16_r19_compliant_three_way_parity_with_crlf_bom_and_cicd_block_passes(self):
        repo = "Hexalith.Sample"
        tree = make_tree({
            "AGENTS.md": "\ufeff" + CANONICAL_WITH_EXCEPTION.replace("\n", "\r\n") + "\r\n" + CICD_BLOCK,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION + "   \n" + CICD_BLOCK,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK.replace("\n", "\r\n"),
        })
        findings, summary = check_repo_entry_points(repo, tree, normalize_text(CANONICAL_WITH_EXCEPTION).strip())
        self.assertEqual(findings, [])
        self.assertEqual(summary["presentCount"], 3)
        self.assertTrue(summary["parity3Way"])
        self.assertTrue(summary["hasCicdBlock"])
        self.assertEqual(summary["bmadState"], "none")
        self.assertTrue(summary["matchesCanonical"])
        self.assertTrue(summary["hasQuickstartException"])

    def test_r16_identical_bmad_context_is_report_only_while_divergent_fails(self):
        repo = "Hexalith.Sample"
        canonical = normalize_text(CANONICAL_WITH_EXCEPTION).strip()

        # Identical bmad:context across all 3 -> single report-level finding.
        identical_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK + "\n" + BMAD_BLOCK,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK + "\n" + BMAD_BLOCK,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK + "\n" + BMAD_BLOCK,
        })
        findings, summary = check_repo_entry_points(repo, identical_tree, canonical)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].rule, "D-ENFORCEMENT")
        self.assertEqual(findings[0].level, "report")
        # Line number accounts for the preceding CICD_BLOCK (not shifted!).
        expected_bmad_line = (
            (CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK + "\n" + BMAD_BLOCK)
            .splitlines()
            .index("<!-- bmad:context -->") + 1
        )
        self.assertEqual(findings[0].line, expected_bmad_line)
        self.assertEqual(summary["bmadState"], "identical-3way")
        self.assertTrue(summary["parity3Way"])

        # Divergent bmad:context (missing in CLAUDE.md) -> fail!
        divergent_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION + "\n" + BMAD_BLOCK,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION + "\n" + BMAD_BLOCK,
        })
        findings, summary = check_repo_entry_points(repo, divergent_tree, canonical)
        self.assertTrue(any(f.rule == "D-ENFORCEMENT" and f.level == "fail" and f.file == "CLAUDE.md" for f in findings))
        self.assertEqual(summary["bmadState"], "divergent")
        self.assertFalse(summary["parity3Way"])

    def test_r16_missing_files_divergence_unclosed_markers_and_baseline_drift_fail(self):
        repo = "Hexalith.Sample"
        canonical = normalize_text(CANONICAL_WITH_EXCEPTION).strip()

        # Missing copilot-instructions.md + CLAUDE.md @AGENTS.md indirection + unclosed cicd marker.
        broken_tree = make_tree({
            "AGENTS.md": CANONICAL_WITHOUT_EXCEPTION + "\n<!-- hexalith-cicd:begin -->\nUnclosed.\n",
            "CLAUDE.md": "@AGENTS.md\n",
        })
        findings, summary = check_repo_entry_points(repo, broken_tree, canonical)
        rules_levels = [(f.file, f.rule, f.level) for f in findings]
        self.assertIn((".github/copilot-instructions.md", "D-ENFORCEMENT", "fail"), rules_levels)
        self.assertIn(("AGENTS.md", "D-ENFORCEMENT", "fail"), rules_levels)
        self.assertIn(("CLAUDE.md", "D-ENFORCEMENT", "fail"), rules_levels)
        self.assertIn(("AGENTS.md", "D-PROMPT", "fail"), rules_levels)
        self.assertEqual(summary["presentCount"], 2)
        self.assertFalse(summary["parity3Way"])
        self.assertTrue(summary["markerError"])
        self.assertFalse(summary["matchesCanonical"])
        self.assertFalse(summary["hasQuickstartException"])

        # Stray end marker and nested begin marker.
        stray_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION + "\n<!-- hexalith-cicd:end -->\n",
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION + "\n<!-- bmad:context -->\n<!-- bmad:context -->\n<!-- /bmad:context -->\n",
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
        })
        findings, summary = check_repo_entry_points(repo, stray_tree, canonical)
        hints = " ".join(f.hint for f in findings)
        self.assertIn("unmatched hexalith-cicd end marker", hints)
        self.assertIn("nested bmad:context begin marker", hints)
        self.assertTrue(summary["markerError"])

    def test_r15_r17_nfr5_ai_tools_doc_rules_checks(self):
        # Case 1: Compliant AI.Tools tree (<= 100 lines, reachable, valid catalog IDs, aligned terms + mapping).
        doc_rules = (
            "# Hexalith Documentation Rules\n\n"
            "Follow D-README, D-IDENTITY, D-BADGE, D-PROMPT, and D-ENFORCEMENT.\n\n"
            "Use 'business module' and 'technical module' in public documentation; "
            "a 'business module' corresponds to a 'domain module' in internal architecture guides.\n"
        )
        good_ai_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION + "\n" + CICD_BLOCK,
            "hexalith-llm-instructions.md": (
                "# Hexalith LLM Instructions\n\n"
                "Read [hexalith-docs-instructions.md](hexalith-docs-instructions.md) for documentation rules.\n\n"
                "The ecosystem has technical modules and domain modules.\n"
            ),
            "hexalith-docs-instructions.md": doc_rules,
        })
        findings, info = check_ai_tools_doc_rules(good_ai_tree, self.catalog)
        self.assertEqual(findings, [])
        self.assertEqual(info["docRulesFile"], "hexalith-docs-instructions.md")
        self.assertTrue(info["reachable"])
        self.assertTrue(info["validCatalogIds"])
        self.assertTrue(info["alignedVocabulary"])
        self.assertTrue(info["domainMappingPresent"])

        # Case 2: Missing doc rules file + unmapped domain module in llm instructions.
        missing_tree = make_tree({
            "hexalith-llm-instructions.md": "# LLM\n\nDomain modules use EventStore.\n",
        })
        findings, info = check_ai_tools_doc_rules(missing_tree, self.catalog)
        self.assertTrue(any(f.rule == "D-ENFORCEMENT" and f.level == "fail" for f in findings))
        self.assertTrue(any(f.rule == "D-IDENTITY" and f.level == "report" for f in findings))
        self.assertIsNone(info["docRulesFile"])

        # Case 3: Over 100 lines (101 lines), unreachable, unknown D-BOGUS ID, missing terms.
        bad_doc_rules = "\n".join(
            ["# Doc Rules", "Follow D-README and D-BOGUS.", "Only mentions domain module here."]
            + [f"Rule line {i}." for i in range(4, 102)]
        )
        bad_ai_tree = make_tree({
            "hexalith-llm-instructions.md": "# LLM\n\nNo link to docs rules here.\n",
            "hexalith-docs-instructions.md": bad_doc_rules,
        })
        findings, info = check_ai_tools_doc_rules(bad_ai_tree, self.catalog)
        self.assertEqual(info["docRulesLines"], 101)
        self.assertFalse(info["reachable"])
        self.assertFalse(info["validCatalogIds"])
        self.assertFalse(info["alignedVocabulary"])
        hints = " ".join(f.hint for f in findings)
        self.assertIn("D-BOGUS", hints)
        self.assertIn("Link hexalith-docs-instructions.md", hints)
        self.assertIn("within 100 lines", hints)
        self.assertIn("business module", hints)

    def test_cli_modes_summary_and_jsonl_output(self):
        repo = "Hexalith.Sample"
        registry = {"schemaVersion": 1, "modules": [make_row(AI_TOOLS_REPO), make_row(repo)]}
        ai_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
            "hexalith-llm-instructions.md": (
                "# LLM\n\nSee [hexalith-docs-instructions.md](hexalith-docs-instructions.md).\n"
            ),
            "hexalith-docs-instructions.md": (
                "# Docs\n\nFollow D-README. Use business module and technical module "
                "(mapping business module to domain module).\n"
            ),
        })
        sample_tree = make_tree({
            "AGENTS.md": CANONICAL_WITHOUT_EXCEPTION,
            "CLAUDE.md": CANONICAL_WITHOUT_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITHOUT_EXCEPTION,
        })
        pins = {AI_TOOLS_REPO: "a" * 40, repo: "b" * 40}
        trees = {AI_TOOLS_REPO: ai_tree, repo: sample_tree}

        findings, modes, summaries, _ai_info = run_agent_rules_check(
            ROOT, registry, repos=[repo], pins=pins, trees=trees, catalog_rules=self.catalog
        )
        self.assertGreater(len(findings), 0)
        for f in findings:
            rec = f.to_record()
            self.assertEqual(set(rec.keys()), {"repository", "file", "line", "rule", "level", "hint"})
            self.assertEqual(rec["repository"], repo)
            self.assertIn(rec["rule"], self.catalog)

        # Report-only identical bmad:context passes even in fail mode.
        bmad_sample_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION + "\n" + BMAD_BLOCK,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION + "\n" + BMAD_BLOCK,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION + "\n" + BMAD_BLOCK,
        })
        findings_ok, _modes_ok, _sum_ok, _ = run_agent_rules_check(
            ROOT, registry, repos=[repo], pins=pins, trees={AI_TOOLS_REPO: ai_tree, repo: bmad_sample_tree},
            catalog_rules=self.catalog,
        )
        self.assertEqual(len(findings_ok), 1)
        self.assertEqual(findings_ok[0].level, "report")

        # Missing AI.Tools gracefully degrades to report-only canonical notice on single-repo check.
        findings_no_ai, _summary_no_ai = check_repo_entry_points(repo, bmad_sample_tree, None)
        self.assertTrue(all(f.level == "report" for f in findings_no_ai))

    def test_audit_report_generator_produces_markdown_tables(self):
        registry = {"schemaVersion": 1, "modules": [make_row(AI_TOOLS_REPO), make_row(DOCS, ci_owner_target="caller")]}
        ai_tree = make_tree({
            "README.md": "# Hexalith.AI.Tools\n\nHexalith.AI.Tools description.\n\n## Quickstart\n\n### Start here\n",
            "AGENTS.md": CANONICAL_WITH_EXCEPTION,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
            "hexalith-llm-instructions.md": "# LLM\n\n[hexalith-docs-instructions.md](hexalith-docs-instructions.md)\n",
            "hexalith-docs-instructions.md": "# Docs\n\nD-README business module technical module domain module.\n",
        })
        docs_tree = make_tree({
            "README.md": "# Hexalith.Docs\n\nHexalith.Docs description.\n\n## Quickstart\n\n### Start here\n",
            "AGENTS.md": CANONICAL_WITH_EXCEPTION,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
        })
        pins = {AI_TOOLS_REPO: "a" * 40, DOCS: "b" * 40}
        report = generate_audit_report(ROOT, registry, pins=pins, trees={AI_TOOLS_REPO: ai_tree, DOCS: docs_tree})
        self.assertIn("# 2-Repository Trustworthy Signals and Agent Rules Baseline Audit", report)
        self.assertIn("## Signals, Badges, Vocabulary, and Quickstart Prompts (2 Repositories)", report)
        self.assertIn("## Agent Entry Points and Markers (2 Repositories)", report)
        self.assertIn("Gate 7 criteria satisfied offline", report)
        self.assertIn("FR-40 remains open", report)
        self.assertIn("| Hexalith.Docs |", report)
        self.assertIn("| Hexalith.AI.Tools |", report)
        self.assertIn("`hexalith-docs-instructions.md`", report)

    def test_cli_warn_mode_exits_zero_and_writes_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary_path = Path(tmp) / "summary.md"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main(["--repo", DOCS, "--mode", "warn", "--summary", str(summary_path)])
            self.assertEqual(rc, 0)
            lines = buf.getvalue().splitlines()
            self.assertTrue(lines[-1].startswith("Agent rules check (warn):"))
            for line in lines[:-1]:
                rec = json.loads(line)
                self.assertEqual(set(rec.keys()), {"repository", "file", "line", "rule", "level", "hint"})
                self.assertEqual(rec["repository"], DOCS)
            self.assertIn("Agent rules check (warn):", summary_path.read_text(encoding="utf-8"))

    def test_has_quickstart_exception_helper(self):
        self.assertTrue(has_quickstart_exception(CANONICAL_WITH_EXCEPTION))
        self.assertTrue(
            has_quickstart_exception("Running README quickstarts is not repository work and does not stop here.")
        )
        self.assertFalse(has_quickstart_exception(CANONICAL_WITHOUT_EXCEPTION))

    def test_no_duplicate_ai_tools_missing_or_marker_findings(self):
        registry = {"schemaVersion": 1, "modules": [make_row(AI_TOOLS_REPO)]}
        # Missing AGENTS.md -> emitted once (not duplicated by load_canonical_baseline).
        missing_agents = make_tree({
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
            "hexalith-llm-instructions.md": "# LLM\n\n[docs](hexalith-docs-instructions.md)\n",
            "hexalith-docs-instructions.md": "# Docs\n\nD-README business module technical module domain module.\n",
        })
        findings, _, summaries, _ = run_agent_rules_check(
            ROOT, registry, repos=[AI_TOOLS_REPO], pins={AI_TOOLS_REPO: "a" * 40},
            trees={AI_TOOLS_REPO: missing_agents}, catalog_rules=self.catalog,
        )
        agents_missing = [f for f in findings if f.file == "AGENTS.md" and f.rule == "D-ENFORCEMENT"]
        self.assertEqual(len(agents_missing), 1)
        self.assertEqual(summaries[AI_TOOLS_REPO]["findingsCount"], len(findings))

        # Unclosed marker in AI.Tools AGENTS.md -> emitted once.
        unclosed = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION + "\n<!-- hexalith-cicd:begin -->\nUnclosed.\n",
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
            "hexalith-llm-instructions.md": "# LLM\n\n[docs](hexalith-docs-instructions.md)\n",
            "hexalith-docs-instructions.md": "# Docs\n\nD-README business module technical module domain module.\n",
        })
        findings, _, _, _ = run_agent_rules_check(
            ROOT, registry, repos=[AI_TOOLS_REPO], pins={AI_TOOLS_REPO: "a" * 40},
            trees={AI_TOOLS_REPO: unclosed}, catalog_rules=self.catalog,
        )
        unclosed_hits = [f for f in findings if "unclosed hexalith-cicd" in f.hint]
        self.assertEqual(len(unclosed_hits), 1)

    def test_parity_and_canonical_drift_report_actual_file_line_numbers(self):
        repo = "Hexalith.Sample"
        canonical = normalize_text(CANONICAL_WITH_EXCEPTION).strip()
        # Put a 4-line hexalith-cicd block BEFORE the baseline, then alter a line inside the baseline.
        drifted_baseline = CANONICAL_WITH_EXCEPTION.replace(
            "Keep AGENTS.md, CLAUDE.md, and .github/copilot-instructions.md synchronized.",
            "Drifted line here.",
        )
        prefixed_drifted = CICD_BLOCK + "\n" + drifted_baseline
        expected_line = prefixed_drifted.splitlines().index("Drifted line here.") + 1
        tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION,
            "CLAUDE.md": prefixed_drifted,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
        })
        findings, _ = check_repo_entry_points(repo, tree, canonical)
        claude_diffs = [f for f in findings if f.file == "CLAUDE.md" and f.rule == "D-ENFORCEMENT"]
        self.assertEqual(len(claude_diffs), 2)  # 1 parity + 1 canonical drift
        for f in claude_diffs:
            self.assertEqual(f.line, expected_line)

    def test_ai_tools_reachability_ignores_html_comments_and_accepts_fragments(self):
        doc_rules = (
            "# Docs\n\nFollow D-README. Use business module and technical module "
            "(mapping business module to domain module).\n"
        )
        # Commented-out link must NOT satisfy reachability.
        commented_tree = make_tree({
            "hexalith-llm-instructions.md": "# LLM\n\n<!-- [docs](hexalith-docs-instructions.md) -->\n",
            "hexalith-docs-instructions.md": doc_rules,
        })
        findings, info = check_ai_tools_doc_rules(commented_tree, self.catalog)
        self.assertFalse(info["reachable"])
        self.assertTrue(any("Link hexalith-docs-instructions.md" in f.hint for f in findings))

        # Visible link with #fragment MUST satisfy reachability.
        fragment_tree = make_tree({
            "hexalith-llm-instructions.md": "# LLM\n\nRead [docs](hexalith-docs-instructions.md#rules).\n",
            "hexalith-docs-instructions.md": doc_rules,
        })
        findings, info = check_ai_tools_doc_rules(fragment_tree, self.catalog)
        self.assertTrue(info["reachable"])
        self.assertEqual(findings, [])

        # Titled inline link, angle-bracket destination, and reference-style link MUST satisfy reachability.
        for label, link_md in (
            ("titled", 'Read [docs](hexalith-docs-instructions.md "Documentation rules").\n'),
            ("angle", "Read [docs](<./hexalith-docs-instructions.md#rules>).\n"),
            ("reference", "Read [rules][docs].\n\n[docs]: hexalith-docs-instructions.md \"Doc rules\"\n"),
        ):
            with self.subTest(form=label):
                tree = make_tree({
                    "hexalith-llm-instructions.md": f"# LLM\n\n{link_md}",
                    "hexalith-docs-instructions.md": doc_rules,
                })
                findings, info = check_ai_tools_doc_rules(tree, self.catalog)
                self.assertTrue(info["reachable"])
                self.assertEqual(findings, [])

    def test_broken_canonical_markers_do_not_compare_truncated_baseline(self):
        repo = "Hexalith.Sample"
        registry = {"schemaVersion": 1, "modules": [make_row(AI_TOOLS_REPO), make_row(repo)]}
        broken_ai_tree = make_tree({
            "AGENTS.md": "<!-- hexalith-cicd:begin -->\n" + CANONICAL_WITH_EXCEPTION,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
            "hexalith-llm-instructions.md": "# LLM\n\n[docs](hexalith-docs-instructions.md)\n",
            "hexalith-docs-instructions.md": "# Docs\n\nD-README business module technical module domain module.\n",
        })
        baseline, canon_findings = load_canonical_baseline(broken_ai_tree)
        self.assertIsNone(baseline)
        self.assertTrue(any("unclosed hexalith-cicd" in f.hint for f in canon_findings))

        sample_tree = make_tree({
            "AGENTS.md": CANONICAL_WITH_EXCEPTION,
            "CLAUDE.md": CANONICAL_WITH_EXCEPTION,
            ".github/copilot-instructions.md": CANONICAL_WITH_EXCEPTION,
        })
        findings, _, summaries, _ = run_agent_rules_check(
            ROOT,
            registry,
            repos=[repo],
            pins={AI_TOOLS_REPO: "a" * 40, repo: "b" * 40},
            trees={AI_TOOLS_REPO: broken_ai_tree, repo: sample_tree},
            catalog_rules=self.catalog,
        )
        # No false baseline-drift failures on the healthy sample repository.
        drift_fails = [
            f for f in findings
            if f.repository == repo and f.level == "fail" and "Align entry-point baseline" in f.hint
        ]
        self.assertEqual(drift_fails, [])
        # The malformed canonical marker in Hexalith.AI.Tools IS reported even when only checking repo.
        self.assertTrue(
            any(f.repository == AI_TOOLS_REPO and "unclosed hexalith-cicd" in f.hint for f in findings)
        )
        self.assertTrue(summaries[repo]["parity3Way"])


if __name__ == "__main__":
    unittest.main()
