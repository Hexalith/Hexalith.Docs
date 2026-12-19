"""Run paired Docs registry, cross-repo link, and suppression checks offline."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import html
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from urllib.parse import unquote, urlsplit

from registry_sources import DOCS, EXTERNAL, REGISTRY, GitTree, source_pins
from validate_registry import ROOT, navigation, relative_file, visible_lines

SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
INLINE_CODE_RE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
MARKDOWN_LINK_PREFIX_RE = re.compile(r"(?<![\\])(!?)\[([^\[\]\n]*(?:\[[^\[\]\n]*\][^\[\]\n]*)*)\]\(")
NESTED_IMAGE_PREFIX_RE = re.compile(r"(?<![\\])!\[[^\[\]\n]*\]\(")
REF_DEF_RE = re.compile(r"^ {0,3}\[([^\]]+)\]:[ \t]*<?([^\s>]+)>?")
AUTOLINK_RE = re.compile(r"<(https?://[^>\s]+)>")
HTML_LINK_RE = re.compile(r"<(a|img)\b[^>]*(?:href|src)=[\"']([^\"']+)[\"']", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"<[A-Za-z][^>]*>")
BARE_URL_RE = re.compile(r"(?<![A-Za-z0-9_])https?://[^\s<>\"'|]+")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+[ \t]*)?$")
HTML_ANCHOR_RE = re.compile(r"<a\b[^>]*(?:id|name)=[\"']([^\"']+)[\"']", re.IGNORECASE)
WORKFLOW_BADGE_RE = re.compile(
    r"https://github\.com/([\w.-]+/[\w.-]+)/actions/workflows/([^/\s?#()<>]+)/badge\.svg\b",
    re.IGNORECASE,
)
SONAR_BADGE_RE = re.compile(
    r"https://sonarcloud\.io/api/project_badges/[^\s)\]>\"']+",
    re.IGNORECASE,
)
SONAR_PROJECT_RE = re.compile(r"(?:[?&])project=([^&\s)\]>\"']+)", re.IGNORECASE)
LINE_ANCHOR_RE = re.compile(r"^L(\d+)(?:-L(\d+))?$")

PLANNING_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("bmad-output", re.compile(r"_bmad-output")),
    ("epic-id", re.compile(r"\bEpic\s+\d+\b")),
    ("story-id", re.compile(r"\bStory\s+\d+(?:\.\d+)*\b")),
    ("req-id", re.compile(r"\b(?:N?FR|UJ|SM)-\d+\b")),
    ("action-run", re.compile(r"actions/runs/\d+")),
    ("sha-40", re.compile(r"(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])")),
)

PLANNING_HINTS: dict[str, str] = {
    "bmad-output": "Remove references to internal planning directories from reader-facing pages.",
    "epic-id": "Remove internal epic identifiers from reader-facing pages.",
    "story-id": "Remove internal story identifiers from reader-facing pages.",
    "req-id": "Remove internal requirement identifiers from reader-facing pages.",
    "action-run": "Remove transient CI run URLs from reader-facing pages.",
    "sha-40": "Remove raw commit hashes from prose or document a reviewed suppression.",
}

ORG_REPO_NAME = ".github"
VALID_MODES = ("warn", "fail", "config")
VALID_PROFILES = ("module", "hub", "org")


@dataclass(frozen=True)
class Finding:
    repository: str
    file: str
    line: int
    rule: str
    level: str
    hint: str
    checked_page: bool = True
    match_text: str | None = None

    def to_record(self) -> dict[str, object]:
        return {
            "repository": self.repository,
            "file": self.file,
            "line": self.line,
            "rule": self.rule,
            "level": self.level,
            "hint": self.hint,
        }


@dataclass(frozen=True)
class Suppression:
    file: str
    rule: str
    match: str
    reason: str


@dataclass(frozen=True)
class RepoConfig:
    config_path: str | None
    mode: str
    profile: str
    suppressions: tuple[Suppression, ...]
    findings: tuple[Finding, ...]


def repo_path(root: Path, name: str) -> Path:
    resolved = root.resolve()
    if name == DOCS:
        return resolved
    if name == EXTERNAL:
        return resolved.parent / "bmadskills"
    return resolved / "references" / name


def open_tree(repo: Path, revision: str) -> GitTree:
    return GitTree(repo, revision, [])


def strip_inline_code(line: str) -> str:
    return INLINE_CODE_RE.sub(" ", line)


def clean_link_destination(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        return target[1:target.index(">")].strip()
    parts = target.split(None, 1)
    return parts[0] if parts else ""


def _scan_link_destination(text: str, open_paren: int) -> tuple[str, int] | None:
    """Scan a Markdown inline link (...) starting at open_paren, returning (raw_inside, end_index)."""
    length = len(text)
    i = open_paren + 1
    while i < length and text[i] in " \t":
        i += 1
    if i >= length:
        return None

    depth = 1
    in_title = False
    if text[i] == "<":
        i += 1
        while i < length:
            ch = text[i]
            if ch == "\\" and i + 1 < length:
                i += 2
                continue
            if ch == ">":
                i += 1
                in_title = True
                break
            if ch in "<\n":
                return None
            i += 1
        else:
            return None

    quote: str | None = None
    while i < length:
        ch = text[i]
        if ch == "\\" and i + 1 < length:
            i += 2
            continue
        if quote is not None:
            if ch == quote:
                quote = None
            i += 1
            continue
        if in_title and ch in ('"', "'"):
            quote = ch
            i += 1
            continue
        if not in_title and ch in " \t":
            in_title = True
            i += 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[open_paren + 1 : i], i + 1
        i += 1
    return None


def _clean_bare_url(raw: str) -> str:
    url = raw
    while url:
        if url[-1] in ".,;:!?*_~":
            url = url[:-1]
            continue
        if url[-1] == ")" and url.count(")") > url.count("("):
            url = url[:-1]
            continue
        if url[-1] == "]" and url.count("]") > url.count("["):
            url = url[:-1]
            continue
        break
    return url


def extract_links(markdown: str):
    """Yield (line_no, raw_url, is_image) from visible Markdown outside code blocks."""
    for lineno, line in enumerate(visible_lines(markdown), 1):
        if not line or line.startswith(("    ", "\t")):
            continue
        cleaned = strip_inline_code(line)
        ref_match = REF_DEF_RE.match(cleaned)
        if ref_match:
            dest = clean_link_destination(ref_match.group(2))
            if dest:
                yield lineno, dest, False
            continue
        covered_spans: list[tuple[int, int]] = []
        pos = 0
        for match in MARKDOWN_LINK_PREFIX_RE.finditer(cleaned):
            if match.start() < pos:
                continue
            scanned = _scan_link_destination(cleaned, match.end() - 1)
            if scanned is None:
                continue
            raw_dest, end_index = scanned
            pos = end_index
            covered_spans.append((match.start(), end_index))
            is_image = bool(match.group(1))
            if not is_image:
                nested_pos = 0
                label = match.group(2)
                for nested in NESTED_IMAGE_PREFIX_RE.finditer(label):
                    if nested.start() < nested_pos:
                        continue
                    nested_scanned = _scan_link_destination(label, nested.end() - 1)
                    if nested_scanned is None:
                        continue
                    nested_raw, nested_end = nested_scanned
                    nested_pos = nested_end
                    nested_dest = clean_link_destination(nested_raw)
                    if nested_dest:
                        yield lineno, nested_dest, True
            dest = clean_link_destination(raw_dest)
            if dest:
                yield lineno, dest, is_image
        for match in AUTOLINK_RE.finditer(cleaned):
            if any(match.start() < end and match.end() > start for start, end in covered_spans):
                continue
            covered_spans.append((match.start(), match.end()))
            yield lineno, match.group(1), False
        for match in HTML_LINK_RE.finditer(cleaned):
            covered_spans.append((match.start(), match.end()))
            yield lineno, match.group(2).strip(), match.group(1).lower() == "img"
        html_tag_spans = [(m.start(), m.end()) for m in HTML_TAG_RE.finditer(cleaned)]
        skip_spans = covered_spans + html_tag_spans
        for match in BARE_URL_RE.finditer(cleaned):
            if any(match.start() < end and match.end() > start for start, end in skip_spans):
                continue
            bare = _clean_bare_url(match.group(0))
            if bare and urlsplit(bare).netloc:
                yield lineno, bare, False


def slugify_heading(text: str) -> str:
    """Compute a GitHub-compatible heading slug."""
    cleaned = re.sub(r"<[^>]+>", "", text)
    cleaned = html.unescape(cleaned)
    cleaned = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", cleaned)
    cleaned = re.sub(r"`([^`]*)`", r"\1", cleaned)
    cleaned = re.sub(r"(\*\*|\*|~~)", "", cleaned)
    cleaned = re.sub(r"(?<!\w)_|_(?!\w)", "", cleaned)
    cleaned = cleaned.strip().lower()
    cleaned = re.sub(r"[^\w -]", "", cleaned)
    return cleaned.replace(" ", "-")


def heading_slugs(markdown: str) -> set[str]:
    """Return all GitHub heading slugs and explicit HTML anchors in Markdown."""
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for line in visible_lines(markdown):
        for anchor in HTML_ANCHOR_RE.finditer(line):
            value = anchor.group(1).strip().lower()
            if value:
                slugs.add(value)
        match = HEADING_RE.match(line)
        if not match:
            continue
        base = slugify_heading(match.group(2))
        if not base:
            continue
        if base not in counts and base not in slugs:
            counts[base] = 0
            slugs.add(base)
        else:
            index = counts.get(base, 0) + 1
            candidate = f"{base}-{index}"
            while candidate in slugs:
                index += 1
                candidate = f"{base}-{index}"
            counts[base] = index
            slugs.add(candidate)
    return slugs


def parse_hexalith_file_url(url: str) -> tuple[str, str, str, str, str] | None:
    """Parse github.com/Hexalith/<repo>/{blob,tree,raw}/... or raw.githubusercontent.com URLs.

    Returns (target_repo, kind, ref, path, fragment) or None if not a Hexalith file/tree URL.
    """
    parsed = urlsplit(url)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https"):
        return None
    host = parsed.netloc.lower()
    parts = [p for p in parsed.path.split("/") if p]
    fragment = unquote(parsed.fragment)

    if host == "github.com":
        if len(parts) < 4 or parts[0].lower() != "hexalith":
            return None
        target_repo = parts[1]
        kind = parts[2].lower()
        if kind not in ("blob", "tree", "raw"):
            return None
        ref = parts[3]
        if ref == "refs" and len(parts) >= 6 and parts[4] == "heads":
            ref = parts[5]
            rel_path = unquote("/".join(parts[6:]))
        elif ref == "refs" and len(parts) >= 6 and parts[4] == "tags":
            ref = f"refs/tags/{parts[5]}"
            rel_path = unquote("/".join(parts[6:]))
        else:
            rel_path = unquote("/".join(parts[4:]))
        return target_repo, kind, ref, rel_path, fragment

    if host == "raw.githubusercontent.com":
        if len(parts) < 4 or parts[0].lower() != "hexalith":
            return None
        target_repo = parts[1]
        if parts[2] == "refs" and len(parts) >= 6 and parts[3] == "heads":
            ref = parts[4]
            rel_path = unquote("/".join(parts[5:]))
        elif parts[2] == "refs" and len(parts) >= 6 and parts[3] == "tags":
            ref = f"refs/tags/{parts[4]}"
            rel_path = unquote("/".join(parts[5:]))
        else:
            ref = parts[2]
            rel_path = unquote("/".join(parts[3:]))
        return target_repo, "raw", ref, rel_path, fragment

    return None


def resolve_relative_path(source_file: str, target: str) -> str | None:
    """Resolve a repo-relative POSIX path from source_file; return None if escaping root."""
    clean = unquote(target)
    if clean.startswith("/"):
        clean = clean.lstrip("/")
        combined = clean
    else:
        parent = posixpath.dirname(source_file)
        combined = posixpath.join(parent, clean) if parent else clean
    normalized = posixpath.normpath(combined)
    if normalized == ".":
        return ""
    if normalized == ".." or normalized.startswith("../"):
        return None
    return normalized


def checked_and_other_pages(tree: GitTree, repo_name: str, profile: str = "module") -> tuple[set[str], set[str]]:
    """Return (checked_pages, other_docs_pages) for one repository tree."""
    checked: set[str] = set()
    if "README.md" in tree.files:
        checked.add("README.md")

    for path in sorted(tree.files):
        if path.startswith("src/") and path.endswith(".csproj"):
            candidate = str(PurePosixPath(path).with_name("README.md"))
            if candidate in tree.files:
                checked.add(candidate)

    link_roots: list[str] = []
    if "README.md" in checked:
        link_roots.append("README.md")
    if (profile == "hub" or repo_name == DOCS) and "docs/overview.md" in tree.files:
        link_roots.append("docs/overview.md")

    for source_file in link_roots:
        for _, raw_url, is_image in extract_links(tree.read(source_file)):
            if is_image or not raw_url or raw_url.startswith("#"):
                continue
            hex_link = parse_hexalith_file_url(raw_url)
            rel: str | None = None
            if hex_link is not None:
                target_repo, _, ref, rel_path, _ = hex_link
                if target_repo.casefold() == repo_name.casefold() and ref == "main":
                    rel = rel_path.strip("/")
            elif "://" not in raw_url and not raw_url.lower().startswith(("mailto:", "tel:", "javascript:")):
                base_target = raw_url.split("#", 1)[0].split("?", 1)[0]
                if base_target:
                    rel = resolve_relative_path(source_file, base_target)
            if rel and rel.startswith("docs/") and rel.endswith(".md") and rel in tree.files:
                checked.add(rel)

    other_docs = {
        path for path in tree.files
        if path.startswith("docs/") and path.endswith(".md") and path not in checked
    }
    return checked, other_docs


def validate_suppressions(
    repository: str,
    config_path: str,
    raw_suppressions: object,
) -> tuple[tuple[Suppression, ...], tuple[Finding, ...]]:
    """Validate suppression entries; only reasoned 40-char SHA D-PLANNING entries are valid."""
    if not isinstance(raw_suppressions, list):
        finding = Finding(
            repository=repository,
            file=config_path,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Declare suppressions as a JSON array of suppression objects.",
            checked_page=True,
        )
        return (), (finding,)

    valid: list[Suppression] = []
    errors: list[Finding] = []
    for entry in raw_suppressions:
        if not isinstance(entry, dict):
            errors.append(Finding(
                repository=repository,
                file=config_path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Define each suppression entry as an object with file, rule, match, and reason.",
                checked_page=True,
            ))
            continue

        file_path = entry.get("file")
        rule = entry.get("rule")
        match = entry.get("match")
        reason = entry.get("reason")

        if rule == "D-BADGE":
            errors.append(Finding(
                repository=repository,
                file=config_path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Remove the forbidden D-BADGE suppression entry.",
                checked_page=True,
            ))
            continue

        if rule != "D-PLANNING":
            errors.append(Finding(
                repository=repository,
                file=config_path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Limit suppressions to exact 40-character SHA matches on D-PLANNING.",
                checked_page=True,
            ))
            continue

        if not relative_file(file_path):
            errors.append(Finding(
                repository=repository,
                file=config_path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Use a repository-relative POSIX path in each suppression entry.",
                checked_page=True,
            ))
            continue

        if not isinstance(match, str) or not SHA40_RE.fullmatch(match):
            errors.append(Finding(
                repository=repository,
                file=config_path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Restrict D-PLANNING suppressions to exact 40-character lowercase commit SHAs.",
                checked_page=True,
            ))
            continue

        if not isinstance(reason, str) or not reason.strip():
            errors.append(Finding(
                repository=repository,
                file=config_path,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Provide a non-empty reason for each D-PLANNING suppression.",
                checked_page=True,
            ))
            continue

        valid.append(Suppression(file=file_path, rule=rule, match=match, reason=reason.strip()))

    return tuple(valid), tuple(errors)


def _parse_ci_config(
    tree: GitTree,
    repo_name: str,
    ci_cfg: str,
    default_profile: str,
    extra_findings: list[Finding],
) -> RepoConfig:
    findings = list(extra_findings)
    if ci_cfg not in tree.files:
        return RepoConfig(None, "warn", default_profile, (), tuple(findings))
    try:
        data = json.loads(tree.read(ci_cfg))
    except json.JSONDecodeError:
        findings.append(Finding(
            repository=repo_name,
            file=ci_cfg,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Fix invalid JSON syntax in .github/hexalith-ci.json.",
            checked_page=True,
        ))
        return RepoConfig(ci_cfg, "warn", default_profile, (), tuple(findings))
    if not isinstance(data, dict):
        findings.append(Finding(
            repository=repo_name,
            file=ci_cfg,
            line=1,
            rule="D-ENFORCEMENT",
            level="fail",
            hint="Use a JSON object as the root of .github/hexalith-ci.json.",
            checked_page=True,
        ))
        return RepoConfig(ci_cfg, "warn", default_profile, (), tuple(findings))

    mode = "warn"
    raw_suppressions: object = data.get("docsSuppressions", [])
    if "docs" in data and data["docs"] is not None:
        docs_section = data["docs"]
        if isinstance(docs_section, str):
            if docs_section in ("off", "warn", "fail"):
                mode = docs_section
            else:
                findings.append(Finding(
                    repository=repo_name,
                    file=ci_cfg,
                    line=1,
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint="Set docs mode to off, warn, or fail in .github/hexalith-ci.json.",
                    checked_page=True,
                ))
        elif isinstance(docs_section, dict):
            if "mode" in docs_section and docs_section["mode"] is not None:
                if docs_section["mode"] in ("off", "warn", "fail"):
                    mode = docs_section["mode"]
                else:
                    findings.append(Finding(
                        repository=repo_name,
                        file=ci_cfg,
                        line=1,
                        rule="D-ENFORCEMENT",
                        level="fail",
                        hint="Set docs mode to off, warn, or fail in .github/hexalith-ci.json.",
                        checked_page=True,
                    ))
            if "suppressions" in docs_section:
                raw_suppressions = docs_section["suppressions"]
        else:
            findings.append(Finding(
                repository=repo_name,
                file=ci_cfg,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Set docs mode to off, warn, or fail in .github/hexalith-ci.json.",
                checked_page=True,
            ))

    suppressions, supp_errors = validate_suppressions(repo_name, ci_cfg, raw_suppressions)
    findings.extend(supp_errors)
    return RepoConfig(ci_cfg, mode, default_profile, suppressions, tuple(findings))


def load_repo_config(
    tree: GitTree,
    repo_name: str,
    *,
    ci_owner_target: str | None = None,
) -> RepoConfig:
    """Load committed mode, page profile, and suppressions from a pinned repository tree."""
    default_profile = "hub" if repo_name == DOCS else ("org" if repo_name == ORG_REPO_NAME else "module")
    docs_cfg = ".github/hexalith-docs.json"
    ci_cfg = ".github/hexalith-ci.json"

    if ci_owner_target == "CiCd":
        extra: list[Finding] = []
        if docs_cfg in tree.files:
            extra.append(Finding(
                repository=repo_name,
                file=docs_cfg,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Remove .github/hexalith-docs.json because Hexalith.CiCd manages documentation settings.",
                checked_page=True,
            ))
        return _parse_ci_config(tree, repo_name, ci_cfg, default_profile, extra)

    if docs_cfg in tree.files:
        try:
            data = json.loads(tree.read(docs_cfg))
        except json.JSONDecodeError:
            return RepoConfig(
                config_path=docs_cfg,
                mode="warn",
                profile=default_profile,
                suppressions=(),
                findings=(Finding(
                    repository=repo_name,
                    file=docs_cfg,
                    line=1,
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint="Fix invalid JSON syntax in .github/hexalith-docs.json.",
                    checked_page=True,
                ),),
            )
        if not isinstance(data, dict):
            return RepoConfig(
                config_path=docs_cfg,
                mode="warn",
                profile=default_profile,
                suppressions=(),
                findings=(Finding(
                    repository=repo_name,
                    file=docs_cfg,
                    line=1,
                    rule="D-ENFORCEMENT",
                    level="fail",
                    hint="Use a JSON object as the root of .github/hexalith-docs.json.",
                    checked_page=True,
                ),),
            )
        findings: list[Finding] = []
        mode = data.get("mode", "warn")
        if mode not in ("warn", "fail"):
            findings.append(Finding(
                repository=repo_name,
                file=docs_cfg,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Set mode to warn or fail in .github/hexalith-docs.json.",
                checked_page=True,
            ))
            mode = "warn"
        profile = data.get("profile", default_profile)
        if profile not in VALID_PROFILES:
            findings.append(Finding(
                repository=repo_name,
                file=docs_cfg,
                line=1,
                rule="D-ENFORCEMENT",
                level="fail",
                hint="Set profile to module, hub, or org in .github/hexalith-docs.json.",
                checked_page=True,
            ))
            profile = default_profile
        raw_suppressions = data.get("suppressions", [])
        suppressions, supp_errors = validate_suppressions(repo_name, docs_cfg, raw_suppressions)
        findings.extend(supp_errors)
        return RepoConfig(docs_cfg, mode, profile, suppressions, tuple(findings))

    return _parse_ci_config(tree, repo_name, ci_cfg, default_profile, [])


def apply_suppressions(
    findings: list[Finding],
    suppressions: tuple[Suppression, ...],
) -> tuple[list[Finding], int]:
    """Filter findings suppressed by valid exact-SHA D-PLANNING suppressions."""
    allowed = {(s.file, s.rule, s.match) for s in suppressions if s.rule == "D-PLANNING"}
    kept: list[Finding] = []
    suppressed = 0
    for finding in findings:
        if (
            finding.rule == "D-PLANNING"
            and finding.match_text is not None
            and (finding.file, finding.rule, finding.match_text) in allowed
        ):
            suppressed += 1
            continue
        kept.append(finding)
    return kept, suppressed


def scan_planning_findings(
    repository: str,
    file_path: str,
    markdown: str,
    *,
    checked_page: bool,
) -> list[Finding]:
    """Scan visible Markdown lines for candidate D-PLANNING patterns."""
    level = "fail" if checked_page else "report"
    found: list[Finding] = []
    for lineno, line in enumerate(visible_lines(markdown), 1):
        if not line:
            continue
        for pattern_name, pattern in PLANNING_PATTERNS:
            for match in pattern.finditer(line):
                found.append(Finding(
                    repository=repository,
                    file=file_path,
                    line=lineno,
                    rule="D-PLANNING",
                    level=level,
                    hint=PLANNING_HINTS[pattern_name],
                    checked_page=checked_page,
                    match_text=match.group(0),
                ))
    return found


def check_registry_rules(
    repo_name: str,
    row: dict[str, object],
    tree: GitTree,
) -> list[Finding]:
    """Check registry-backed D-README, D-IDENTITY, D-QUICKSTART, D-PACKAGE, and D-BADGE rules."""
    findings: list[Finding] = []
    if "README.md" not in tree.files:
        findings.append(Finding(
            repository=repo_name,
            file="README.md",
            line=1,
            rule="D-README",
            level="fail",
            hint="Add a readable root README.md at the repository root.",
            checked_page=True,
        ))
        return findings

    if ".github/README.md" in tree.files:
        findings.append(Finding(
            repository=repo_name,
            file=".github/README.md",
            line=1,
            rule="D-README",
            level="report",
            hint="Remove .github/README.md so GitHub displays the repository root README.md.",
            checked_page=False,
        ))

    readme_text = tree.read("README.md")
    visible_readme = "\n".join(visible_lines(readme_text))
    normalized_readme = re.sub(r"\s+", " ", visible_readme)

    description = str(row["description"]).strip()
    if description and description not in visible_readme and description not in normalized_readme:
        level = "fail" if row.get("descriptionStatus") == "confirmed" else "report"
        findings.append(Finding(
            repository=repo_name,
            file="README.md",
            line=1,
            rule="D-IDENTITY",
            level=level,
            hint="Include the registry description verbatim in README.md.",
            checked_page=True,
        ))

    # Quickstart headings under ## Quickstart.
    expected_blocks = list(row.get("quickstarts", [])) or ["Start here"]
    quickstart_match = re.search(
        r"^## Quickstart[ \t]*\n(.*?)(?=^## |\Z)",
        navigation(readme_text),
        re.M | re.S,
    )
    if not quickstart_match:
        findings.append(Finding(
            repository=repo_name,
            file="README.md",
            line=1,
            rule="D-QUICKSTART",
            level="report",
            hint="Add a Quickstart section matching the module registry block order.",
            checked_page=True,
        ))
    else:
        found_blocks = re.findall(r"^### ([^\n]+)$", quickstart_match.group(1), re.M)
        found_blocks = [block.strip() for block in found_blocks]
        required_blocks = [b for b in expected_blocks if b != "Run it"]
        present_expected = [b for b in found_blocks if b in expected_blocks]
        expected_order = [b for b in expected_blocks if b in present_expected]
        if present_expected != expected_order:
            findings.append(Finding(
                repository=repo_name,
                file="README.md",
                line=1,
                rule="D-QUICKSTART",
                level="fail",
                hint="Order Quickstart subsections to match the module registry.",
                checked_page=True,
            ))
        elif any(block not in found_blocks for block in required_blocks):
            findings.append(Finding(
                repository=repo_name,
                file="README.md",
                line=1,
                rule="D-QUICKSTART",
                level="report",
                hint="Include the registry Quickstart subsections in README.md.",
                checked_page=True,
            ))

    # Package IDs and project READMEs.
    packages = row["packages"]
    package_ids = packages["ids"]
    if package_ids:
        missing_ids = [
            pkg for pkg in package_ids
            if not re.search(rf"(?<![A-Za-z0-9._-]){re.escape(pkg)}(?![A-Za-z0-9._-])", visible_readme)
        ]
        if missing_ids:
            findings.append(Finding(
                repository=repo_name,
                file="README.md",
                line=1,
                rule="D-PACKAGE",
                level="fail",
                hint=f"List every published package ID from the registry in README.md (missing {len(missing_ids)}).",
                checked_page=True,
            ))
    for project_readme in packages["projectReadmes"]:
        if project_readme not in tree.files or not tree.read(project_readme).strip():
            findings.append(Finding(
                repository=repo_name,
                file=project_readme,
                line=1,
                rule="D-PACKAGE",
                level="fail",
                hint="Provide a non-empty package README at the registered project path.",
                checked_page=True,
            ))

    # Badge workflow and Sonar key checks.
    badges = row["badges"]
    configured_workflow = badges.get("workflow")
    configured_sonar = badges.get("sonarKey")
    workflow_files = {
        PurePosixPath(p).name
        for p in tree.files
        if PurePosixPath(p).parent == PurePosixPath(".github/workflows") and p.endswith((".yml", ".yaml"))
    }
    expected_repo_slug = f"Hexalith/{repo_name}".casefold()

    for lineno, line in enumerate(visible_lines(readme_text), 1):
        if not line or line.startswith(("    ", "\t")):
            continue
        cleaned = strip_inline_code(line)
        for match in WORKFLOW_BADGE_RE.finditer(cleaned):
            badge_repo = match.group(1)
            workflow_name = unquote(match.group(2))
            if badge_repo.casefold() != expected_repo_slug:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=lineno,
                    rule="D-BADGE",
                    level="fail",
                    hint="Target this repository's own workflow in the CI badge.",
                    checked_page=True,
                ))
            elif workflow_name not in workflow_files or (
                configured_workflow is not None and workflow_name != configured_workflow
            ):
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=lineno,
                    rule="D-BADGE",
                    level="fail",
                    hint="Point the CI workflow badge at the repository's configured workflow file.",
                    checked_page=True,
                ))
        for match in SONAR_BADGE_RE.finditer(cleaned):
            url = match.group(0)
            proj_match = SONAR_PROJECT_RE.search(url)
            project_key = unquote(proj_match.group(1)) if proj_match else None
            if configured_sonar is None:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=lineno,
                    rule="D-BADGE",
                    level="fail",
                    hint="Remove SonarQube Cloud badges until the registry sets sonarKey.",
                    checked_page=True,
                ))
            elif project_key != configured_sonar:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=lineno,
                    rule="D-BADGE",
                    level="fail",
                    hint="Use the exact registry sonarKey in SonarQube Cloud badge URLs.",
                    checked_page=True,
                ))

    return findings


class TreeResolver:
    """Lazily open and cache immutable pinned GitTrees and heading slugs offline."""

    def __init__(
        self,
        root: Path,
        pins: dict[str, str],
        *,
        org_repo_sha: str | None = None,
        org_repo_path: Path | None = None,
        trees: dict[str, GitTree] | None = None,
    ):
        self.root = root.resolve()
        self.pins = dict(pins)
        self.pins_folded = {name.casefold(): name for name in pins}
        self.org_repo_sha = org_repo_sha
        self.org_repo_path = org_repo_path
        self._trees: dict[str, GitTree | None] = dict(trees or {})
        self._slugs: dict[tuple[str, str], set[str]] = {}
        self._line_counts: dict[tuple[str, str], int] = {}

    def get_tree(self, name: str) -> tuple[str | None, GitTree | None, str | None]:
        """Return (canonical_name, GitTree, error_hint) for a Hexalith repository."""
        if name.casefold() == ORG_REPO_NAME:
            if ORG_REPO_NAME in self._trees:
                tree = self._trees[ORG_REPO_NAME]
                if tree is None:
                    return ORG_REPO_NAME, None, (
                        "Provide a valid pinned Hexalith/.github revision and local checkout."
                    )
                return ORG_REPO_NAME, tree, None
            if not self.org_repo_sha or not self.org_repo_path:
                return ORG_REPO_NAME, None, (
                    "Provide --org-repo-sha and --org-repo-path to verify links to Hexalith/.github."
                )
            try:
                tree = open_tree(self.org_repo_path, self.org_repo_sha)
            except (OSError, ValueError):
                self._trees[ORG_REPO_NAME] = None
                return ORG_REPO_NAME, None, (
                    "Provide a valid pinned Hexalith/.github revision and local checkout."
                )
            self._trees[ORG_REPO_NAME] = tree
            return ORG_REPO_NAME, tree, None

        canonical = self.pins_folded.get(name.casefold())
        if canonical is None:
            return None, None, "Link only to pinned Hexalith repositories."
        if canonical not in self._trees:
            try:
                self._trees[canonical] = open_tree(repo_path(self.root, canonical), self.pins[canonical])
            except (OSError, ValueError):
                self._trees[canonical] = None
        tree = self._trees[canonical]
        if tree is None:
            return canonical, None, "Initialize the pinned target repository to verify cross-repository links."
        return canonical, tree, None

    def slugs_for(self, repo_name: str, tree: GitTree, path: str) -> set[str]:
        key = (repo_name, path)
        if key not in self._slugs:
            content = tree.read(path)
            self._slugs[key] = heading_slugs(content)
            self._line_counts[key] = len(content.splitlines())
        return self._slugs[key]

    def line_count_for(self, repo_name: str, tree: GitTree, path: str) -> int:
        key = (repo_name, path)
        if key not in self._line_counts:
            self.slugs_for(repo_name, tree, path)
        return self._line_counts[key]


def check_fragment(
    resolver: TreeResolver,
    target_repo: str,
    target_tree: GitTree,
    target_path: str,
    fragment: str,
) -> bool:
    """Return True if fragment resolves against target_path in target_tree."""
    if not fragment:
        return True
    line_match = LINE_ANCHOR_RE.fullmatch(fragment)
    if line_match:
        total_lines = resolver.line_count_for(target_repo, target_tree, target_path)
        start = int(line_match.group(1))
        end = int(line_match.group(2)) if line_match.group(2) else start
        return 1 <= start <= end <= total_lines
    if not target_path.lower().endswith(".md"):
        return True
    slugs = resolver.slugs_for(target_repo, target_tree, target_path)
    return fragment.lower() in slugs


def path_exists_in_tree(tree: GitTree, path: str, *, allow_dir: bool) -> bool:
    if not path:
        return allow_dir
    if path in tree.files:
        return True
    if allow_dir:
        prefix = path.rstrip("/") + "/"
        return any(entry.startswith(prefix) for entry in tree.files)
    return False


def check_links_in_file(
    resolver: TreeResolver,
    repo_name: str,
    tree: GitTree,
    file_path: str,
    markdown: str,
    *,
    checked_page: bool,
) -> list[Finding]:
    """Check repo-local and cross-repo Hexalith links and heading slugs offline."""
    level = "fail" if checked_page else "report"
    findings: list[Finding] = []

    for lineno, raw_url, _is_image in extract_links(markdown):
        if not raw_url:
            continue
        lower = raw_url.lower()
        if lower.startswith(("mailto:", "tel:", "javascript:")):
            continue

        # In-page fragment link.
        if raw_url.startswith("#"):
            fragment = unquote(raw_url[1:])
            if fragment and not check_fragment(resolver, repo_name, tree, file_path, fragment):
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-LINK",
                    level=level,
                    hint="Update the in-page link fragment to match an existing heading slug.",
                    checked_page=checked_page,
                ))
            continue

        # Cross-repo or self GitHub file/tree/raw link.
        hex_link = parse_hexalith_file_url(raw_url)
        if hex_link is not None:
            target_repo, kind, ref, rel_path, fragment = hex_link
            if ref != "main":
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-LINK",
                    level=level,
                    hint="Use the main branch reference in Hexalith repository file links.",
                    checked_page=checked_page,
                ))
                continue
            canonical, target_tree, error_hint = resolver.get_tree(target_repo)
            if target_tree is None or canonical is None:
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-LINK",
                    level=level,
                    hint=error_hint or "Target a pinned Hexalith repository in cross-repository links.",
                    checked_page=checked_page,
                ))
                continue
            normalized = rel_path.strip("/")
            allow_dir = kind == "tree"
            if not path_exists_in_tree(target_tree, normalized, allow_dir=allow_dir):
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-LINK",
                    level=level,
                    hint="Fix the broken target path in the Hexalith repository link.",
                    checked_page=checked_page,
                ))
                continue
            if fragment and normalized in target_tree.files:
                if not check_fragment(resolver, canonical, target_tree, normalized, fragment):
                    findings.append(Finding(
                        repository=repo_name,
                        file=file_path,
                        line=lineno,
                        rule="D-LINK",
                        level=level,
                        hint="Update the cross-repository link fragment to match an existing heading slug.",
                        checked_page=checked_page,
                    ))
            continue

        # Skip external URLs (handled by scripts/live_link_check.py).
        if "://" in raw_url:
            continue

        # Repo-local relative path link (with optional fragment).
        base_part, _, frag_part = raw_url.partition("#")
        base_part = base_part.split("?", 1)[0]
        fragment = unquote(frag_part)
        resolved = resolve_relative_path(file_path, base_part)
        if resolved is None or not path_exists_in_tree(tree, resolved, allow_dir=True):
            findings.append(Finding(
                repository=repo_name,
                file=file_path,
                line=lineno,
                rule="D-LINK",
                level=level,
                hint="Fix the broken relative link path within this repository.",
                checked_page=checked_page,
            ))
            continue
        if fragment and resolved in tree.files:
            if not check_fragment(resolver, repo_name, tree, resolved, fragment):
                findings.append(Finding(
                    repository=repo_name,
                    file=file_path,
                    line=lineno,
                    rule="D-LINK",
                    level=level,
                    hint="Update the relative link fragment to match an existing heading slug.",
                    checked_page=checked_page,
                ))

    return findings


def check_repository(
    resolver: TreeResolver,
    row: dict[str, object],
    *,
    tree: GitTree | None = None,
) -> tuple[list[Finding], int, RepoConfig]:
    """Run paired checks on one repository and return (unsuppressed_findings, suppressed_count, config)."""
    repo_name = str(row["name"])
    if tree is None:
        _, tree, error_hint = resolver.get_tree(repo_name)
        if tree is None:
            raise ValueError(f"{repo_name}: {error_hint or 'missing pinned repository'}")

    config = load_repo_config(tree, repo_name, ci_owner_target=row.get("ciOwnerTarget"))
    raw_findings: list[Finding] = list(config.findings)
    raw_findings.extend(check_registry_rules(repo_name, row, tree))

    checked_pages, other_docs = checked_and_other_pages(tree, repo_name, config.profile)
    for page in sorted(checked_pages):
        content = tree.read(page)
        raw_findings.extend(scan_planning_findings(repo_name, page, content, checked_page=True))
        raw_findings.extend(check_links_in_file(resolver, repo_name, tree, page, content, checked_page=True))

    for page in sorted(other_docs):
        content = tree.read(page)
        raw_findings.extend(scan_planning_findings(repo_name, page, content, checked_page=False))
        raw_findings.extend(check_links_in_file(resolver, repo_name, tree, page, content, checked_page=False))

    unsuppressed, suppressed_count = apply_suppressions(raw_findings, config.suppressions)
    return unsuppressed, suppressed_count, config


def should_fail(findings: list[Finding], mode: str, repo_modes: dict[str, str] | None = None) -> bool:
    """Return True when the run should exit non-zero under the active enforcement mode."""
    if mode == "warn":
        return False
    for finding in findings:
        if finding.level != "fail" or not finding.checked_page:
            continue
        if mode == "fail":
            return True
        if mode == "config" and (repo_modes or {}).get(finding.repository, "warn") == "fail":
            return True
    return False


def run_paired_check(
    root: Path,
    registry: dict[str, object],
    *,
    repos: list[str] | None = None,
    mode: str = "warn",
    org_repo_sha: str | None = None,
    org_repo_path: Path | None = None,
    pins: dict[str, str] | None = None,
    trees: dict[str, GitTree] | None = None,
) -> tuple[list[Finding], int, dict[str, str]]:
    """Run paired Docs checks across selected repositories."""
    if org_repo_sha is not None and not SHA40_RE.fullmatch(org_repo_sha):
        raise ValueError("--org-repo-sha must be a 40-character lowercase hex SHA")
    if (org_repo_sha is None) != (org_repo_path is None):
        raise ValueError("--org-repo-sha and --org-repo-path must be provided together")

    active_pins = pins if pins is not None else source_pins(root)
    rows_by_name = {row["name"]: row for row in registry["modules"]}
    selected = repos if repos else sorted(rows_by_name)
    unknown = [name for name in selected if name not in rows_by_name]
    if unknown:
        raise ValueError(f"unknown repository in registry: {', '.join(unknown)}")

    resolver = TreeResolver(
        root,
        active_pins,
        org_repo_sha=org_repo_sha,
        org_repo_path=org_repo_path,
        trees=trees,
    )

    all_findings: list[Finding] = []
    total_suppressed = 0
    repo_modes: dict[str, str] = {}
    for name in selected:
        provided_tree = trees.get(name) if trees else None
        findings, suppressed, config = check_repository(resolver, rows_by_name[name], tree=provided_tree)
        all_findings.extend(findings)
        total_suppressed += suppressed
        repo_modes[name] = config.mode

    return all_findings, total_suppressed, repo_modes


def format_summary_line(findings: list[Finding], suppressed: int, mode: str) -> str:
    fail_count = sum(1 for f in findings if f.level == "fail")
    report_count = sum(1 for f in findings if f.level == "report")
    return (
        f"Docs paired check ({mode}): {len(findings)} finding(s) "
        f"({fail_count} fail, {report_count} report), {suppressed} suppressed"
    )


def write_summary(summary_path: Path, findings: list[Finding], suppressed: int, mode: str) -> None:
    records = [json.dumps(f.to_record(), ensure_ascii=True) for f in findings]
    headline = format_summary_line(findings, suppressed, mode)
    with summary_path.open("a", encoding="utf-8") as stream:
        print(f"### {headline}\n", file=stream)
        if records:
            print("<pre>" + html.escape("\n".join(records)) + "</pre>", file=stream)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Docs repository root")
    parser.add_argument("--registry", type=Path, default=None, help="alternate module registry path")
    parser.add_argument("--repo", action="append", dest="repos", help="check only the named repository (repeatable)")
    parser.add_argument("--mode", choices=VALID_MODES, default="warn", help="enforcement mode")
    parser.add_argument("--org-repo-sha", help="pinned 40-char commit SHA for Hexalith/.github")
    parser.add_argument("--org-repo-path", type=Path, help="local Git checkout path for Hexalith/.github")
    parser.add_argument("--summary", type=Path, help="append Markdown summary to this file")
    args = parser.parse_args(argv)

    registry_path = args.registry or (args.root / REGISTRY)
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        findings, suppressed, repo_modes = run_paired_check(
            args.root,
            registry,
            repos=args.repos,
            mode=args.mode,
            org_repo_sha=args.org_repo_sha,
            org_repo_path=args.org_repo_path,
        )
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    for finding in findings:
        print(json.dumps(finding.to_record(), ensure_ascii=True), flush=True)
    print(format_summary_line(findings, suppressed, args.mode), flush=True)
    if args.summary:
        write_summary(args.summary, findings, suppressed, args.mode)

    return 1 if should_fail(findings, args.mode, repo_modes) else 0


if __name__ == "__main__":
    raise SystemExit(main())
