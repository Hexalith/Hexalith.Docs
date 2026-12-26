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
from urllib.parse import parse_qs, unquote, urlsplit

from check_output import append_summary
from markdown_utils import (
    FencedBlock, INLINE_CODE_RE, PROMPT_PREFIX, VisibleLine, is_prompt, scan_markdown, visible_lines,
)
from registry_sources import (
    CI_CONFIG, DOCS, DocsWorkingTree, GitTree, cicd_adopted, docs_inputs, reject_symlinks, repo_path, source_pins,
)
from validate_registry import ROOT, navigation, relative_file

SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
MARKDOWN_LINK_RE = re.compile(r"(?<![\\])(!?)\[([^\[\]\n]*(?:\[[^\[\]\n]*\][^\[\]\n]*)*)\]\(([^)\n]+)\)")
MARKDOWN_LINK_PREFIX_RE = re.compile(r"(?<![\\])(!?)\[([^\[\]\n]*(?:\[[^\[\]\n]*\][^\[\]\n]*)*)\]\(")
NESTED_IMAGE_PREFIX_RE = re.compile(r"(?<![\\])!\[[^\[\]\n]*\]\(")
REF_DEF_RE = re.compile(r"^ {0,3}\[((?:\\.|[^\]\\])+)\]:[ \t]*<?([^\s>]+)>?")
AUTOLINK_RE = re.compile(r"<(https?://[^>\s]+)>")
ENTITY_RE = re.compile(r"&(?:#[xX][0-9a-fA-F]+|#\d+|[A-Za-z][A-Za-z0-9]+);")
HTML_ATTRIBUTES = r"""(?:[^>"']|"[^"]*"|'[^']*')*"""
HTML_TAG_RE = re.compile(rf"<(a|img)\b({HTML_ATTRIBUTES})>", re.I)
HTML_ATTRIBUTE_RE = re.compile(r"""\s+([^\s=/>]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""")
ANY_HTML_TAG_RE = re.compile(r"<[A-Za-z][^>]*>")
BARE_URL_RE = re.compile(r"(?<![A-Za-z0-9_])https?://[^\s<>\"'|]+")
WORKFLOW_BADGE_RE = re.compile(
    r"https://github\.com/([\w.-]+/[\w.-]+)/actions/workflows/([^/\s?#()<>]+)/badge\.svg(?:\?[^\s)\]>\"']*)?",
    re.IGNORECASE,
)
SONAR_BADGE_RE = re.compile(
    r"https://sonarcloud\.io/(?:api|images)/project_badges/[^\s)\]>\"']+",
    re.IGNORECASE,
)
SONAR_PROJECT_RE = re.compile(r"(?:[?&])project=([^&\s)\]>\"']+)", re.IGNORECASE)
LINKED_IMAGE_RE = re.compile(r"(?<![\\])\[!\[([^\[\]\n]*)\]\(([^)\n]+)\)\]\(([^)\n]+)\)")
REF_LINKED_REF_IMAGE_RE = re.compile(r"(?<![\\])\[(!\[([^\[\]\n]*)\](?:\[([^\[\]\n]*)\])?)\]\[([^\[\]\n]*)\]")
REF_LINKED_INLINE_IMAGE_RE = re.compile(r"(?<![\\])\[(!\[([^\[\]\n]*)\]\(([^)\n]+)\))\]\[([^\[\]\n]*)\]")
INLINE_LINKED_REF_IMAGE_RE = re.compile(r"(?<![\\])\[!\[([^\[\]\n]*)\](?:\[([^\[\]\n]*)\])?\]\(([^)\n]+)\)")
SHORTCUT_LINKED_INLINE_IMAGE_RE = re.compile(r"(?<![\\])\[(!\[([^\[\]\n]*)\]\(([^)\n]+)\))\](?![\[(])")
SHORTCUT_LINKED_REF_IMAGE_RE = re.compile(r"(?<![\\])\[(!\[([^\[\]\n]*)\](?:\[([^\[\]\n]*)\])?)\](?![\[(])")
STANDALONE_IMAGE_RE = re.compile(r"(?<![\\])!\[([^\[\]\n]*)\]\(([^)\n]+)\)")
REF_STANDALONE_IMAGE_RE = re.compile(r"(?<![\\])!\[([^\[\]\n]*)\]\[([^\[\]\n]*)\]")
SHIELDS_WORKFLOW_BADGE_RE = re.compile(
    r"^/github/actions/workflow/status/([^/]+)/([^/]+)/([^/?#]+?)(?:\.svg)?$",
    re.IGNORECASE,
)
SHIELDS_NUGET_BADGE_RE = re.compile(
    r"^/nuget/(v|vpre|dt)/([^/?#]+?)(?:\.svg)?$",
    re.IGNORECASE,
)
SHIELDS_GITHUB_LICENSE_RE = re.compile(
    r"^/github/license/([^/]+)/([^/?#]+?)(?:\.svg)?$",
    re.IGNORECASE,
)
SHIELDS_STATIC_LICENSE_RE = re.compile(r"^/badge/license[-_].+", re.IGNORECASE)
DISALLOWED_BADGE_HOSTS = frozenset({
    "scan.coverity.com",
    "app.codacy.com",
    "api.codacy.com",
    "codacy.com",
    "codecov.io",
    "coveralls.io",
    "badgen.net",
    "badge.fury.io",
    "ci.appveyor.com",
    "circleci.com",
    "travis-ci.org",
    "travis-ci.com",
    "snyk.io",
    "deepsource.io",
    "lgtm.com",
})
DOMAIN_MODULE_RE = re.compile(r"\bdomain\s+modules?\b", re.IGNORECASE)
BUSINESS_MODULE_RE = re.compile(r"\bbusiness\s+modules?\b", re.IGNORECASE)
ASPIRE_RUN_RE = re.compile(r"\baspire\s+run\b", re.IGNORECASE)
ASPIRE_NEGATION_RE = re.compile(
    r"\b(?:only\s+(?:Hexalith\.)?Platform|never|do\s+not|don['\u2019]t|not\s+use)\b",
    re.IGNORECASE,
)
CONFINEMENT_CUE_RE = re.compile(
    r"\b(?:clone|container|workspace|inside\s+it|inside\s+the|only\s+in)\b",
    re.IGNORECASE,
)
SECRET_MENTION_RE = re.compile(
    r"\b(?:secret|secrets|credential|credentials|token|tokens|api[- ]?key|password|passwords|\.env)\b",
    re.IGNORECASE,
)
SECRET_SAFE_CUE_RE = re.compile(
    r"hidden\s+prompt|git[- ]?ignored|\.env\.local|without\s+credentials|never\s+print|"
    r"do\s+not\s+paste|omit\s+[^\n]{0,20}details",
    re.IGNORECASE,
)
SECRET_ACTION_RE = re.compile(
    r"\b(?:(?P<request>ask|asking|request|requesting)|paste|enter|entering|provide|providing|send|sending|share|sharing)\b",
    re.IGNORECASE,
)
SECRET_NEGATION_PREFIX_RE = re.compile(
    r"\b(?:never|do\s+not|don['’]t|without|not)\b[^.!?;:]{0,30}$", re.IGNORECASE,
)
CONFIRMATION_REQUEST_RE = re.compile(
    r"\s+(?:(?:in|via) (?:the )?chat,? )?(?:(?:the user|me|them) )?"
    r"(?:(?:for )?(?:a )?confirmation|(?:to )?confirm|whether)\b", re.I,
)
MAX_BADGES = 5
ALLOWED_SONAR_METRICS = frozenset({"alert_status", "coverage"})
MAX_PROMPT_LINES = 10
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
    category: str | None = None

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
class BadgeOccurrence:
    line: int
    image_url: str
    link_url: str | None
    alt: str


