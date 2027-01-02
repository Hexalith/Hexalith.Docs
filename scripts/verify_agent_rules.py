"""Verify agent entry-point parity, markers, and pinned Hexalith.AI.Tools documentation rules offline."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from check_output import append_summary
from docs_paired_check import (
    MARKDOWN_LINK_RE,
    REF_DEF_RE,
    Finding,
    TreeResolver,
    VALID_MODES,
    extract_badges,
    extract_links,
    has_admitted_sonar_workflow,
    load_repo_config,
    parse_hexalith_file_url,
    resolve_relative_path,
    run_paired_check,
    should_fail,
)
from markdown_utils import visible_lines
from registry_sources import DOCS, RULE, STANDARD, GitTree, docs_inputs, source_pins
from validate_registry import ROOT, navigation, rule_catalog

ENTRY_POINTS: tuple[str, ...] = (
    "AGENTS.md",
    "CLAUDE.md",
    ".github/copilot-instructions.md",
)
AI_TOOLS_REPO = "Hexalith.AI.Tools"
LLM_INSTRUCTIONS_FILE = "hexalith-llm-instructions.md"
BASELINE_PATHS = {
    AI_TOOLS_REPO: LLM_INSTRUCTIONS_FILE,
    DOCS: f"<workspace>/references/{AI_TOOLS_REPO}/{LLM_INSTRUCTIONS_FILE}",
}
MAX_DOC_RULES_LINES = 100

CICD_BEGIN_RE = re.compile(r"^<!--\s*hexalith-cicd:begin\s*-->$")
CICD_END_RE = re.compile(r"^<!--\s*hexalith-cicd:end\s*-->$")
BMAD_BEGIN_RE = re.compile(r"^<!--\s*bmad:context\s*-->$")
BMAD_END_RE = re.compile(r"^<!--\s*/bmad:context\s*-->$")

DOC_RULES_FILE_RE = re.compile(r"^(?:hexalith-)?doc(?:s|umentation)?-instructions\.md$", re.IGNORECASE)
QUICKSTART_WORD_RE = re.compile(r"\bquickstarts?\b", re.IGNORECASE)
QUICKSTART_EXEMPT_RE = re.compile(
    r"(?:not\s+repository\s+work|isn['\u2019]t\s+repository\s+work|is\s+not\s+repository\s+work"
    r"|exempt|do\s+not\s+stop|never\s+stop|does\s+not\s+require|limited\s+to\s+repository\s+work"
    r"|only\s+(?:applies\s+to\s+)?repository\s+work|proceed\s+without)",
    re.IGNORECASE,
)
BASELINE_HEADING_RE = re.compile(r"^##\s+Required Hexalith LLM Baseline\b", re.IGNORECASE)
BUSINESS_MODULE_RE = re.compile(r"\bbusiness\s+modules?\b", re.IGNORECASE)
TECHNICAL_MODULE_RE = re.compile(r"\btechnical\s+modules?\b", re.IGNORECASE)
DOMAIN_MODULE_RE = re.compile(r"\bdomain\s+modules?\b", re.IGNORECASE)


def normalize_text(text: str) -> str:
    """Normalize BOM, CRLF/CR line endings, and trailing line whitespace."""
    cleaned = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip(" \t") for line in cleaned.splitlines())


def extract_marker_blocks(
    normalized: str,
    begin_re: re.Pattern[str],
    end_re: re.Pattern[str],
    marker_name: str,
    repo_name: str,
    file_path: str,
    *,
    numbered_lines: list[tuple[int, str]] | None = None,
) -> tuple[str, list[str], list[int], list[Finding], list[tuple[int, str]]]:
    """Strip matched marker blocks and report unclosed, stray, or nested markers with exact line numbers."""
    lines = (
        numbered_lines
        if numbered_lines is not None
        else list(enumerate(normalized.splitlines(), 1))
    )
    kept: list[tuple[int, str]] = []
    blocks: list[str] = []
    block_lines: list[int] = []
    findings: list[Finding] = []

    in_block = False
    open_line = 0
    current_block: list[str] = []

    splice = False
    for lineno, line in lines:
        if splice:
            splice = False
            if not line.strip() and kept and not kept[-1][1].strip():
                continue
        stripped = line.strip()
        if begin_re.fullmatch(stripped):
            if in_block:
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint=f"Remove nested {marker_name} begin marker.",
                    checked_page=True,
                ))
            else:
                in_block = True
                open_line = lineno
                current_block = [stripped]
            continue

        if end_re.fullmatch(stripped):
            if not in_block:
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint=f"Remove unmatched {marker_name} end marker.",
                    checked_page=True,
                ))
            else:
                current_block.append(stripped)
                blocks.append("\n".join(current_block).strip())
                block_lines.append(open_line)
                in_block = False
                open_line = 0
                current_block = []
                splice = True
            continue

        if in_block:
            current_block.append(line)
        else:
            kept.append((lineno, line))

    if in_block:
        findings.append(Finding(
            repository=repo_name,
            file=file_path,
            line=open_line,
            rule="D-ENFORCEMENT",
            level="fail",
            hint=f"Close the unclosed {marker_name} marker block.",
            checked_page=True,
        ))

    return "\n".join(text for _, text in kept).strip(), blocks, block_lines, findings, kept


def _trim_numbered_lines(numbered: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Strip leading and trailing blank lines while preserving original 1-based line numbers."""
    start = 0
    while start < len(numbered) and not numbered[start][1].strip():
        start += 1
    end = len(numbered)
    while end > start and not numbered[end - 1][1].strip():
        end -= 1
    return numbered[start:end]


