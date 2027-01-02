"""Check external links and badge images with deduplicated lychee v0.24.2 runs."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from docs_paired_check import (
    checked_and_other_pages,
    extract_links,
    load_repo_config,
    open_tree,
    repo_path,
)
from registry_sources import DOCS, GitTree, docs_inputs, source_pins
from validate_registry import ROOT

DEFAULT_ISSUE_TITLE = "Weekly documentation live-link report"
EXPECTED_LYCHEE_VERSION = "0.24.2"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1", "example.com", "example.org", "example.net"}
PLACEHOLDER_RE = re.compile(r"[<>{}]")
NEXT_LINK_RE = re.compile(r'<([^>]+)>;\s*rel="next"')


@dataclass(frozen=True)
class LinkSource:
    repository: str
    file: str
    line: int

    def label(self) -> str:
        return f"`{self.repository}:{self.file}:{self.line}`"


@dataclass(frozen=True)
class BrokenLink:
    url: str
    status: str
    sources: tuple[LinkSource, ...]


@dataclass(frozen=True)
class DriftEntry:
    repository: str
    pinned_sha: str
    live_sha: str | None
    status: str


def clean_external_url(raw_url: str, *, include_fragments: bool = False) -> str | None:
    """Return a canonicalized external HTTP(S) URL or None for local/placeholder links."""
    url = raw_url.strip()
    if not url or PLACEHOLDER_RE.search(url):
        return None
    parsed = urlsplit(url)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https") or not parsed.netloc:
        return None
    host = (parsed.hostname or "").lower()
    if not host or host in LOCAL_HOSTS or host.endswith(".local") or host.endswith(".invalid"):
        return None
    try:
        port = parsed.port
    except ValueError:
        return None
    host_part = f"[{host}]" if ":" in host else host
    netloc = f"{host_part}:{port}" if port is not None else host_part
    if parsed.username is not None:
        userinfo = parsed.username
        if parsed.password is not None:
            userinfo = f"{userinfo}:{parsed.password}"
        netloc = f"{userinfo}@{netloc}"
    path = parsed.path or "/"
    return urlunsplit((scheme, netloc, path, parsed.query, parsed.fragment if include_fragments else ""))


def collect_external_urls(
    root: Path,
    repos: list[str],
    pins: dict[str, str],
    *,
    trees: dict[str, GitTree] | None = None,
    ci_owners: dict[str, str | None] | None = None,
    include_fragments: bool = False,
) -> tuple[dict[str, list[LinkSource]], int, dict[str, int]]:
    """Extract and deduplicate external HTTP(S) URLs across checked pages offline.

    Returns (url_to_sources, raw_reference_count, suppressions_by_repo).
    """
    url_map: dict[str, list[LinkSource]] = defaultdict(list)
    raw_count = 0
    suppressions_by_repo: dict[str, int] = {}

    for name in dict.fromkeys(repos):
        if trees is not None and name in trees:
            tree = trees[name]
        else:
            tree = open_tree(repo_path(root, name), pins[name])
        config = load_repo_config(tree, name, ci_owner_target=(ci_owners or {}).get(name))
        suppressions_by_repo[name] = len(config.suppressions)
        checked_pages, _other = checked_and_other_pages(tree, name, config.profile)
        for page in sorted(checked_pages):
            content = tree.read(page)
            for lineno, raw_url, _is_image in extract_links(content):
                url = clean_external_url(raw_url, include_fragments=include_fragments)
                if url is None:
                    continue
                raw_count += 1
                url_map[url].append(LinkSource(repository=name, file=page, line=lineno))

    ordered: dict[str, list[LinkSource]] = {}
    for url in sorted(url_map):
        seen: set[LinkSource] = set()
        unique_sources: list[LinkSource] = []
        for source in sorted(url_map[url], key=lambda s: (s.repository, s.file, s.line)):
            if source not in seen:
                seen.add(source)
                unique_sources.append(source)
        ordered[url] = unique_sources
    return ordered, raw_count, suppressions_by_repo


def parse_lychee_json(
    payload: dict[str, object], url_map: dict[str, list[LinkSource]], *, include_fragments: bool = False
) -> list[BrokenLink]:
    """Map lychee JSON error/timeout entries back to deduplicated source locations."""
    failures: dict[str, str] = {}
    for map_key in ("error_map", "fail_map", "timeout_map"):
        section = payload.get(map_key)
        if not isinstance(section, dict):
            continue
        for entries in section.values():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                url = entry.get("url")
                if not isinstance(url, str):
                    continue
                canonical = clean_external_url(url, include_fragments=include_fragments) or url
                status_obj = entry.get("status")
                if isinstance(status_obj, dict):
                    text = str(status_obj.get("text") or "").strip()
                    code = status_obj.get("code")
                    details = str(status_obj.get("details") or "").strip()
                    if code is not None and text:
                        summary = f"HTTP {code} ({text})"
                    elif text:
                        summary = text
                    elif details:
                        summary = details
                    else:
                        summary = "Failed"
                else:
                    summary = str(status_obj or "Failed")
                failures[canonical] = summary

    broken: list[BrokenLink] = []
    for url in sorted(failures):
        sources = tuple(url_map.get(url, ()))
        broken.append(BrokenLink(url=url, status=failures[url], sources=sources))
    return broken


def run_lychee(
    url_map: dict[str, list[LinkSource]],
    *,
    lychee_bin: str = "lychee",
    timeout_seconds: int = 20,
    include_fragments: bool = False,
) -> tuple[list[BrokenLink], str]:
    """Run lychee on deduplicated URLs and return (broken_links, lychee_version)."""
    if not url_map:
        return [], EXPECTED_LYCHEE_VERSION

    try:
        version_proc = subprocess.run([lychee_bin, "--version"], capture_output=True, text=True, check=False)
    except FileNotFoundError as error:
        raise ValueError(f"lychee binary not found: {lychee_bin}") from error
    if version_proc.returncode != 0:
        raise ValueError(f"lychee --version failed: {version_proc.stderr.strip()}")
    version_text = version_proc.stdout.strip()
    if not re.fullmatch(rf"lychee v?{re.escape(EXPECTED_LYCHEE_VERSION)}", version_text):
        raise ValueError(f"expected lychee v{EXPECTED_LYCHEE_VERSION}, found {version_text!r}")

    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as handle:
        temp_path = Path(handle.name)
        for url in sorted(url_map):
            handle.write(url + "\n")

    try:
        proc = subprocess.run(
            [
                lychee_bin,
                "--format", "json",
                "--no-progress",
                "--timeout", str(timeout_seconds),
                *(["--include-fragments"] if include_fragments else []),
                str(temp_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    finally:
        temp_path.unlink(missing_ok=True)

    # lychee returns 0 on all-OK and 2 when one or more links fail.
    if proc.returncode not in (0, 2):
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit code {proc.returncode}"
        raise ValueError(f"lychee execution failed: {detail}")

    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as error:
        raise ValueError(f"lychee returned invalid JSON: {error}") from error

    if not isinstance(payload, dict):
        raise ValueError("lychee returned an invalid report")
    broken = parse_lychee_json(payload, url_map, include_fragments=include_fragments)
    if proc.returncode == 2 and not broken:
        raise ValueError("lychee reported failures without any link details")
    return broken, version_text


def repository_data(path: str, token: str | None, timeout: int = 15) -> dict:
    url = f"https://api.github.com/repos/Hexalith/{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Hexalith-Docs-Live-Link-Check",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPException as error:
        raise ValueError(f"incomplete GitHub API response for {path}") from error
    if not isinstance(payload, dict):
        raise ValueError(f"unexpected GitHub API response for {path}")
    return payload


def fetch_default_branch_sha(repo_name: str, *, token: str | None = None, timeout: int = 15) -> str:
    """Query GitHub API for the live main branch commit SHA of Hexalith/<repo_name>."""
    payload = repository_data(f"{repo_name}/git/ref/heads/main", token, timeout)
    obj = payload.get("object")
    sha = obj.get("sha") if isinstance(obj, dict) else None
    if not isinstance(sha, str) or len(sha) != 40:
        raise ValueError(f"unexpected GitHub API response for {repo_name}")
    return sha


def check_about(rows, token: str | None = None) -> dict[str, str]:
    """Compare public metadata without copying remote text into the weekly issue."""
    results = {}
    for row in rows:
        name = row["name"]
        if row["descriptionStatus"] != "confirmed" or row["categoryStatus"] != "confirmed":
            results[name] = "awaiting confirmation"
            continue
        try:
            data = repository_data(name, token)
        except (OSError, ValueError):
            results[name] = "unverified"
            continue
        topics = data.get("topics")
        if (data.get("full_name") != f"Hexalith/{name}" or "description" not in data
                or not isinstance(topics, list) or not all(isinstance(t, str) for t in topics)):
            results[name] = "unverified"
            continue
        differences = []
        if data["description"] != row["description"]:
            differences.append("description")
        category = f"hexalith-{row['category']}-module"
        categories = {"hexalith-technical-module", "hexalith-business-module"}.intersection(topics)
        if "hexalith" not in topics or categories != {category}:
            differences.append("topics")
        results[name] = ", ".join(differences) or "aligned"
    return results


def check_pin_drift(
    repos: list[str],
    pins: dict[str, str],
    *,
    token: str | None = None,
    fetcher=fetch_default_branch_sha,
) -> list[DriftEntry]:
    """Compare each pinned revision against the live GitHub main branch tip."""
    entries: list[DriftEntry] = []
    for name in repos:
        pinned = pins[name]
        try:
            live = fetcher(name, token=token)
        except (HTTPError, URLError, OSError, ValueError) as error:
            entries.append(DriftEntry(repository=name, pinned_sha=pinned, live_sha=None, status=f"error: {error}"))
            continue
        status = "aligned" if live == pinned else "drifted"
        entries.append(DriftEntry(repository=name, pinned_sha=pinned, live_sha=live, status=status))
    return entries


def format_markdown_report(
    *,
    title: str,
    docs_revision: str,
    repos: list[str],
    raw_url_count: int,
    unique_url_count: int,
    broken: list[BrokenLink],
    drift: list[DriftEntry] | None,
    suppressions_by_repo: dict[str, int],
    lychee_version: str | None = None,
    about: dict[str, str] | None = None,
) -> str:
    """Format the live-link check results as a Markdown report for a pinned GitHub issue."""
    total_suppressions = sum(suppressions_by_repo.values())
    drifted_count = sum(1 for item in (drift or []) if item.status == "drifted")
    drift_error_count = sum(1 for item in (drift or []) if item.status.startswith("error:"))

    lines = [
        f"# {title}",
        "",
        f"- **Docs revision:** `{docs_revision}`",
        f"- **Repositories checked:** {len(repos)}",
        f"- **URLs checked:** {unique_url_count} unique (deduplicated from {raw_url_count} references)",
        f"- **Broken destinations:** {len(broken)}",
        f"- **Active `D-PLANNING` suppressions:** {total_suppressions}",
    ]
    if lychee_version:
        lines.append(f"- **Link checker:** `{lychee_version}`")
    if drift is not None:
        lines.append(f"- **Default-branch pin drift:** {drifted_count} drifted, {drift_error_count} unreachable")

    lines.extend(["", "## Broken destinations", ""])
    if not broken:
        lines.append("No broken external destinations found.")
    else:
        lines.extend([
            "| URL | Status | Source repositories |",
            "| --- | --- | --- |",
        ])
        for item in broken:
            safe_url = item.url.replace("|", "%7C")
            safe_status = item.status.replace("|", "\\|").replace("\n", " ")
            src_list = ", ".join(s.label() for s in item.sources) or "unknown"
            lines.append(f"| `{safe_url}` | {safe_status} | {src_list} |")

    if drift is not None:
        lines.extend(["", "## Default-branch pin drift", ""])
        lines.extend([
            "| Repository | Pinned SHA | Live `main` SHA | Status |",
            "| --- | --- | --- | --- |",
        ])
        for item in drift:
            live_cell = f"`{item.live_sha}`" if item.live_sha else "—"
            safe_status = item.status.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {item.repository} | `{item.pinned_sha}` | {live_cell} | {safe_status} |")

    if about is not None:
        lines.extend(["", "## About descriptions and topics", "",
                      "| Repository | Differences or status |", "| --- | --- |"])
        lines.extend(f"| {name} | {status} |" for name, status in sorted(about.items()))

    lines.extend(["", "## Active suppressions", ""])
    nonzero = [(repo, count) for repo, count in sorted(suppressions_by_repo.items()) if count]
    if not nonzero:
        lines.append("0 active suppressions across checked repositories.")
    else:
        lines.extend([
            "| Repository | Suppressions |",
            "| --- | ---: |",
        ])
        for repo, count in nonzero:
            lines.append(f"| {repo} | {count} |")

    return "\n".join(lines).rstrip() + "\n"


def update_pinned_issue(
    target_repo: str,
    title: str,
    body: str,
    *,
    token: str | None = None,
    timeout: int = 20,
) -> str:
    """Create or update the pinned GitHub issue with the weekly report."""
    api_token = token or os.environ.get("GITHUB_TOKEN")
    if not api_token:
        raise ValueError("GITHUB_TOKEN is required to update the pinned report issue")

    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
        "User-Agent": "Hexalith-Docs-Live-Link-Check",
    }
    issues_url = f"https://api.github.com/repos/{target_repo}/issues"
    page = 1
    next_url: str | None = f"{issues_url}?{urlencode({'state': 'open', 'per_page': 100, 'page': page})}"
    existing = None
    while next_url is not None:
        with urlopen(Request(next_url, headers=headers), timeout=timeout) as response:
            issues = json.loads(response.read().decode("utf-8"))
            headers_obj = getattr(response, "headers", None)
            link_header = headers_obj.get("Link") if headers_obj else None
        if not isinstance(issues, list) or not all(isinstance(issue, dict) for issue in issues):
            raise ValueError("unexpected GitHub issue listing")
        existing = next(
            (issue for issue in issues if issue.get("title") == title and "pull_request" not in issue), None
        )
        if existing is not None:
            break
        next_match = NEXT_LINK_RE.search(link_header or "")
        if next_match:
            next_url = next_match.group(1)
        elif link_header is None and len(issues) >= 100:
            page += 1
            next_url = f"{issues_url}?{urlencode({'state': 'open', 'per_page': 100, 'page': page})}"
        else:
            next_url = None
    payload = json.dumps({"title": title, "body": body}).encode("utf-8")
    if existing is not None:
        number = existing.get("number")
        if not isinstance(number, int):
            raise ValueError("missing GitHub issue number")
        req = Request(f"{issues_url}/{number}", data=payload, headers=headers, method="PATCH")
    else:
        req = Request(issues_url, data=payload, headers=headers, method="POST")

    with urlopen(req, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not isinstance(result, dict) or not (result.get("html_url") or result.get("url")):
        raise ValueError("missing GitHub issue URL")
    return result.get("html_url") or result["url"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Docs repository root")
    parser.add_argument("--registry", type=Path, default=None, help="alternate module registry path")
    parser.add_argument("--repo", action="append", dest="repos", help="check a single repository (repeatable)")
    parser.add_argument("--weekly", action="store_true", help="check all 21 repositories with pin-drift report")
    parser.add_argument("--dry-run", action="store_true", help="extract and print deduplicated URLs offline")
    parser.add_argument("--include-fragments", action="store_true", help="preserve and check URL fragments")
    parser.add_argument("--lychee", default="lychee", help="path to lychee v0.24.2 executable")
    parser.add_argument("--skip-drift", action="store_true", help="skip live pin and About metadata queries")
    parser.add_argument("--output", type=Path, help="write Markdown report to this path")
    parser.add_argument("--summary", type=Path, help="append Markdown report to this summary file")
    parser.add_argument("--update-issue", help="update or create the pinned report issue in owner/repo")
    parser.add_argument("--issue-title", default=DEFAULT_ISSUE_TITLE, help="title of the pinned report issue")
    args = parser.parse_args(argv)

    try:
        pins = source_pins(args.root)
        registry, docs = docs_inputs(args.root, pins, args.registry, committed=True)
        known_repos = sorted(row["name"] for row in registry["modules"])
        ci_owners = {row["name"]: row.get("ciOwnerTarget") for row in registry["modules"]}
        if args.repos:
            unknown = [name for name in args.repos if name not in known_repos]
            if unknown:
                raise ValueError(f"unknown repository in registry: {', '.join(unknown)}")
            selected = list(dict.fromkeys(args.repos))
        else:
            selected = known_repos

        url_map, raw_count, suppressions_by_repo = collect_external_urls(
            args.root, selected, pins, ci_owners=ci_owners, trees={DOCS: docs}, include_fragments=args.include_fragments
        )

        if args.dry_run:
            for url, sources in url_map.items():
                repo_names = sorted({s.repository for s in sources})
                print(f"{url}  # {', '.join(repo_names)} ({len(sources)})")
            print(
                f"Dry run: {len(url_map)} unique URL(s) deduplicated from {raw_count} reference(s) "
                f"across {len(selected)} repository(ies)"
            )
            return 0

        broken, version_text = run_lychee(url_map, lychee_bin=args.lychee, include_fragments=args.include_fragments)
        token = os.environ.get("GITHUB_TOKEN")
        drift = None
        about = None
        if args.weekly and not args.skip_drift:
            drift = check_pin_drift(selected, pins, token=token)
            about = check_about([row for row in registry["modules"] if row["name"] in selected], token)

        title = args.issue_title if args.weekly else f"Live-link check ({', '.join(selected)})"
        report = format_markdown_report(
            title=title,
            docs_revision=pins[DOCS],
            repos=selected,
            raw_url_count=raw_count,
            unique_url_count=len(url_map),
            broken=broken,
            drift=drift,
            about=about,
            suppressions_by_repo=suppressions_by_repo,
            lychee_version=version_text,
        )

        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report, encoding="utf-8", newline="\n")
        if args.summary:
            with args.summary.open("a", encoding="utf-8") as stream:
                stream.write(report)
        if args.update_issue:
            issue_url = update_pinned_issue(args.update_issue, args.issue_title, report, token=token)
            print(f"Updated pinned report issue: {issue_url}", file=sys.stderr)
        if not args.output:
            print(report, end="")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    return 1 if args.repos and broken and not args.weekly else 0


if __name__ == "__main__":
    raise SystemExit(main())