@dataclass(frozen=True)
class RepoConfig:
    config_path: str | None
    mode: str
    profile: str
    suppressions: tuple[Suppression, ...]
    findings: tuple[Finding, ...]


def open_tree(repo: Path, revision: str) -> GitTree:
    return GitTree(repo, revision, [])


def strip_inline_code(line: str) -> str:
    return INLINE_CODE_RE.sub(" ", line)


def decode_entities(text: str) -> str:
    """Only decode complete references, keeping bare ampersands in filenames."""
    def decode(match: re.Match[str]) -> str:
        value = match[0]
        if value.startswith("&#"):
            return html.unescape(value)
        return html.entities.html5.get(value[1:], value)

    return ENTITY_RE.sub(decode, text)


def html_tags(line: str):
    """Consume each quoted value in full, including attribute-like title text."""
    for tag in HTML_TAG_RE.finditer(line):
        attrs = {}
        for match in HTML_ATTRIBUTE_RE.finditer(tag[2]):
            value = next(value for value in match.groups()[1:] if value is not None)
            attrs.setdefault(match[1].lower(), decode_entities(value.strip()))
        yield tag, tag[1].lower(), attrs


def clean_link_destination(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        return decode_entities(target[1:target.index(">")].strip())
    parts = target.split(None, 1)
    return decode_entities(parts[0]) if parts else ""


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
            yield lineno, decode_entities(match.group(1)), False
        for tag, name, attrs in html_tags(cleaned):
            covered_spans.append((tag.start(), tag.end()))
            target = attrs.get("src" if name == "img" else "href")
            if target:
                yield lineno, target, name == "img"
        html_tag_spans = [(m.start(), m.end()) for m in ANY_HTML_TAG_RE.finditer(cleaned)]
        skip_spans = covered_spans + html_tag_spans
        for match in BARE_URL_RE.finditer(cleaned):
            if any(match.start() < end and match.end() > start for start, end in skip_spans):
                continue
            bare = _clean_bare_url(match.group(0))
            if bare and urlsplit(bare).netloc:
                yield lineno, decode_entities(bare), False


def slugify_heading(text: str) -> str:
    """Compute a GitHub-compatible heading slug."""
    cleaned = re.sub(r"<[^>]+>", "", text)
    cleaned = decode_entities(cleaned)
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
    for item in scan_markdown(markdown):
        if isinstance(item, FencedBlock):
            continue
        for _, name, attrs in html_tags(item.text):
            if name == "a":
                slugs.update(attrs[key].lower() for key in ("id", "name") if attrs.get(key))
        if not item.heading:
            continue
        base = slugify_heading(item.heading.title)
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
        if ref == "refs" and len(parts) >= 6 and parts[4] in ("heads", "tags"):
            ref = parts[5] if parts[4] == "heads" else "/".join(parts[3:6])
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
    ci_cfg = CI_CONFIG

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


def is_badge_image(url: str) -> bool:
    """Return True when url points to a status/metadata badge rather than a diagram or screenshot."""
    parsed = urlsplit(url)
    host = parsed.netloc.lower()
    path_lower = parsed.path.lower()
    if host in ("img.shields.io", "shields.io"):
        return True
    if ("/api/project_badges/" in path_lower or "/images/project_badges/" in path_lower
            or SHIELDS_WORKFLOW_BADGE_RE.match(path_lower) or SHIELDS_NUGET_BADGE_RE.match(path_lower)
            or SHIELDS_GITHUB_LICENSE_RE.match(path_lower) or SHIELDS_STATIC_LICENSE_RE.match(path_lower)):
        return True
    if host == "github.com" and "/actions/workflows/" in path_lower and path_lower.endswith("/badge.svg"):
        return True
    if host in DISALLOWED_BADGE_HOSTS:
        return True
    if host == "dev.azure.com" and "/_apis/build/status/" in path_lower:
        return True
    if path_lower.endswith("/badge.svg"):
        return True
    return False


def _normalize_ref_label(label: str) -> str:
    unescaped = re.sub(r"\\([\[\]])", r"\1", label)
    return re.sub(r"\s+", " ", unescaped.strip()).casefold()


def extract_badges(markdown: str) -> list[BadgeOccurrence]:
    """Extract badge image occurrences (inline/reference Markdown and HTML img) from visible lines."""
    visible = list(visible_lines(markdown))
    ref_defs: dict[str, str] = {}
    for line in visible:
        if not line or line.startswith(("    ", "\t")):
            continue
        cleaned = strip_inline_code(line)
        ref_match = REF_DEF_RE.match(cleaned)
        if ref_match:
            label = _normalize_ref_label(ref_match.group(1))
            dest = clean_link_destination(ref_match.group(2))
            if label and dest and label not in ref_defs:
                ref_defs[label] = dest

    def _resolve_ref(explicit_label: str, fallback_text: str) -> str | None:
        key = _normalize_ref_label(explicit_label or fallback_text)
        return ref_defs.get(key) if key else None

    def _resolve_outer_ref(explicit_label: str, inner_raw: str, alt_text: str) -> str | None:
        if explicit_label:
            return _resolve_ref(explicit_label, "")
        return _resolve_ref(inner_raw, "") or _resolve_ref("", alt_text)

    badges: list[BadgeOccurrence] = []
    for lineno, line in enumerate(visible, 1):
        if not line or line.startswith(("    ", "\t")):
            continue
        cleaned = strip_inline_code(line)
        if REF_DEF_RE.match(cleaned):
            continue
        line_hits: list[tuple[int, BadgeOccurrence]] = []
        covered: list[tuple[int, int]] = []

        def _overlaps(start: int, end: int) -> bool:
            return any(start < c_end and end > c_start for c_start, c_end in covered)

        for match in LINKED_IMAGE_RE.finditer(cleaned):
            covered.append((match.start(), match.end()))
            img_url = clean_link_destination(match.group(2))
            link_url = clean_link_destination(match.group(3)) or None
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, link_url, match.group(1))))

        for match in REF_LINKED_REF_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = _resolve_ref(match.group(3) or "", match.group(2))
            link_url = _resolve_outer_ref(match.group(4), match.group(1), match.group(2))
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, link_url, match.group(2))))

        for match in REF_LINKED_INLINE_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = clean_link_destination(match.group(3))
            link_url = _resolve_outer_ref(match.group(4), match.group(1), match.group(2))
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, link_url, match.group(2))))

        for match in INLINE_LINKED_REF_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = _resolve_ref(match.group(2) or "", match.group(1))
            link_url = clean_link_destination(match.group(3)) or None
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, link_url, match.group(1))))

        for match in SHORTCUT_LINKED_INLINE_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = clean_link_destination(match.group(3))
            link_url = _resolve_outer_ref("", match.group(1), match.group(2))
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, link_url, match.group(2))))

        for match in SHORTCUT_LINKED_REF_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = _resolve_ref(match.group(3) or "", match.group(2))
            link_url = _resolve_outer_ref("", match.group(1), match.group(2))
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, link_url, match.group(2))))

        for match in STANDALONE_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = clean_link_destination(match.group(2))
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, None, match.group(1))))

        for match in REF_STANDALONE_IMAGE_RE.finditer(cleaned):
            if _overlaps(match.start(), match.end()):
                continue
            covered.append((match.start(), match.end()))
            img_url = _resolve_ref(match.group(2), match.group(1))
            if img_url and is_badge_image(img_url):
                line_hits.append((match.start(), BadgeOccurrence(lineno, img_url, None, match.group(1))))

        anchor_end = None
        link_url = None
        for tag, name, attrs in html_tags(cleaned):
            if _overlaps(tag.start(), tag.end()):
                continue
            if name == "a":
                anchor_end = tag.end()
                link_url = attrs.get("href") or None
                continue
            img_url = attrs.get("src")
            if img_url and is_badge_image(img_url):
                linked = (anchor_end is not None and not cleaned[anchor_end:tag.start()].strip()
                          and cleaned[tag.end():].lstrip().lower().startswith("</a>"))
                line_hits.append((tag.start(), BadgeOccurrence(
                    lineno, img_url, link_url if linked else None, attrs.get("alt", ""),
                )))

        line_hits.sort(key=lambda item: item[0])
        badges.extend(occ for _, occ in line_hits)
    return badges