def first_diff_file_line(expected: str, actual_numbered: list[tuple[int, str]]) -> int:
    """Map the first differing line against expected back to the actual 1-based file line number."""
    exp_lines = expected.splitlines()
    act_lines = [text for _, text in actual_numbered]
    limit = min(len(exp_lines), len(act_lines))
    for idx in range(limit):
        if exp_lines[idx] != act_lines[idx]:
            return actual_numbered[idx][0]
    if len(exp_lines) != len(act_lines):
        if limit < len(actual_numbered):
            return actual_numbered[limit][0]
        if actual_numbered:
            return actual_numbered[-1][0]
    return 1


def first_diff_line(expected: str, actual: str) -> int:
    """Return 1-based line number of the first differing line between two normalized texts."""
    exp_lines = expected.splitlines()
    act_lines = actual.splitlines()
    limit = min(len(exp_lines), len(act_lines))
    for idx in range(limit):
        if exp_lines[idx] != act_lines[idx]:
            return idx + 1
    if len(exp_lines) != len(act_lines):
        return min(limit + 1, max(1, len(act_lines)))
    return 1


def has_quickstart_exception(baseline_text: str) -> bool:
    """Return True when entry-point baseline text states README quickstarts are not repository work."""
    paragraphs = re.split(r"\n\s*\n", baseline_text)
    for para in paragraphs:
        if QUICKSTART_WORD_RE.search(para) and QUICKSTART_EXEMPT_RE.search(para):
            return True
    return False


def _baseline_section_line(normalized: str) -> int:
    for lineno, line in enumerate(normalized.splitlines(), 1):
        if BASELINE_HEADING_RE.match(line):
            return lineno
    return 1


def _has_business_domain_mapping(text: str) -> bool:
    for para in re.split(r"\n\s*\n", normalize_text(text)):
        if BUSINESS_MODULE_RE.search(para) and DOMAIN_MODULE_RE.search(para):
            return True
    return False


def _first_match_line(text: str, pattern: re.Pattern[str]) -> int:
    for lineno, line in enumerate(normalize_text(text).splitlines(), 1):
        if pattern.search(line):
            return lineno
    return 1


def load_canonical_baseline(ai_tree: GitTree) -> tuple[str | None, list[Finding]]:
    """Load the normalized canonical entry-point baseline from pinned Hexalith.AI.Tools."""
    if "AGENTS.md" not in ai_tree.files:
        return None, []
    raw = normalize_text(ai_tree.read("AGENTS.md"))
    stripped_cicd, _cicd_blocks, _cicd_lines, cicd_errors, remaining_lines = extract_marker_blocks(
        raw, CICD_BEGIN_RE, CICD_END_RE, "hexalith-cicd", AI_TOOLS_REPO, "AGENTS.md"
    )
    stripped_both, bmad_blocks, bmad_lines, bmad_errors, _kept_lines = extract_marker_blocks(
        stripped_cicd, BMAD_BEGIN_RE, BMAD_END_RE, "bmad:context", AI_TOOLS_REPO, "AGENTS.md",
        numbered_lines=remaining_lines,
    )
    findings = cicd_errors + bmad_errors
    if bmad_blocks:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file="AGENTS.md",
            line=bmad_lines[0],
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Keep bmad:context blocks out of the canonical Hexalith.AI.Tools entry-point baseline.",
            checked_page=True,
        ))
    # Do not compare other repositories with a truncated canonical baseline.
    return (None if cicd_errors or bmad_errors else stripped_both), findings


