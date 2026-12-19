"""Calibrate candidate D-PLANNING patterns against all 21 pinned source revisions."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sys

from docs_paired_check import (
    PLANNING_PATTERNS,
    checked_and_other_pages,
    load_repo_config,
    open_tree,
    repo_path,
)
from registry_sources import CHECKER, DOCS, REGISTRY, GitTree, git, source_pins
from validate_registry import ROOT, rule_catalog, visible_lines

ACTION_PIN_TEMPLATE = r"[\w.-]+/[\w.-]+@{sha}\b"
PLACEHOLDER_SHA_RE = re.compile(r"^(?:([0-9a-f])\1{39}|0123456789abcdef0123456789abcdef01234567)$")
NON_GIT_DIGEST_RE = re.compile(r"\b(?:sha-?1|thumbprint|etag)\s*[:=]\s*`?{sha}`?", re.IGNORECASE)
DISPOSITIONS = ("true-positive", "false-positive", "pinned-sha")


@dataclass(frozen=True)
class CalibrationHit:
    repository: str
    file: str
    line: int
    pattern: str
    match: str
    disposition: str


@dataclass(frozen=True)
class RepoCalibration:
    repository: str
    revision: str
    checked_pages: tuple[str, ...]
    hits: tuple[CalibrationHit, ...]
    coverage_note: str


def gitlink_shas(repo: Path, revision: str) -> set[str]:
    """Return all submodule commit SHAs pinned directly in the given revision."""
    try:
        output = git(repo, "ls-tree", "-r", revision)
    except ValueError:
        return set()
    shas: set[str] = set()
    for line in output.splitlines():
        header, _, _path = line.partition("\t")
        parts = header.split()
        if len(parts) == 3 and parts[0] == "160000" and parts[1] == "commit":
            shas.add(parts[2])
    return shas


def classify_hit(
    pattern_name: str,
    match_text: str,
    line: str,
    pinned_submodules: set[str],
) -> str:
    """Assign disposition: true-positive, false-positive, or pinned-sha."""
    if pattern_name == "sha-40":
        if re.search(ACTION_PIN_TEMPLATE.format(sha=re.escape(match_text)), line):
            return "pinned-sha"
        if match_text in pinned_submodules:
            return "pinned-sha"
        if PLACEHOLDER_SHA_RE.fullmatch(match_text):
            return "false-positive"
        if re.search(NON_GIT_DIGEST_RE.pattern.format(sha=re.escape(match_text)), line, re.IGNORECASE):
            return "false-positive"
        return "true-positive"
    return "true-positive"


def file_identity(root: Path, revision: str, rel_path: str) -> str:
    """Return the Git blob SHA at revision if identical, else working SHA-256."""
    local = root / rel_path
    digest = hashlib.sha256(local.read_bytes()).hexdigest() if local.is_file() else None
    try:
        blob_sha = git(root, "rev-parse", "--verify", f"{revision}:{rel_path}").strip()
    except ValueError:
        return f"working sha256:`{digest}`" if digest else "missing"
    try:
        committed = git(root, "cat-file", "blob", blob_sha).encode("utf-8")
    except ValueError:
        return f"blob {blob_sha}"
    if local.is_file() and local.read_bytes() == committed:
        return f"blob `{blob_sha}`"
    return f"working sha256:`{digest}` (base blob `{blob_sha}`)"


def calibrate_repository(
    repo_name: str,
    revision: str,
    tree: GitTree,
    pinned_submodules: set[str],
    *,
    ci_owner_target: str | None = None,
) -> RepoCalibration:
    """Scan all checked pages of one pinned repository for D-PLANNING patterns."""
    config = load_repo_config(tree, repo_name, ci_owner_target=ci_owner_target)
    checked_pages, _other = checked_and_other_pages(tree, repo_name, config.profile)
    ordered_pages = tuple(sorted(checked_pages))
    hits: list[CalibrationHit] = []
    for page in ordered_pages:
        content = tree.read(page)
        for lineno, line in enumerate(visible_lines(content), 1):
            if not line:
                continue
            for pattern_name, pattern in PLANNING_PATTERNS:
                for match in pattern.finditer(line):
                    text = match.group(0)
                    disposition = classify_hit(pattern_name, text, line, pinned_submodules)
                    hits.append(CalibrationHit(
                        repository=repo_name,
                        file=page,
                        line=lineno,
                        pattern=pattern_name,
                        match=text,
                        disposition=disposition,
                    ))

    if not ordered_pages:
        note = "No root README.md or linked docs pages at pinned revision"
    else:
        note = f"{len(ordered_pages)} checked page(s)"
    return RepoCalibration(
        repository=repo_name,
        revision=revision,
        checked_pages=ordered_pages,
        hits=tuple(hits),
        coverage_note=note,
    )


def run_calibration(
    root: Path,
    *,
    pins: dict[str, str] | None = None,
    trees: dict[str, GitTree] | None = None,
    submodules_by_repo: dict[str, set[str]] | None = None,
    ci_owners: dict[str, str] | None = None,
) -> tuple[dict[str, str], list[RepoCalibration]]:
    """Run D-PLANNING calibration across all 21 pinned repositories offline."""
    resolved = root.resolve()
    active_pins = dict(pins) if pins is not None else source_pins(resolved)
    if len(active_pins) != 21:
        raise ValueError(f"expected 21 pinned repositories, found {len(active_pins)}")

    owner_map = dict(ci_owners or {})
    if not owner_map and (resolved / REGISTRY).is_file():
        reg = json.loads((resolved / REGISTRY).read_text(encoding="utf-8"))
        owner_map = {row["name"]: row.get("ciOwnerTarget") for row in reg.get("modules", [])}

    results: list[RepoCalibration] = []
    for name in sorted(active_pins):
        revision = active_pins[name]
        if trees is not None and name in trees:
            tree = trees[name]
            pinned_subs = (submodules_by_repo or {}).get(name, set())
        else:
            path = repo_path(resolved, name)
            tree = open_tree(path, revision)
            pinned_subs = (
                submodules_by_repo[name]
                if submodules_by_repo is not None and name in submodules_by_repo
                else gitlink_shas(path, revision)
            )
        results.append(
            calibrate_repository(name, revision, tree, pinned_subs, ci_owner_target=owner_map.get(name))
        )

    return active_pins, results


def render_report(
    root: Path,
    pins: dict[str, str],
    results: list[RepoCalibration],
) -> str:
    """Render the deterministic 21-repository D-PLANNING calibration report."""
    resolved = root.resolve()
    docs_rev = pins[DOCS]
    standard_path = resolved / "docs/documentation-standard.md"
    rules_count = len(rule_catalog(standard_path.read_text(encoding="utf-8"))) if standard_path.is_file() else 0

    builds_rev = pins.get("Hexalith.Builds", "unknown")
    builds_checker_blob = "unavailable"
    builds_repo = repo_path(resolved, "Hexalith.Builds")
    if (builds_repo / ".git").exists() and builds_rev != "unknown":
        try:
            builds_checker_blob = f"blob `{git(builds_repo, 'rev-parse', '--verify', f'{builds_rev}:{CHECKER}').strip()}`"
        except ValueError:
            builds_checker_blob = "unavailable"

    total_pages = sum(len(r.checked_pages) for r in results)
    all_hits = [hit for r in results for hit in r.hits]
    disp_totals = Counter(hit.disposition for hit in all_hits)
    pattern_totals = Counter(hit.pattern for hit in all_hits)
    clean_repos = sum(1 for r in results if not r.hits and r.checked_pages)
    empty_repos = sum(1 for r in results if not r.checked_pages)

    lines: list[str] = [
        "# 21-Repository D-PLANNING Warning Calibration",
        "",
        "Offline warning-mode calibration of candidate `D-PLANNING` patterns across all 21 pinned source revisions.",
        "",
        "## Revision Metadata",
        "",
        "| Input | Revision / Identity |",
        "| --- | --- |",
        f"| Docs baseline commit | `{docs_rev}` |",
        f"| Rule catalog (`docs/documentation-standard.md`, {rules_count} rules) | {file_identity(resolved, docs_rev, 'docs/documentation-standard.md')} |",
        f"| Calibration script (`scripts/calibrate_planning.py`) | {file_identity(resolved, docs_rev, 'scripts/calibrate_planning.py')} |",
        f"| Paired checker (`scripts/docs_paired_check.py`) | {file_identity(resolved, docs_rev, 'scripts/docs_paired_check.py')} |",
        f"| Pinned Builds repository | `{builds_rev}` |",
        f"| Pinned Builds checker (`{CHECKER}`) | {builds_checker_blob} |",
        "",
        "## Candidate Patterns",
        "",
        "| Pattern ID | Regular Expression |",
        "| --- | --- |",
    ]
    for pattern_name, pattern in PLANNING_PATTERNS:
        lines.append(f"| `{pattern_name}` | `{pattern.pattern}` |")

    lines.extend([
        "",
        "## Summary Totals",
        "",
        f"- **Repositories scanned:** {len(results)} ({clean_repos} clean with checked pages, {empty_repos} without checked pages)",
        f"- **Checked pages scanned:** {total_pages}",
        f"- **Total findings:** {len(all_hits)}",
        f"- **Dispositions:** `true-positive`: {disp_totals['true-positive']}, "
        f"`false-positive`: {disp_totals['false-positive']}, `pinned-sha`: {disp_totals['pinned-sha']}",
        "",
        "| Pattern ID | Findings |",
        "| --- | ---: |",
    ])
    for pattern_name, _ in PLANNING_PATTERNS:
        lines.append(f"| `{pattern_name}` | {pattern_totals[pattern_name]} |")

    lines.extend([
        "",
        "## 21-Repository Coverage and Dispositions",
        "",
        "| Repository | Source SHA | Checked pages | Findings | true-positive | false-positive | pinned-sha | Coverage note |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ])
    for item in results:
        counts = Counter(hit.disposition for hit in item.hits)
        lines.append(
            f"| {item.repository} | `{item.revision}` | {len(item.checked_pages)} | {len(item.hits)} | "
            f"{counts['true-positive']} | {counts['false-positive']} | {counts['pinned-sha']} | {item.coverage_note} |"
        )

    lines.extend(["", "## Findings by Repository", ""])
    for item in results:
        if not item.hits:
            continue
        lines.extend([
            f"### {item.repository} (`{item.revision[:12]}`)",
            "",
            f"Checked pages ({len(item.checked_pages)}): " + ", ".join(f"`{p}`" for p in item.checked_pages),
            "",
            "| File | Line | Pattern | Match | Disposition |",
            "| --- | ---: | --- | --- | --- |",
        ])
        for hit in item.hits:
            escaped_match = hit.match.replace("|", "\\|")
            lines.append(f"| `{hit.file}` | {hit.line} | `{hit.pattern}` | `{escaped_match}` | `{hit.disposition}` |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Docs repository root")
    parser.add_argument("--output", type=Path, help="write Markdown calibration report to this path")
    args = parser.parse_args(argv)

    try:
        pins, results = run_calibration(args.root)
        report = render_report(args.root, pins, results)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8", newline="\n")
        total_hits = sum(len(r.hits) for r in results)
        print(f"Wrote 21-repository D-PLANNING calibration report ({total_hits} finding(s)) to {args.output}")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