def _strip_yaml_comment(line: str) -> str:
    in_single = False
    in_double = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx]
    return line


def _parse_yaml_inline_list(raw: str) -> list[str]:
    inner = raw.strip()
    if inner.startswith("[") and inner.endswith("]"):
        inner = inner[1:-1]
    items: list[str] = []
    for part in inner.split(","):
        value = part.strip().strip("'\"")
        if value:
            items.append(value)
    return items


def _branch_glob_matches(pattern: str, branch: str) -> bool:
    regex_parts = ["^"]
    idx = 0
    length = len(pattern)
    while idx < length:
        if pattern[idx:idx + 3] == "**/":
            regex_parts.append("(?:.*/)?")
            idx += 3
        elif pattern[idx:idx + 2] == "**":
            regex_parts.append(".*")
            idx += 2
        elif pattern[idx] == "*":
            regex_parts.append("[^/]*")
            idx += 1
        elif pattern[idx] == "?":
            regex_parts.append("[^/]")
            idx += 1
        elif pattern[idx] == "[":
            close = pattern.find("]", idx + 1)
            if close != -1:
                body = pattern[idx + 1:close]
                if body.startswith("!"):
                    body = "^" + body[1:]
                regex_parts.append(f"[{body}]")
                idx = close + 1
            else:
                regex_parts.append(re.escape("["))
                idx += 1
        else:
            regex_parts.append(re.escape(pattern[idx]))
            idx += 1
    regex_parts.append("$")
    try:
        return re.fullmatch("".join(regex_parts), branch) is not None
    except re.error:
        return pattern == branch