def rules_reachable(text: str, doc_file: str) -> bool:
    """Require a visible link, including a used Markdown reference, to this rules file."""
    visible = navigation(text).splitlines()
    references = set()
    for line in visible:
        if not REF_DEF_RE.match(line):
            for match in re.finditer(r"(?<![!\\\]])\[([^\[\]]+)\](?:\[([^\[\]]*)\])?(?![\[(])", line):
                references.add(" ".join((match[2] or match[1]).casefold().split()))
    for lineno, url, image in extract_links("\n".join(visible)):
        definition = REF_DEF_RE.match(visible[lineno - 1])
        if image:
            continue
        if definition:
            label = " ".join(definition[1].casefold().split())
            if label not in references:
                continue
            references.remove(label)
        parsed = urlsplit(url)
        if not parsed.scheme and not parsed.netloc:
            if resolve_relative_path(LLM_INSTRUCTIONS_FILE, parsed.path) == doc_file:
                return True
        elif target := parse_hexalith_file_url(url):
            repo, kind, ref, path, _ = target
            if (repo.casefold() == AI_TOOLS_REPO.casefold() and kind in ("blob", "raw")
                    and ref == "main" and path == doc_file):
                return True
    return False


def check_ai_tools_doc_rules(ai_tree: GitTree, catalog_rules: set[str]) -> tuple[list[Finding], dict[str, object]]:
    """Verify Hexalith.AI.Tools documentation rules file, <=100-line budget, catalog IDs, and vocabulary."""
    findings: list[Finding] = []
    info: dict[str, object] = {
        "docRulesFile": None,
        "docRulesLines": None,
        "reachable": False,
        "validCatalogIds": True,
        "alignedVocabulary": False,
        "domainMappingPresent": False,
    }

    # Check all root *instructions.md and .github/copilot-instructions.md against the 16-rule catalog.
    instruction_files = sorted(
        p for p in ai_tree.files
        if ("/" not in p and p.endswith("instructions.md")) or p == ".github/copilot-instructions.md"
    )
    for path in instruction_files:
        content = normalize_text(ai_tree.read(path))
        for lineno, line in enumerate(content.splitlines(), 1):
            unknown = sorted(set(RULE.findall(line)) - catalog_rules)
            if unknown:
                info["validCatalogIds"] = False
                findings.append(Finding(
                    repository=AI_TOOLS_REPO,
                    file=path,
                    line=lineno,
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint=f"Cite only documentation rule IDs defined in docs/documentation-standard.md (unknown: {', '.join(unknown)}).",
                    checked_page=True,
                ))

    if LLM_INSTRUCTIONS_FILE not in ai_tree.files:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=LLM_INSTRUCTIONS_FILE,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Restore hexalith-llm-instructions.md in Hexalith.AI.Tools.",
            checked_page=True,
        ))
        return findings, info

    llm_text = normalize_text(ai_tree.read(LLM_INSTRUCTIONS_FILE))
    llm_has_mapping = _has_business_domain_mapping(llm_text)
    llm_uses_domain = bool(DOMAIN_MODULE_RE.search(llm_text))

    doc_candidates = sorted(
        p for p in ai_tree.files
        if "/" not in p and DOC_RULES_FILE_RE.fullmatch(p)
    )
    if not doc_candidates:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=LLM_INSTRUCTIONS_FILE,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Add a concise documentation rules file (at most 100 lines) in Hexalith.AI.Tools and link it from hexalith-llm-instructions.md.",
            checked_page=True,
        ))
        if llm_uses_domain and not llm_has_mapping:
            findings.append(Finding(
                repository=AI_TOOLS_REPO,
                file=LLM_INSTRUCTIONS_FILE,
                line=_first_match_line(llm_text, DOMAIN_MODULE_RE),
                rule="D-IDENTITY",
                level="report",
                hint="Map 'domain module' to 'business module' in Hexalith.AI.Tools instructions.",
                checked_page=True,
            ))
        else:
            info["domainMappingPresent"] = llm_has_mapping
        return findings, info

    doc_file = doc_candidates[0]
    doc_text = ai_tree.read(doc_file)
    # Normalization drops one newline, which can hide a final blank line.
    doc_lines = doc_text.splitlines()
    info["docRulesFile"] = doc_file
    info["docRulesLines"] = len(doc_lines)

    reachable = rules_reachable(llm_text, doc_file)
    info["reachable"] = reachable
    if not reachable:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=LLM_INSTRUCTIONS_FILE,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint=f"Link {doc_file} from hexalith-llm-instructions.md so coding agents can reach it.",
            checked_page=True,
        ))

    # 100-line budget.
    if len(doc_lines) > MAX_DOC_RULES_LINES:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=doc_file,
            line=MAX_DOC_RULES_LINES + 1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint=f"Keep {doc_file} within {MAX_DOC_RULES_LINES} lines (currently {len(doc_lines)}).",
            checked_page=True,
        ))

    # Must cite at least one valid catalog rule ID.
    cited_valid = set(RULE.findall(doc_text)) & catalog_rules
    if not cited_valid:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=doc_file,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint=f"Cite catalog rule IDs from docs/documentation-standard.md in {doc_file}.",
            checked_page=True,
        ))

    # Aligned vocabulary and domain/business mapping.
    has_business = bool(BUSINESS_MODULE_RE.search(doc_text))
    has_technical = bool(TECHNICAL_MODULE_RE.search(doc_text))
    doc_has_mapping = _has_business_domain_mapping(doc_text)
    info["alignedVocabulary"] = has_business and has_technical
    info["domainMappingPresent"] = doc_has_mapping or llm_has_mapping

    if not (has_business and has_technical):
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=doc_file,
            line=1,
            rule="D-IDENTITY",
            level="fail",
            hint=f"Use both 'business module' and 'technical module' in {doc_file}.",
            checked_page=True,
        ))

    if DOMAIN_MODULE_RE.search(doc_text) and not doc_has_mapping:
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=doc_file,
            line=_first_match_line(doc_text, DOMAIN_MODULE_RE),
            rule="D-IDENTITY",
            level="fail",
            hint=f"Pair 'domain module' with an explicit 'business module' mapping in {doc_file}.",
            checked_page=True,
        ))
    elif llm_uses_domain and not (llm_has_mapping or doc_has_mapping):
        findings.append(Finding(
            repository=AI_TOOLS_REPO,
            file=LLM_INSTRUCTIONS_FILE,
            line=_first_match_line(llm_text, DOMAIN_MODULE_RE),
            rule="D-IDENTITY",
            level="report",
            hint="Map 'domain module' to 'business module' in Hexalith.AI.Tools documentation rules or baseline instructions.",
            checked_page=True,
        ))

    return findings, info