def _branch_patterns_include(patterns: list[str], default_branch: str) -> bool:
    cleaned = [p for p in patterns if p]
    if not cleaned:
        return False
    has_positive = any(not p.startswith("!") for p in cleaned)
    included = not has_positive
    for pattern in cleaned:
        if pattern.startswith("!"):
            if _branch_glob_matches(pattern[1:], default_branch):
                included = False
        elif _branch_glob_matches(pattern, default_branch):
            included = True
    return included


def _extract_balanced_flow(raw: str, open_idx: int, open_ch: str, close_ch: str) -> str | None:
    depth = 0
    in_single = False
    in_double = False
    idx = open_idx
    while idx < len(raw):
        ch = raw[idx]
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "\\" and in_double:
            idx += 1
        elif not in_single and not in_double:
            if ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return raw[open_idx:idx + 1]
        idx += 1
    return None


def _collect_yaml_flow(
    lines: list[tuple[int, str]],
    start_idx: int,
    initial_text: str,
    open_ch: str,
    close_ch: str,
) -> str:
    combined = initial_text.strip()
    balanced = _extract_balanced_flow(combined, 0, open_ch, close_ch)
    if balanced is not None:
        return balanced
    parts = [combined]
    for _, text in lines[start_idx + 1:]:
        parts.append(text)
        joined = " ".join(parts)
        balanced = _extract_balanced_flow(joined, 0, open_ch, close_ch)
        if balanced is not None:
            return balanced
    return " ".join(parts)


def _parse_yaml_list_field(
    lines: list[tuple[int, str]],
    start_idx: int,
    field_indent: int,
    inline_value: str,
) -> list[str]:
    cleaned = inline_value.strip()
    if cleaned.startswith("["):
        return _parse_yaml_inline_list(_collect_yaml_flow(lines, start_idx, cleaned, "[", "]"))
    if cleaned:
        return [cleaned.strip("'\"")]
    if (
        start_idx + 1 < len(lines)
        and lines[start_idx + 1][0] > field_indent
        and lines[start_idx + 1][1].startswith("[")
    ):
        flow = _collect_yaml_flow(lines, start_idx + 1, lines[start_idx + 1][1], "[", "]")
        return _parse_yaml_inline_list(flow)
    values: list[str] = []
    idx = start_idx + 1
    while idx < len(lines):
        indent, text = lines[idx]
        if indent < field_indent or (indent == field_indent and not text.startswith("-")):
            break
        if text.startswith("-"):
            item = text[1:].strip().strip("'\"")
            if item:
                values.append(item)
        idx += 1
    return values


def _flow_push_runs_on_default_branch(push_flow: str, default_branch: str) -> bool:
    inner = push_flow[1:-1] if push_flow.startswith("{") and push_flow.endswith("}") else push_flow
    bi_match = re.search(r"(?:^|[{,\s])(?:'|\")?branches-ignore(?:'|\")?\s*:\s*(\[[^\]]*\]|[^,}]+)", inner)
    if bi_match:
        return not _branch_patterns_include(_parse_yaml_inline_list(bi_match.group(1)), default_branch)
    b_match = re.search(r"(?:^|[{,\s])(?:'|\")?branches(?:'|\")?\s*:\s*(\[[^\]]*\]|[^,}]+)", inner)
    if b_match:
        return _branch_patterns_include(_parse_yaml_inline_list(b_match.group(1)), default_branch)
    if re.search(r"\btags(?:-ignore)?\s*:", inner):
        return False
    return True


def workflow_runs_on_default_branch_push(yaml_text: str, default_branch: str = "main") -> bool:
    """Return True if the GitHub Actions workflow YAML triggers on default-branch push."""
    parsed_lines: list[tuple[int, str]] = []
    for raw_line in yaml_text.lstrip("\ufeff").splitlines():
        without_comment = _strip_yaml_comment(raw_line).rstrip()
        if not without_comment.strip():
            continue
        indent = len(without_comment) - len(without_comment.lstrip(" "))
        parsed_lines.append((indent, without_comment.strip()))

    on_idx = None
    on_inline = ""
    for idx, (indent, text) in enumerate(parsed_lines):
        if indent != 0:
            continue
        match = re.match(r"^(?:on|'on'|\"on\")\s*:(.*)$", text)
        if match:
            on_idx = idx
            on_inline = match.group(1).strip()
            break
    if on_idx is None:
        return False

    if on_inline:
        if on_inline.startswith("["):
            on_flow = _collect_yaml_flow(parsed_lines, on_idx, on_inline, "[", "]")
            return "push" in _parse_yaml_inline_list(on_flow)
        if on_inline.startswith("{"):
            on_flow = _collect_yaml_flow(parsed_lines, on_idx, on_inline, "{", "}")
            push_key = re.search(r"(?:^|[{,\s])(?:push|'push'|\"push\")\s*:", on_flow)
            if not push_key:
                return False
            rest = on_flow[push_key.end():].lstrip()
            if rest.startswith("{"):
                balanced = _extract_balanced_flow(rest, 0, "{", "}")
                if balanced is not None:
                    return _flow_push_runs_on_default_branch(balanced, default_branch)
            return True
        return on_inline.strip("'\"") == "push"

    on_children: list[tuple[int, str]] = []
    for indent, text in parsed_lines[on_idx + 1:]:
        if indent == 0:
            if not text.startswith("-") or (on_children and not on_children[0][1].startswith("-")):
                break
        on_children.append((indent, text))
    if not on_children:
        return False

    base_indent = min(indent for indent, _ in on_children)
    if all(text.startswith("-") for indent, text in on_children if indent == base_indent):
        items = [text[1:].strip().strip("'\"") for indent, text in on_children if indent == base_indent]
        return "push" in items

    push_idx = None
    push_inline = ""
    for idx, (indent, text) in enumerate(on_children):
        if indent != base_indent:
            continue
        match = re.match(r"^(?:push|'push'|\"push\")\s*:(.*)$", text)
        if match:
            push_idx = idx
            push_inline = match.group(1).strip()
            break
    if push_idx is None:
        return False

    if push_inline and push_inline not in ("{}", "null", "~"):
        if push_inline.startswith("{"):
            push_flow = _collect_yaml_flow(on_children, push_idx, push_inline, "{", "}")
            return _flow_push_runs_on_default_branch(push_flow, default_branch)
        return True

    push_children: list[tuple[int, str]] = []
    for indent, text in on_children[push_idx + 1:]:
        if indent <= base_indent:
            break
        push_children.append((indent, text))
    if not push_children:
        return True

    child_indent = min(indent for indent, _ in push_children)
    branches: list[str] | None = None
    branches_ignore: list[str] | None = None
    has_tags = False
    for idx, (indent, text) in enumerate(push_children):
        if indent != child_indent:
            continue
        key_match = re.match(r"^([A-Za-z0-9_-]+)\s*:(.*)$", text)
        if not key_match:
            continue
        key = key_match.group(1)
        val = key_match.group(2)
        if key == "branches":
            branches = _parse_yaml_list_field(push_children, idx, child_indent, val)
        elif key == "branches-ignore":
            branches_ignore = _parse_yaml_list_field(push_children, idx, child_indent, val)
        elif key in ("tags", "tags-ignore"):
            has_tags = True

    if branches is not None:
        return _branch_patterns_include(branches, default_branch)
    if branches_ignore is not None:
        return not _branch_patterns_include(branches_ignore, default_branch)
    if has_tags:
        return False
    return True


SONAR_ACTION_RE = re.compile(
    r"sonarsource/(?:sonarcloud-github-action|sonarqube-scan-action)@[^\s]+", re.I
)
SONAR_COMMAND_RE = re.compile(
    r"(?:dotnet\s+sonar-?scanner\s+(?:begin|end)|sonar-?scanner)(?:\s|$)", re.I
)


def _is_sonar_command(command: str) -> bool:
    return bool(SONAR_COMMAND_RE.match(command) and not re.search(
        r"\s(?:--?(?:version|help|v|h)|/\?)(?:\s|$)", command, re.I))


def _has_sonar_step(workflow: str) -> bool:
    """Recognize only direct uses/run fields of jobs.<job>.steps list entries."""
    parents: list[tuple[int, str]] = []
    step_indent = field_indent = run_indent = None
    for raw in workflow.lstrip("\ufeff").splitlines():
        line = _strip_yaml_comment(raw).rstrip()
        if not line:
            continue
        indent = len(line) - len(line.lstrip())
        text = line.strip()
        if run_indent is not None:
            if indent > run_indent:
                if _is_sonar_command(text):
                    return True
                continue
            run_indent = None

        # A YAML sequence may start at the same indentation as its key.
        while parents and indent <= parents[-1][0]:
            if parents[-1] == (indent, "steps") and text.startswith("- "):
                break
            parents.pop()
        if len(parents) != 3 or parents[0] != (0, "jobs") or parents[2][1] != "steps":
            step_indent = field_indent = None
            key, sep, value = text.partition(":")
            if sep and (not value or value.strip().startswith(("|", ">"))):
                parents.append((indent, key.strip("'\"")))
            continue

        if text.startswith("- ") and step_indent in (None, indent):
            step_indent = indent
            text = text[1:].lstrip()
            field_indent = len(line) - len(text)
        elif indent != field_indent:
            continue  # Ignore nested env, with and descriptive block scalars.

        key, _, value = text.partition(":")
        value = value.strip().strip("'\"")
        if key == "uses" and SONAR_ACTION_RE.fullmatch(value):
            return True
        if key == "run":
            if value.startswith(("|", ">")):
                run_indent = field_indent
            elif _is_sonar_command(value):
                return True
    return False


def has_admitted_sonar_workflow(tree: GitTree) -> bool:
    """Require a scan and default-branch push trigger in the same workflow."""
    for path in sorted(tree.files):
        if PurePosixPath(path).parent != PurePosixPath(".github/workflows") or not path.endswith((".yml", ".yaml")):
            continue
        workflow = tree.read(path)
        if workflow_runs_on_default_branch_push(workflow) and _has_sonar_step(workflow):
            return True
    return False


def _ci_link_matches(link_url: str, repo_name: str, workflow_name: str) -> bool:
    parsed = urlsplit(link_url)
    if parsed.scheme.lower() != "https" or parsed.netloc.lower() != "github.com":
        return False
    parts = [unquote(p) for p in parsed.path.split("/") if p]
    if len(parts) < 3 or parts[0].lower() != "hexalith" or parts[1].casefold() != repo_name.casefold():
        return False
    if parts[2].lower() != "actions":
        return False
    if len(parts) == 3:
        return True
    return len(parts) == 5 and parts[3].lower() == "workflows" and parts[4] == workflow_name


def _sonar_link_matches(link_url: str, sonar_key: str) -> bool:
    parsed = urlsplit(link_url)
    if parsed.scheme.lower() != "https" or parsed.netloc.lower() != "sonarcloud.io":
        return False
    link_qs = parse_qs(parsed.query)
    values = link_qs.get("id") or link_qs.get("project")
    return bool(values) and unquote(values[0]) == sonar_key


def _nuget_link_matches(link_url: str, package_id: str) -> bool:
    parsed = urlsplit(link_url)
    if parsed.scheme.lower() != "https" or parsed.netloc.lower() not in ("www.nuget.org", "nuget.org"):
        return False
    parts = [unquote(p) for p in parsed.path.split("/") if p]
    return len(parts) >= 2 and parts[0].lower() == "packages" and parts[1].casefold() == package_id.casefold()


def _license_link_matches(link_url: str, repo_name: str, license_file: str) -> bool:
    hex_link = parse_hexalith_file_url(link_url)
    if hex_link is not None and urlsplit(link_url).scheme == "https":
        target_repo, kind, ref, rel_path, _ = hex_link
        return (
            target_repo.casefold() == repo_name.casefold()
            and kind in ("blob", "raw")
            and ref == "main"
            and rel_path.strip("/") == license_file
        )
    return False