def check_repo_entry_points(
    repo_name: str,
    tree: GitTree,
    canonical_baseline: str | None,
    *,
    invalid_canonical: bool = False,
) -> tuple[list[Finding], dict[str, object]]:
    """Audit 3-way entry-point parity, marker blocks, canonical alignment, and quickstart exception."""
    findings: list[Finding] = []
    present: dict[str, str] = {}
    baselines: dict[str, str] = {}
    kept_lines_by_file: dict[str, list[tuple[int, str]]] = {}
    bmad_blocks_by_file: dict[str, tuple[str, ...]] = {}
    bmad_first_line_by_file: dict[str, int] = {}
    has_cicd = False
    marker_error = False

    if repo_name == DOCS and (LLM_INSTRUCTIONS_FILE in tree.files or LLM_INSTRUCTIONS_FILE in tree.symlinks):
        findings.append(Finding(
            repository=repo_name,
            file=LLM_INSTRUCTIONS_FILE,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Remove the Docs root baseline so all three entry points use the pinned Hexalith.AI.Tools baseline.",
        ))

    for path in ENTRY_POINTS:
        if path not in tree.files:
            findings.append(Finding(
                repository=repo_name,
                file=path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint=f"Add {path} synchronized with the Hexalith.AI.Tools canonical entry-point text.",
                checked_page=True,
            ))
            continue

        norm = normalize_text(tree.read(path))
        present[path] = norm
        stripped_cicd, cicd_blocks, _cicd_lines, cicd_errors, remaining_lines = extract_marker_blocks(
            norm, CICD_BEGIN_RE, CICD_END_RE, "hexalith-cicd", repo_name, path
        )
        if cicd_blocks:
            has_cicd = True
        stripped_both, bmad_blocks, bmad_lines, bmad_errors, kept_lines = extract_marker_blocks(
            stripped_cicd, BMAD_BEGIN_RE, BMAD_END_RE, "bmad:context", repo_name, path,
            numbered_lines=remaining_lines,
        )
        if cicd_errors or bmad_errors:
            marker_error = True
        findings.extend(cicd_errors)
        findings.extend(bmad_errors)

        baselines[path] = stripped_both
        # The canonical instructions give literal paths, including inline code.
        # Three identical files can all point at the wrong baseline.
        target = BASELINE_PATHS.get(repo_name)
        if target and not any(
            f"`{target}`" in MARKDOWN_LINK_RE.sub(r" \2 ", line) for line in visible_lines(stripped_both)
            if not line.startswith(("    ", "\t")) and not REF_DEF_RE.match(line)
        ):
            findings.append(Finding(
                repository=repo_name,
                file=path,
                line=_baseline_section_line(norm),
                rule="D-ENFORCEMENT",
                level="fail",
                hint=f"Include the visible baseline path `{target}` in the shared instructions.",
            ))
        kept_lines_by_file[path] = _trim_numbered_lines(kept_lines)
        bmad_blocks_by_file[path] = tuple(bmad_blocks)
        if bmad_lines:
            bmad_first_line_by_file[path] = bmad_lines[0]

    summary: dict[str, object] = {
        "presentCount": len(present),
        "missingFiles": [p for p in ENTRY_POINTS if p not in present],
        "parity3Way": False,
        "hasCicdBlock": has_cicd,
        "bmadState": "none",
        "matchesCanonical": False,
        "hasQuickstartException": False,
        "markerError": marker_error,
    }

    if not present:
        return findings, summary

    # 3-way baseline parity (after stripping hexalith-cicd and bmad:context).
    ref_file = "AGENTS.md" if "AGENTS.md" in baselines else next(iter(baselines))
    ref_baseline = baselines[ref_file]
    baseline_divergent = False
    for path in ENTRY_POINTS:
        if path not in baselines or path == ref_file:
            continue
        if baselines[path] != ref_baseline:
            baseline_divergent = True
            findings.append(Finding(
                repository=repo_name,
                file=path,
                line=first_diff_file_line(ref_baseline, kept_lines_by_file[path]),
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Synchronize AGENTS.md, CLAUDE.md, and .github/copilot-instructions.md with identical normalized baseline text.",
                checked_page=True,
            ))

    # bmad:context handling: identical across all 3 -> report; partial or divergent -> fail.
    any_bmad = any(bool(blocks) for blocks in bmad_blocks_by_file.values())
    bmad_divergent = False
    if any_bmad:
        all_three_present = len(present) == len(ENTRY_POINTS)
        distinct_bmad = {bmad_blocks_by_file[p] for p in present}
        if all_three_present and len(distinct_bmad) == 1 and bool(bmad_blocks_by_file[ref_file]):
            summary["bmadState"] = "identical-3way"
            findings.append(Finding(
                repository=repo_name,
                file=ref_file,
                line=bmad_first_line_by_file.get(ref_file, 1),
                rule="D-ENFORCEMENT",
                level="report",
                hint="Keep the identical bmad:context block synchronized across all three entry points and reconcile it with entry-point policy before enabling fail-mode parity CI.",
                checked_page=True,
            ))
        else:
            bmad_divergent = True
            summary["bmadState"] = "divergent"
            ref_bmad = bmad_blocks_by_file[ref_file]
            emitted_bmad_fail = False
            for path in ENTRY_POINTS:
                if path not in present or path == ref_file:
                    continue
                if bmad_blocks_by_file[path] != ref_bmad:
                    emitted_bmad_fail = True
                    findings.append(Finding(
                        repository=repo_name,
                        file=path,
                        line=bmad_first_line_by_file.get(path, 1),
                        rule="D-ENFORCEMENT",
                        level="fail",
                        hint="Keep the bmad:context block identical across AGENTS.md, CLAUDE.md, and .github/copilot-instructions.md, or remove it.",
                        checked_page=True,
                    ))
            if not emitted_bmad_fail:
                findings.append(Finding(
                    repository=repo_name,
                    file=ref_file,
                    line=bmad_first_line_by_file.get(ref_file, 1),
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint="Keep the bmad:context block identical across all three entry points once missing files are added, or remove it.",
                    checked_page=True,
                ))

    summary["parity3Way"] = (
        len(present) == len(ENTRY_POINTS)
        and not baseline_divergent
        and not bmad_divergent
        and not marker_error
    )

    # Canonical AI.Tools baseline match.
    if canonical_baseline is None:
        if repo_name != AI_TOOLS_REPO and not invalid_canonical:
            findings.append(Finding(
                repository=repo_name,
                file=ref_file,
                line=1,
                rule="D-ENFORCEMENT",
                level="report",
                hint="Initialize references/Hexalith.AI.Tools to verify entry-point alignment against the canonical baseline.",
                checked_page=True,
            ))
    else:
        all_match_canonical = len(present) == len(ENTRY_POINTS)
        for path in ENTRY_POINTS:
            if path not in baselines:
                continue
            if baselines[path] != canonical_baseline:
                all_match_canonical = False
                findings.append(Finding(
                    repository=repo_name,
                    file=path,
                    line=first_diff_file_line(canonical_baseline, kept_lines_by_file[path]),
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint="Align entry-point baseline text with the pinned Hexalith.AI.Tools canonical text.",
                    checked_page=True,
                ))
        summary["matchesCanonical"] = all_match_canonical and not marker_error

    # Quickstart exception check (running a README quickstart is not repository work).
    checked_baselines: set[str] = set()
    all_have_exception = len(present) == len(ENTRY_POINTS)
    for path in ENTRY_POINTS:
        if path not in baselines:
            continue
        base = baselines[path]
        if not has_quickstart_exception(base):
            all_have_exception = False
            if base not in checked_baselines:
                checked_baselines.add(base)
                findings.append(Finding(
                    repository=repo_name,
                    file=path,
                    line=_baseline_section_line(present[path]),
                    rule="D-PROMPT",
                    level="fail",
                    hint="Limit the missing-baseline stop rule to repository work and state that running a README quickstart is not repository work.",
                    checked_page=True,
                ))
    summary["hasQuickstartException"] = all_have_exception

    return findings, summary