def check_badges(
    repo_name: str,
    row: dict[str, object],
    tree: GitTree,
    readme_text: str,
) -> list[Finding]:
    """Validate D-BADGE count limit, allowed set, and live-source traceability on root README.md."""
    findings: list[Finding] = []
    badges_cfg = row["badges"]
    configured_workflow = badges_cfg.get("workflow")
    configured_license = badges_cfg.get("licenseFile")
    configured_sonar = badges_cfg.get("sonarKey")
    managed = cicd_adopted(row, tree)
    package_ids = {str(pkg).casefold() for pkg in row["packages"]["ids"]}
    expected_repo_slug = f"Hexalith/{repo_name}".casefold()
    workflow_files = {
        PurePosixPath(p).name
        for p in tree.files
        if PurePosixPath(p).parent == PurePosixPath(".github/workflows") and p.endswith((".yml", ".yaml"))
    }
    sonar_admitted = has_admitted_sonar_workflow(tree)

    extracted = extract_badges(readme_text)
    for index, badge in enumerate(extracted, 1):
        if index > MAX_BADGES:
            findings.append(Finding(
                repository=repo_name,
                file="README.md",
                line=badge.line,
                rule="D-BADGE",
                level="fail",
                hint="Keep root README.md to at most five live badges.",
                checked_page=True,
            ))

        parsed = urlsplit(badge.image_url)
        host = parsed.netloc.lower()
        qs = parse_qs(parsed.query, keep_blank_values=True)

        if parsed.scheme != "https":
            findings.append(Finding(repo_name, "README.md", badge.line, "D-BADGE", "fail",
                                    "Use HTTPS for badge images."))
            continue

        # 1. GitHub Actions CI workflow badge (badge.svg or img.shields.io/github/actions/workflow/status/...).
        wf_repo: str | None = None
        wf_name: str | None = None
        gh_wf_match = WORKFLOW_BADGE_RE.fullmatch(badge.image_url)
        if gh_wf_match:
            wf_repo = gh_wf_match.group(1)
            wf_name = unquote(gh_wf_match.group(2))
        elif host == "img.shields.io":
            sh_wf_match = SHIELDS_WORKFLOW_BADGE_RE.match(parsed.path)
            if sh_wf_match:
                wf_repo = f"{unquote(sh_wf_match.group(1))}/{unquote(sh_wf_match.group(2))}"
                wf_name = unquote(sh_wf_match.group(3))

        if wf_repo is not None and wf_name is not None:
            branch_values = qs.get("branch")
            branch_param = branch_values[0] if branch_values else None
            if wf_repo.casefold() != expected_repo_slug:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Target this repository's own workflow in the CI badge.",
                    checked_page=True,
                ))
            elif branch_param is not None and branch_param != "main":
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Target the default branch (main) in the CI workflow badge.",
                    checked_page=True,
                ))
            elif managed and wf_name != "ci.yml":
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Use the CiCd-rendered ci.yml workflow in managed module CI badges.",
                    checked_page=True,
                ))
            elif wf_name not in workflow_files or configured_workflow is None or wf_name != configured_workflow:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Point the CI workflow badge at the repository's configured workflow file.",
                    checked_page=True,
                ))
            elif not workflow_runs_on_default_branch_push(tree.read(f".github/workflows/{wf_name}")):
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Target a CI workflow that runs on default-branch push events.",
                    checked_page=True,
                ))
            elif not badge.link_url or not _ci_link_matches(badge.link_url, repo_name, wf_name):
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Link the CI badge to this repository's GitHub Actions workflow page.",
                    checked_page=True,
                ))
            continue

        # 2. NuGet badge (img.shields.io/nuget/v/<pkg> only; reject vpre/dt/prereleases).
        if host == "img.shields.io":
            nuget_match = SHIELDS_NUGET_BADGE_RE.match(parsed.path)
            if nuget_match:
                nuget_kind = nuget_match.group(1).lower()
                pkg_id = unquote(nuget_match.group(2))
                lower_qs_keys = {k.lower() for k in qs}
                if nuget_kind != "v" or "include_prereleases" in lower_qs_keys:
                    findings.append(Finding(
                        repository=repo_name,
                        file="README.md",
                        line=badge.line,
                        rule="D-BADGE",
                        level="fail",
                        hint="Use a stable NuGet version badge (img.shields.io/nuget/v/<package>).",
                        checked_page=True,
                    ))
                elif not package_ids or pkg_id.casefold() not in package_ids:
                    findings.append(Finding(
                        repository=repo_name,
                        file="README.md",
                        line=badge.line,
                        rule="D-BADGE",
                        level="fail",
                        hint="Target a package ID from this repository's registry inventory in the NuGet badge.",
                        checked_page=True,
                    ))
                elif not badge.link_url or not _nuget_link_matches(badge.link_url, pkg_id):
                    findings.append(Finding(
                        repository=repo_name,
                        file="README.md",
                        line=badge.line,
                        rule="D-BADGE",
                        level="fail",
                        hint="Link the NuGet badge to the matching package page on nuget.org.",
                        checked_page=True,
                    ))
                continue

            # 3. License badge (img.shields.io/github/license/<owner>/<repo> or static License badge).
            gh_lic_match = SHIELDS_GITHUB_LICENSE_RE.match(parsed.path)
            static_lic_match = SHIELDS_STATIC_LICENSE_RE.match(parsed.path)
            if gh_lic_match or static_lic_match:
                if gh_lic_match:
                    lic_repo = f"{unquote(gh_lic_match.group(1))}/{unquote(gh_lic_match.group(2))}"
                    if lic_repo.casefold() != expected_repo_slug:
                        findings.append(Finding(
                            repository=repo_name,
                            file="README.md",
                            line=badge.line,
                            rule="D-BADGE",
                            level="fail",
                            hint="Target this repository in the license badge.",
                            checked_page=True,
                        ))
                        continue
                if not configured_license or configured_license not in tree.files:
                    findings.append(Finding(
                        repository=repo_name,
                        file="README.md",
                        line=badge.line,
                        rule="D-BADGE",
                        level="fail",
                        hint="Remove the license badge until the repository provides its configured license file.",
                        checked_page=True,
                    ))
                elif not badge.link_url or not _license_link_matches(badge.link_url, repo_name, str(configured_license)):
                    findings.append(Finding(
                        repository=repo_name,
                        file="README.md",
                        line=badge.line,
                        rule="D-BADGE",
                        level="fail",
                        hint="Link the license badge to this repository's configured license file.",
                        checked_page=True,
                    ))
                continue

        # 4. SonarQube Cloud badge (alert_status or coverage, matching sonarKey, and admitted workflow).
        if SONAR_BADGE_RE.fullmatch(badge.image_url):
            proj_values = qs.get("project")
            metric_values = qs.get("metric")
            project_key = unquote(proj_values[0]) if proj_values else None
            metric = unquote(metric_values[0]).lower() if metric_values else None
            if metric not in ALLOWED_SONAR_METRICS:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Limit SonarQube Cloud badges to quality gate (alert_status) and coverage metrics.",
                    checked_page=True,
                ))
            elif configured_sonar is None:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Remove SonarQube Cloud badges until the registry sets sonarKey.",
                    checked_page=True,
                ))
            elif project_key != configured_sonar:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Use the exact registry sonarKey in SonarQube Cloud badge URLs.",
                    checked_page=True,
                ))
            elif not sonar_admitted:
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Remove SonarQube Cloud badges until a repository workflow runs admitted SonarQube Cloud analysis.",
                    checked_page=True,
                ))
            elif not badge.link_url or not _sonar_link_matches(badge.link_url, str(configured_sonar)):
                findings.append(Finding(
                    repository=repo_name,
                    file="README.md",
                    line=badge.line,
                    rule="D-BADGE",
                    level="fail",
                    hint="Link the SonarQube Cloud badge to https://sonarcloud.io with the matching registry sonarKey.",
                    checked_page=True,
                ))
            continue

        # 5. Disallowed badge type or host.
        findings.append(Finding(
            repository=repo_name,
            file="README.md",
            line=badge.line,
            rule="D-BADGE",
            level="fail",
            hint="Remove disallowed badge; keep only CI, license, stable NuGet version, and admitted SonarQube Cloud badges.",
            checked_page=True,
        ))

    return findings