def run_agent_rules_check(
    root: Path,
    registry: dict[str, object],
    *,
    repos: list[str] | None = None,
    pins: dict[str, str] | None = None,
    trees: dict[str, GitTree] | None = None,
    catalog_rules: set[str] | None = None,
) -> tuple[list[Finding], dict[str, str], dict[str, dict[str, object]], dict[str, object]]:
    """Run offline agent entry-point and AI.Tools documentation-rules checks."""
    active_pins = pins if pins is not None else source_pins(root)
    rules = (
        catalog_rules
        if catalog_rules is not None
        else rule_catalog((root / STANDARD).read_text(encoding="utf-8"))
    )
    rows_by_name = {str(row["name"]): row for row in registry["modules"]}
    selected = list(dict.fromkeys(repos)) if repos else sorted(rows_by_name)
    unknown = [name for name in selected if name not in rows_by_name]
    if unknown:
        raise ValueError(f"unknown repository in registry: {', '.join(unknown)}")

    resolver = TreeResolver(root, active_pins, trees=trees)

    # Load canonical AI.Tools baseline if available locally.
    _, ai_tree, _ = resolver.get_tree(AI_TOOLS_REPO)

    canonical_baseline: str | None = None
    canonical_findings: list[Finding] = []
    ai_doc_info: dict[str, object] = {}
    ai_doc_findings: list[Finding] = []
    if ai_tree is not None:
        canonical_baseline, canonical_findings = load_canonical_baseline(ai_tree)
        ai_doc_findings, ai_doc_info = check_ai_tools_doc_rules(ai_tree, rules)

    all_findings: list[Finding] = []
    repo_modes: dict[str, str] = {}
    repo_summaries: dict[str, dict[str, object]] = {}

    for name in selected:
        _, tree, error_hint = resolver.get_tree(name)
        if tree is None:
            raise ValueError(f"{name}: {error_hint or 'missing pinned repository'}")

        cfg = load_repo_config(tree, name, ci_owner_target=rows_by_name[name].get("ciOwnerTarget"))
        repo_modes[name] = cfg.mode

        repo_findings, summary = check_repo_entry_points(
            name, tree, canonical_baseline, invalid_canonical=bool(canonical_findings)
        )
        if name == AI_TOOLS_REPO:
            # The canonical loader and parity check both parse AGENTS.md.
            repo_findings = list(dict.fromkeys([*canonical_findings, *ai_doc_findings, *repo_findings]))
        all_findings.extend(repo_findings)
        summary["findingsCount"] = len(repo_findings)
        summary["failCount"] = sum(f.level == "fail" for f in repo_findings)
        summary["reportCount"] = sum(f.level == "report" for f in repo_findings)
        repo_summaries[name] = summary

    if canonical_findings and ai_tree is not None and AI_TOOLS_REPO not in selected:
        all_findings.extend(canonical_findings)
        repo_modes[AI_TOOLS_REPO] = load_repo_config(
            ai_tree, AI_TOOLS_REPO, ci_owner_target=rows_by_name.get(AI_TOOLS_REPO, {}).get("ciOwnerTarget")
        ).mode

    return all_findings, repo_modes, repo_summaries, ai_doc_info