def check_vocabulary(
    repo_name: str,
    file_path: str,
    markdown: str,
    *,
    checked_page: bool,
) -> list[Finding]:
    """Report unmapped 'domain module' phrasing on checked pages (D-IDENTITY)."""
    paragraphs: list[list[tuple[int, str]]] = []
    current: list[tuple[int, str]] = []
    for item in scan_markdown(markdown):
        line = item.text if isinstance(item, VisibleLine) else ""
        hidden = not line.strip() or line.startswith(("    ", "\t"))
        heading = isinstance(item, VisibleLine) and item.heading
        if current and (hidden or heading or re.match(r"^ {0,3}(?:[-+*]|\d+[.)])\s", line)):
            paragraphs.append(current)
            current = []
        if heading:
            paragraphs.append([(item.line, line)])
        elif not hidden:
            current.append((item.line, line))
    if current:
        paragraphs.append(current)

    findings: list[Finding] = []
    for para in paragraphs:
        joined = "\n".join(text for _, text in para)
        if BUSINESS_MODULE_RE.search(joined):
            continue
        # Wrapped phrases belong to the line where the first word occurs.
        reported = set()
        for match in DOMAIN_MODULE_RE.finditer(joined):
            lineno = para[joined.count("\n", 0, match.start())][0]
            if lineno in reported:
                continue
            reported.add(lineno)
            findings.append(Finding(
                repository=repo_name,
                file=file_path,
                line=lineno,
                rule="D-IDENTITY",
                level="report",
                hint="Use 'business module' in public docs or pair 'domain module' with a 'business module' mapping.",
                category="vocabulary",
                checked_page=checked_page,
            ))
    return findings


def _has_unsafe_secret_instruction(content: str) -> bool:
    """Check wrapped clauses independently so a safe cue cannot excuse a chat request."""
    safe_storage = SECRET_SAFE_CUE_RE.search(content)
    for clause in re.split(r"[!?;]|\.(?=\s|$)|\n\s*\n|\bbut\b", content, flags=re.I):
        clause = " ".join(clause.split())
        mentions_secret = SECRET_MENTION_RE.search(clause)
        chat = re.search(r"\b(?:in|into|via) (?:the )?chat\b", clause, re.I)
        exempt = False
        for match in SECRET_ACTION_RE.finditer(clause):
            if SECRET_NEGATION_PREFIX_RE.search(clause[:match.start()]):
                exempt = True
                continue
            if match["request"]:
                if CONFIRMATION_REQUEST_RE.match(clause[match.end():]):
                    exempt = True
                    continue
                if not mentions_secret and not re.search(r"\b(?:values?|keys?|them|it)\b", clause, re.I):
                    continue
            if chat:
                return True
        if mentions_secret and not safe_storage and not exempt:
            return True
    return False


def _has_unnegated_aspire_run(content: str) -> bool:
    return any(
        ASPIRE_RUN_RE.search(line) and not ASPIRE_NEGATION_RE.search(line)
        for line in content.splitlines()
    )