def generate_audit_report(
    root: Path,
    registry: dict[str, object],
    *,
    pins: dict[str, str] | None = None,
    trees: dict[str, GitTree] | None = None,
    catalog_rules: set[str] | None = None,
) -> str:
    """Generate a combined 21-repository Markdown baseline audit for signals and agent rules."""
    active_pins = pins if pins is not None else source_pins(root)
    rules = catalog_rules if catalog_rules is not None else rule_catalog((root / STANDARD).read_text(encoding="utf-8"))
    agent_findings, _agent_modes, repo_summaries, ai_doc_info = run_agent_rules_check(
        root, registry, pins=active_pins, trees=trees, catalog_rules=rules
    )
    paired_findings, _suppressed, _paired_modes = run_paired_check(
        root, registry, mode="warn", pins=active_pins, trees=trees
    )

    resolver = TreeResolver(root, active_pins, trees=trees)
    rows = sorted(registry["modules"], key=lambda r: str(r["name"]))

    # Index paired findings by repo & signal category.
    badge_by_repo: Counter[str] = Counter()
    vocab_by_repo: Counter[str] = Counter()
    prompt_by_repo: Counter[str] = Counter()
    for f in paired_findings:
        if f.rule == "D-BADGE":
            badge_by_repo[f.repository] += 1
        elif f.category == "vocabulary":
            vocab_by_repo[f.repository] += 1
        elif f.rule == "D-PROMPT" or f.category == "run-it":
            prompt_by_repo[f.repository] += 1

    agent_fail_total = sum(1 for f in agent_findings if f.level == "fail")
    agent_report_total = sum(1 for f in agent_findings if f.level == "report")
    parity_count = sum(1 for s in repo_summaries.values() if s["parity3Way"])
    all3_files_count = sum(1 for s in repo_summaries.values() if s["presentCount"] == 3)
    canon_count = sum(1 for s in repo_summaries.values() if s["matchesCanonical"])
    qs_exc_count = sum(1 for s in repo_summaries.values() if s["hasQuickstartException"])
    bmad_identical_count = sum(1 for s in repo_summaries.values() if s["bmadState"] == "identical-3way")
    bmad_divergent_count = sum(1 for s in repo_summaries.values() if s["bmadState"] == "divergent")

    sonar_admitted_repos = 0
    badge_total_images = 0
    repos_with_badge_findings = 0
    signal_rows: list[str] = []
    for row in rows:
        name = str(row["name"])
        rev = active_pins[name]
        tree = trees[name] if trees and name in trees else resolver.get_tree(name)[1]
        assert tree is not None
        readme = tree.read("README.md") if "README.md" in tree.files else ""
        badge_count = len(extract_badges(readme))
        badge_total_images += badge_count
        raw_sonar_key = row["badges"]["sonarKey"]
        sonar_admitted = has_admitted_sonar_workflow(
            tree,
            sonar_key=raw_sonar_key if isinstance(raw_sonar_key, str) else None,
            repo_name=name,
            resolver=resolver,
        )
        if sonar_admitted:
            sonar_admitted_repos += 1
        b_findings = badge_by_repo[name]
        if b_findings:
            repos_with_badge_findings += 1
        v_findings = vocab_by_repo[name]
        p_findings = prompt_by_repo[name]
        sonar_key = raw_sonar_key or "none"
        wf = row["badges"]["workflow"] or "none"
        signal_rows.append(
            f"| {name} | `{rev[:12]}` | {badge_count} | {b_findings} | `{wf}` | `{sonar_key}` | "
            f"{'yes' if sonar_admitted else 'no'} | {v_findings} | {p_findings} |"
        )

    agent_rows: list[str] = []
    for row in rows:
        name = str(row["name"])
        rev = active_pins[name]
        s = repo_summaries[name]
        agent_rows.append(
            f"| {name} | `{rev[:12]}` | {s['presentCount']}/3 | "
            f"{'yes' if s['parity3Way'] else 'no'} | "
            f"{'yes' if s['hasCicdBlock'] else 'no'} | "
            f"{s['bmadState']} | "
            f"{'yes' if s['matchesCanonical'] else 'no'} | "
            f"{'yes' if s['hasQuickstartException'] else 'no'} | "
            f"{s['failCount']} fail / {s['reportCount']} report |"
        )

    repo_count = len(rows)
    rule_count = len(rules)
    fr40_note = (
        "FR-40 remains open"
        if sonar_admitted_repos == 0
        else f"admitted Sonar workflow present in {sonar_admitted_repos} of {repo_count}"
    )
    doc_rules_lines = ai_doc_info.get("docRulesLines")
    gate7_ready = (
        bool(ai_doc_info.get("docRulesFile"))
        and bool(ai_doc_info.get("reachable"))
        and isinstance(doc_rules_lines, int)
        and doc_rules_lines <= MAX_DOC_RULES_LINES
        and bool(ai_doc_info.get("validCatalogIds"))
        and bool(ai_doc_info.get("alignedVocabulary"))
        and bool(ai_doc_info.get("domainMappingPresent"))
        and parity_count == repo_count
        and canon_count == repo_count
        and qs_exc_count == repo_count
        and agent_fail_total == 0
    )
    gate7_note = "Gate 7 criteria satisfied offline" if gate7_ready else "Gate 7 remains open"

    lines = [
        f"# {repo_count}-Repository Trustworthy Signals and Agent Rules Baseline Audit",
        "",
        f"Offline baseline audit of root README badge signals, Sonar workflow admission, public vocabulary, quickstart prompts, 3-way agent entry-point parity, and pinned `Hexalith.AI.Tools` documentation rules across all {repo_count} pinned revisions.",
        "",
        "## Revision Metadata",
        "",
        "| Input | Revision / Identity |",
        "| --- | --- |",
        f"| Docs baseline commit | `{active_pins[DOCS]}` |",
        f"| Pinned `Hexalith.AI.Tools` commit | `{active_pins[AI_TOOLS_REPO]}` |",
        f"| Rule catalog (`docs/documentation-standard.md`) | {rule_count} rules |",
        "",
        "## Summary Totals",
        "",
        f"- **Repositories audited:** {repo_count}",
        f"- **Root README badge images detected:** {badge_total_images} ({sum(badge_by_repo.values())} `D-BADGE` fail findings across {repos_with_badge_findings} repositories)",
        f"- **Repositories with admitted Sonar workflow step:** {sonar_admitted_repos} of {repo_count} ({fr40_note})",
        f"- **Unmapped `domain module` findings on checked pages (`D-IDENTITY` report):** {sum(vocab_by_repo.values())}",
        f"- **Prompt / `Run it` findings (`D-PROMPT` / `D-QUICKSTART`):** {sum(prompt_by_repo.values())}",
        f"- **All 3 agent entry points present:** {all3_files_count} of {repo_count}",
        f"- **3-way normalized entry-point parity:** {parity_count} of {repo_count}",
        f"- **Identical 3-way `bmad:context` blocks (report-only):** {bmad_identical_count} of {repo_count} ({bmad_divergent_count} divergent)",
        f"- **Matches pinned `Hexalith.AI.Tools` canonical baseline:** {canon_count} of {repo_count}",
        f"- **Contains AD-12 quickstart exception:** {qs_exc_count} of {repo_count}",
        f"- **Agent-rules checker findings total:** {len(agent_findings)} ({agent_fail_total} fail, {agent_report_total} report)",
        f"- **Pinned `Hexalith.AI.Tools` documentation rules file:** `{ai_doc_info.get('docRulesFile') or 'missing'}` ({gate7_note})",
        "",
        f"## Signals, Badges, Vocabulary, and Quickstart Prompts ({repo_count} Repositories)",
        "",
        "| Repository | Pin | Badges | `D-BADGE` fail | Workflow | `sonarKey` | Sonar workflow | `D-IDENTITY` vocab | `D-PROMPT` / `Run it` |",
        "| --- | --- | ---: | ---: | --- | --- | --- | ---: | ---: |",
        *signal_rows,
        "",
        f"## Agent Entry Points and Markers ({repo_count} Repositories)",
        "",
        "| Repository | Pin | Files | 3-way parity | `hexalith-cicd` | `bmad:context` | Canonical match | Quickstart exception | Agent findings |",
        "| --- | --- | ---: | --- | --- | --- | --- | --- | --- |",
        *agent_rows,
        "",
        "## Pinned `Hexalith.AI.Tools` Documentation Rules Audit",
        "",
        f"- **Documentation rules file present:** `{ai_doc_info.get('docRulesFile') or 'none'}`",
        f"- **Reachable from `hexalith-llm-instructions.md`:** `{'yes' if ai_doc_info.get('reachable') else 'no'}`",
        f"- **Line count (`<= 100` required):** `{doc_rules_lines if doc_rules_lines is not None else 'n/a'}`",
        f"- **All cited rule IDs in {rule_count}-rule catalog:** `{'yes' if ai_doc_info.get('validCatalogIds') else 'no'}`",
        f"- **Uses `business module` and `technical module`:** `{'yes' if ai_doc_info.get('alignedVocabulary') else 'no'}`",
        f"- **`domain module` mapped to `business module`:** `{'yes' if ai_doc_info.get('domainMappingPresent') else 'no'}`",
        "",
    ]
    return "\n".join(lines)


def format_summary_line(findings: list[Finding], mode: str) -> str:
    fail_count = sum(1 for f in findings if f.level == "fail")
    report_count = sum(1 for f in findings if f.level == "report")
    return (
        f"Agent rules check ({mode}): {len(findings)} finding(s) "
        f"({fail_count} fail, {report_count} report)"
    )


def write_summary(summary_path: Path, findings: list[Finding], mode: str) -> None:
    append_summary(summary_path, format_summary_line(findings, mode), (f.to_record() for f in findings))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Docs repository root")
    parser.add_argument("--registry", type=Path, default=None, help="alternate module registry path")
    parser.add_argument("--committed", action="store_true", help="read Docs from HEAD instead of the working tree")
    parser.add_argument("--repo", action="append", dest="repos", help="check only the named repository (repeatable)")
    parser.add_argument("--mode", choices=VALID_MODES, default="warn", help="enforcement mode")
    parser.add_argument("--summary", type=Path, help="append Markdown summary to this file")
    parser.add_argument("--audit-report", type=Path, help="write a 21-repository Markdown audit report to this file")
    args = parser.parse_args(argv)

    try:
        pins = source_pins(args.root)
        registry, docs = docs_inputs(args.root, pins, args.registry, committed=args.committed or bool(args.audit_report))
        rules = rule_catalog(docs.read(STANDARD))
        trees = {DOCS: docs}
        if args.audit_report is not None:
            report_md = generate_audit_report(args.root, registry, pins=pins, trees=trees, catalog_rules=rules)
            args.audit_report.parent.mkdir(parents=True, exist_ok=True)
            args.audit_report.write_text(report_md, encoding="utf-8", newline="\n")
        findings, repo_modes, _summaries, _ai_info = run_agent_rules_check(
            args.root,
            registry,
            repos=args.repos, pins=pins, trees=trees, catalog_rules=rules,
        )
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    for finding in findings:
        print(json.dumps(finding.to_record(), ensure_ascii=True), flush=True)
    print(format_summary_line(findings, args.mode), flush=True)
    if args.summary:
        write_summary(args.summary, findings, args.mode)

    return 1 if should_fail(findings, args.mode, repo_modes) else 0


if __name__ == "__main__":
    raise SystemExit(main())