def check_prompts_and_run_it(
    repo_name: str,
    file_path: str,
    markdown: str,
    *,
    checked_page: bool,
) -> list[Finding]:
    """Check quickstart prompt fences and Run it sections on checked pages (D-PROMPT, D-QUICKSTART)."""
    findings: list[Finding] = []
    fail_level = "fail" if checked_page else "report"

    def add(line: int, rule: str, hint: str, level: str = fail_level) -> None:
        category = "run-it" if rule == "D-QUICKSTART" else None
        findings.append(Finding(repo_name, file_path, line, rule, level, hint, checked_page, category=category))

    for item in scan_markdown(markdown):
        in_run_it = "run it" in item.sections
        if isinstance(item, VisibleLine):
            if (in_run_it and not item.heading and repo_name != "Hexalith.Platform"
                    and ASPIRE_RUN_RE.search(item.text) and not ASPIRE_NEGATION_RE.search(item.text)):
                add(item.line, "D-QUICKSTART",
                    "Replace aspire run with the pinned hexalith-module command outside Hexalith.Platform.")
            continue

        if not item.closed:
            add(item.line, "D-RENDER", "Close the code fence before the end of the page.")

        prompt = is_prompt(item)
        content = item.content
        if (in_run_it or prompt) and repo_name != "Hexalith.Platform" and _has_unnegated_aspire_run(content):
            add(item.line, "D-QUICKSTART",
                "Replace aspire run with the pinned hexalith-module command outside Hexalith.Platform.")
        if not prompt:
            continue
        if item.language != "text":
            add(item.line, "D-PROMPT", "Use a text fence for each quickstart prompt.")
        if item.first_nonempty != PROMPT_PREFIX:
            add(item.line, "D-PROMPT", f"Begin every quickstart prompt with '{PROMPT_PREFIX}'.")
        if len(content.rstrip().splitlines()) > MAX_PROMPT_LINES:
            add(item.line, "D-PROMPT", "Shorten the quickstart prompt to at most 10 lines by simplifying the setup command.")
        if not CONFINEMENT_CUE_RE.search(content):
            add(item.line, "D-PROMPT",
                "Add a confinement cue limiting prompt changes to the clone, workspace, or container.", "report")
        if _has_unsafe_secret_instruction(content):
            add(item.line, "D-PROMPT",
                "Direct readers to enter secrets in a hidden prompt or Git-ignored file without requesting values in chat.",
                "report")

    return findings


def check_registry_rules(
    repo_name: str,
    row: dict[str, object],
    tree: GitTree,
) -> list[Finding]:
    """Check registry-backed D-README, D-IDENTITY, D-QUICKSTART, D-PACKAGE, and D-BADGE rules."""
    findings: list[Finding] = []
    if ".github/README.md" in tree.files:
        findings.append(Finding(
            repository=repo_name,
            file=".github/README.md",
            line=1,
            rule="D-README",
            level="fail",
            hint="Remove .github/README.md so GitHub displays the repository root README.md.",
            checked_page=True,
        ))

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
            if not re.search(rf"(?<![A-Za-z0-9._-]){re.escape(pkg)}(?![A-Za-z0-9_-]|\.[A-Za-z0-9._-])", visible_readme)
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

    # Badge count, allowed set, workflow, NuGet, license, and Sonar checks.
    findings.extend(check_badges(repo_name, row, tree, readme_text))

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
    if isinstance(tree, DocsWorkingTree):
        reject_symlinks(tree.repo / path)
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
    mode: str = "warn",
) -> tuple[list[Finding], int, RepoConfig]:
    """Run paired checks on one repository and return (unsuppressed_findings, suppressed_count, config)."""
    repo_name = str(row["name"])
    if tree is None:
        _, tree, error_hint = resolver.get_tree(repo_name)
        if tree is None:
            raise ValueError(f"{repo_name}: {error_hint or 'missing pinned repository'}")

    config = load_repo_config(tree, repo_name, ci_owner_target=row.get("ciOwnerTarget"))
    raw_findings: list[Finding] = list(config.findings)
    if mode == "config" and config.mode == "off":
        return raw_findings, 0, config
    raw_findings.extend(check_registry_rules(repo_name, row, tree))

    checked_pages, other_docs = checked_and_other_pages(tree, repo_name, config.profile)
    for page in sorted(checked_pages) + sorted(other_docs):
        content = tree.read(page)
        checked = page in checked_pages
        raw_findings.extend(scan_planning_findings(repo_name, page, content, checked_page=checked))
        raw_findings.extend(check_links_in_file(resolver, repo_name, tree, page, content, checked_page=checked))
        if checked:
            raw_findings.extend(check_vocabulary(repo_name, page, content, checked_page=True))
        raw_findings.extend(check_prompts_and_run_it(repo_name, page, content, checked_page=checked))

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
    selected = list(dict.fromkeys(repos)) if repos else sorted(rows_by_name)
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
        findings, suppressed, config = check_repository(resolver, rows_by_name[name], tree=provided_tree, mode=mode)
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
    append_summary(summary_path, format_summary_line(findings, suppressed, mode),
                   (f.to_record() for f in findings))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Docs repository root")
    parser.add_argument("--registry", type=Path, default=None, help="alternate module registry path")
    parser.add_argument("--committed", action="store_true", help="read Docs from HEAD instead of the working tree")
    parser.add_argument("--repo", action="append", dest="repos", help="check only the named repository (repeatable)")
    parser.add_argument("--mode", choices=VALID_MODES, default="warn", help="enforcement mode")
    parser.add_argument("--org-repo-sha", help="pinned 40-char commit SHA for Hexalith/.github")
    parser.add_argument("--org-repo-path", type=Path, help="local Git checkout path for Hexalith/.github")
    parser.add_argument("--summary", type=Path, help="append Markdown summary to this file")
    args = parser.parse_args(argv)

    try:
        pins = source_pins(args.root)
        registry, docs = docs_inputs(args.root, pins, args.registry, committed=args.committed)
        findings, suppressed, repo_modes = run_paired_check(
            args.root,
            registry,
            repos=args.repos,
            mode=args.mode,
            org_repo_sha=args.org_repo_sha,
            org_repo_path=args.org_repo_path,
            pins=pins,
            trees={DOCS: docs},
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
