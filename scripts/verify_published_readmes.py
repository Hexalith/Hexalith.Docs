#!/usr/bin/env python3
"""Compare confirmed publishers' README files with published NuGet or local-feed packages."""

import argparse
from dataclasses import dataclass
import gzip
import io
from http.client import HTTPException
import json
from pathlib import Path, PurePosixPath
import re
import sys
from urllib import error, parse, request
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from inventory import STABLE
from registry_sources import REGISTRY, GitTree, git, git_bytes, repo_path
from validate_registry import ROOT, audit

NUGET = "https://api.nuget.org/v3/registration5-gz-semver2"
NUGET_PAGE = "https://www.nuget.org/packages"
LOCAL_VERSION = re.compile(
    r"[0-9]+(?:\.[0-9]+){1,3}"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?"
)
PACKAGE_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
SHA40_RE = re.compile(r"[0-9a-f]{40}")
MIB = 1024 * 1024

GALLERY_REMINDER = (
    "Inspect the rendered GitHub and NuGet.org package pages and links for every "
    "package ID before recording credit in the launch ledger (D-PACKAGE / D-RENDER)."
)

ROUTE_ANNOTATIONS = {
    "Hexalith.Builds": (
        "builds-qualifying-release",
        "Hexalith.Builds: include migrated READMEs in the next qualifying Builds release "
        "(its release selector excludes docs/test/style) and verify the HTTPS publication receipt separately.",
    ),
    "Hexalith.McpCli": (
        "mcpcli-ownership-hold",
        "Hexalith.McpCli: hold documentation-triggered republish until Platform and McpCli "
        "reconcile the paired publisher workflow and identify one authorized publisher and release receipt per package ID.",
    ),
}


class VerificationError(Exception):
    """A diagnostic that can be printed without exposing package contents or credentials."""


@dataclass(frozen=True)
class NupkgReadme:
    """Validated metadata and README payload extracted from a .nupkg archive."""

    package_id: str
    version: str
    nuspec_readme: str
    content: bytes


def route_info(module_name):
    """Return (route_id, advisory_note) for a publishing repository."""
    return ROUTE_ANNOTATIONS.get(module_name, ("standard-docs-readme", None))


def nuget_page_url(package_id, version=None):
    """Return the canonical NuGet.org gallery URL for a package (and version when known)."""
    if version:
        return f"{NUGET_PAGE}/{package_id}/{version}"
    return f"{NUGET_PAGE}/{package_id}"


def read_limited(stream, limit):
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise VerificationError("resource exceeds size limit")
    return data


def download(url, limit):
    parts = parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != "api.nuget.org":
        raise VerificationError("unexpected NuGet resource location")
    try:
        with request.urlopen(url, timeout=20) as response:
            if response.headers.get("Content-Encoding", "").lower() == "gzip":
                with gzip.GzipFile(fileobj=response) as stream:
                    return read_limited(stream, limit)
            return read_limited(response, limit)
    except error.HTTPError as exc:
        raise VerificationError(f"NuGet returned HTTP {exc.code}") from exc
    except (OSError, EOFError, HTTPException) as exc:
        raise VerificationError("NuGet download failed or timed out") from exc


def version_key(version):
    if not isinstance(version, str) or not STABLE.fullmatch(version):
        return None
    # NuGet ignores build metadata and zero-pads numeric components for comparison.
    parts = [int(part) for part in version.split("+", 1)[0].split(".")]
    return parts + [0] * (4 - len(parts))


def _semver_key(version):
    if not isinstance(version, str) or not LOCAL_VERSION.fullmatch(version):
        return None
    base = version.split("+", 1)[0]
    core, sep, pre = base.partition("-")
    parts = [int(part) for part in core.split(".")]
    parts = parts + [0] * (4 - len(parts))
    return (parts, pre.casefold() if sep else None)


def versions_match(actual, expected, *, allow_prerelease=False):
    if not isinstance(actual, str) or not isinstance(expected, str):
        return False
    if not allow_prerelease:
        actual_key = version_key(actual)
        expected_key = version_key(expected)
        return actual_key is not None and actual_key == expected_key
    actual_key = _semver_key(actual)
    expected_key = _semver_key(expected)
    return actual_key is not None and actual_key == expected_key


def latest_stable(package_id):
    index = json.loads(download(f"{NUGET}/{package_id.lower()}/index.json", 8 * MIB))
    # NuGet registration pages are version-ordered. A newer page can be entirely
    # prerelease or unlisted, so keep walking until a listed stable version exists.
    for page in reversed(index["items"]):
        leaves = page.get("items")
        if leaves is None:
            leaves = json.loads(download(page["@id"], 8 * MIB))["items"]
        for leaf in reversed(leaves):
            entry = leaf["catalogEntry"]
            version = entry["version"]
            if entry["id"].casefold() != package_id.casefold():
                raise VerificationError("registration package ID mismatch")
            if entry["listed"] is True and STABLE.fullmatch(version):
                return version, leaf["packageContent"]
    raise VerificationError("no listed stable version (prereleases excluded)")


def _readme_key(path):
    path = path.replace("\\", "/").lstrip("/")
    while path.startswith("./"):
        path = path[2:]
    return path.casefold()


def inspect_nupkg(payload, package_id=None, expected_version=None, *, allow_prerelease=False):
    """Extract and verify nuspec identity, version, and README bytes from a .nupkg archive."""
    with ZipFile(io.BytesIO(payload)) as archive:
        specs = [name for name in archive.namelist() if "/" not in name and name.lower().endswith(".nuspec")]
        if len(specs) != 1:
            raise VerificationError("expected a single root .nuspec")
        with archive.open(specs[0]) as stream:
            spec = ElementTree.fromstring(read_limited(stream, MIB))
        metadata = spec.find("{*}metadata")
        if metadata is None:
            raise VerificationError("package .nuspec is missing metadata")
        actual_id = (metadata.findtext("{*}id") or "").strip()
        if not actual_id or not PACKAGE_ID_RE.fullmatch(actual_id):
            raise VerificationError("package .nuspec has an invalid package ID")
        if package_id is not None and actual_id.casefold() != package_id.casefold():
            raise VerificationError("package ID differs from registration")
        actual_version = (metadata.findtext("{*}version") or "").strip()
        if expected_version is not None:
            if not versions_match(actual_version, expected_version, allow_prerelease=allow_prerelease):
                raise VerificationError("package version differs from registration")
        elif allow_prerelease:
            if _semver_key(actual_version) is None:
                raise VerificationError("package version is invalid")
        else:
            if version_key(actual_version) is None:
                raise VerificationError("package version is not a stable numeric version")
        target = _readme_key(metadata.findtext("{*}readme", "").strip())
        if not target:
            raise VerificationError("package .nuspec has no README declaration (D-PACKAGE)")
        matches = [name for name in archive.namelist() if _readme_key(name) == target]
        if len(matches) != 1:
            raise VerificationError("missing or ambiguous .nuspec README target (D-PACKAGE)")
        member = matches[0]
        with archive.open(member) as stream:
            content = read_limited(stream, 4 * MIB)
        return NupkgReadme(
            package_id=actual_id,
            version=actual_version,
            nuspec_readme=member,
            content=content,
        )


def package_readme(payload, package_id, version):
    return inspect_nupkg(payload, package_id, version, allow_prerelease=False).content


def normalize(content):
    return content.decode("utf-8-sig").replace("\r\n", "\n")


def validate_confirmed_inventory(module):
    """Require owner-confirmed inventory with exact ID/count match and 40-char sourceRevision."""
    name = module.get("name", "<unknown>")
    packages = module.get("packages")
    if not isinstance(packages, dict):
        raise VerificationError(f"{name}: missing packages inventory")
    ids = packages.get("ids")
    if not isinstance(ids, list) or any(not isinstance(pid, str) or not PACKAGE_ID_RE.fullmatch(pid) for pid in ids):
        raise VerificationError(f"{name}: invalid registry package IDs")
    if type(packages.get("count")) is not int or len(ids) != packages["count"] or len({pid.casefold() for pid in ids}) != len(ids):
        raise VerificationError(f"{name}: registry package count or uniqueness mismatch")
    confirmation = packages.get("ownerConfirmation")
    if not isinstance(confirmation, dict) or confirmation.get("status") != "confirmed":
        raise VerificationError(f"{name}: package inventory is pending owner confirmation")
    source_revision = confirmation.get("sourceRevision")
    if not isinstance(source_revision, str) or not SHA40_RE.fullmatch(source_revision):
        raise VerificationError(f"{name}: confirmed inventory requires a 40-character sourceRevision")
    confirmed_ids = confirmation.get("ids")
    if (
        not isinstance(confirmed_ids, list)
        or any(not isinstance(pid, str) or not PACKAGE_ID_RE.fullmatch(pid) for pid in confirmed_ids)
        or len({pid.casefold() for pid in confirmed_ids}) != len(confirmed_ids)
        or set(confirmed_ids) != set(ids)
    ):
        raise VerificationError(f"{name}: confirmed package IDs do not match registry inventory")
    return source_revision


def approved_readme_paths(module):
    """Return {package_id: POSIX relative README path} for a publisher module."""
    packages = module["packages"]
    ids = packages["ids"]
    if not isinstance(ids, list) or any(not isinstance(pid, str) or not PACKAGE_ID_RE.fullmatch(pid) for pid in ids):
        raise VerificationError("invalid registry package IDs")
    if not ids or type(packages.get("count")) is not int or len(ids) != packages["count"] or len({pid.casefold() for pid in ids}) != len(ids):
        raise VerificationError("registry package count or uniqueness mismatch")
    overrides = {}
    project_readmes = packages.get("projectReadmes")
    if not isinstance(project_readmes, list):
        raise VerificationError("invalid projectReadmes list in registry")
    for name in project_readmes:
        if not isinstance(name, str) or "\\" in name or ":" in name or "\x00" in name:
            raise VerificationError("invalid README path in registry")
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "." in path.parts or path.name != "README.md":
            raise VerificationError("invalid README path in registry")
        pkg = path.parent.name
        if pkg not in ids or pkg in overrides:
            raise VerificationError("invalid per-package README mapping in registry")
        overrides[pkg] = path.as_posix()
    return {pid: overrides.get(pid, "README.md") for pid in ids}


def approved_files(module, root):
    return {pid: root / rel for pid, rel in approved_readme_paths(module).items()}


def select_publishers(registry, module_name=None):
    """Validate recorded package sets. Release checks also need the current forecast."""
    modules = registry.get("modules")
    if not isinstance(modules, list) or not modules:
        raise VerificationError("registry contains no modules")

    if module_name is not None:
        matches = [row for row in modules if isinstance(row, dict) and row.get("name") == module_name]
        if len(matches) != 1:
            raise VerificationError(f"unknown module: {module_name}")
        row = matches[0]
        validate_confirmed_inventory(row)
        if not row["packages"]["ids"]:
            raise VerificationError(f"{module_name}: confirmed non-publisher has no NuGet packages")
        return [row]

    publishers = []
    seen_ids = set()
    for row in modules:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            raise VerificationError("invalid module row in registry")
        validate_confirmed_inventory(row)
        ids = row["packages"]["ids"]
        folded = {pid.casefold() for pid in ids}
        if seen_ids.intersection(folded):
            raise VerificationError(f"{row['name']}: duplicate package ID across modules")
        seen_ids.update(folded)
        if ids:
            publishers.append(row)
    if not publishers:
        raise VerificationError("registry contains no confirmed publishers")
    return publishers


def release_publishers(registry, registry_path, module_name):
    """Select publishers from the committed forecast before contacting NuGet."""
    problems, report = audit(registry, ROOT, include_forecast=True, registry_path=registry_path)
    if problems:
        raise VerificationError("; ".join(problems))
    if report["previewInputs"]:
        raise VerificationError("release verification requires committed inputs, preview: "
                                + ", ".join(report["previewInputs"]))
    revisions = {}
    for name, row in report["repositories"].items():
        if module_name is not None and name != module_name:
            continue
        if row["inventory"] != "confirmed":
            reason = f"{name}: package inventory is pending owner confirmation at {row['sourceRevision']}"
            if module_name is None:
                reason += ". Use --module to verify a confirmed publisher independently."
            raise VerificationError(reason)
        revisions[name] = row["sourceRevision"]
    publishers = select_publishers(registry, module_name)
    return publishers, revisions


def resolve_git_revision(repo, ref):
    """Resolve a commit SHA or release tag to a 40-character commit SHA offline."""
    if not (repo / ".git").exists():
        raise VerificationError(f"missing local Git checkout for {repo.name}")
    try:
        resolved = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").strip()
    except ValueError as exc:
        raise VerificationError(f"unable to resolve Git revision '{ref}' offline") from exc
    if not SHA40_RE.fullmatch(resolved):
        raise VerificationError(f"resolved Git revision '{ref}' is not a commit SHA")
    return resolved


def read_git_sources(repo, revision, rel_paths):
    """Load mapped README bytes from an immutable Git commit without touching the working tree."""
    unique_paths = set(rel_paths.values())
    try:
        tree = GitTree(repo, revision, unique_paths)
    except ValueError as exc:
        raise VerificationError(f"unable to read Git tree at {revision}") from exc
    blobs = {}
    for rel_path in sorted(unique_paths):
        if rel_path not in tree.files:
            blobs[rel_path] = None
            continue
        try:
            raw = git_bytes(repo, "cat-file", "blob", f"{revision}:{rel_path}")
        except ValueError as exc:
            raise VerificationError(f"unable to read {rel_path} at {revision}") from exc
        if len(raw) > 4 * MIB:
            raise VerificationError(f"source README exceeds size limit: {rel_path}")
        blobs[rel_path] = raw
    return blobs


def scan_local_feed(feed_dir):
    """Index .nupkg files in a local feed directory by package ID (case-insensitive)."""
    feed_path = Path(feed_dir)
    if not feed_path.is_dir():
        raise VerificationError("local feed directory does not exist")
    indexed = {}
    for archive_path in sorted(feed_path.glob("*.nupkg")):
        if not archive_path.is_file():
            continue
        if archive_path.stat().st_size > 64 * MIB:
            raise VerificationError(f"local feed archive exceeds size limit: {archive_path.name}")
        payload = archive_path.read_bytes()
        try:
            with ZipFile(io.BytesIO(payload)) as archive:
                specs = [name for name in archive.namelist() if "/" not in name and name.lower().endswith(".nuspec")]
                if len(specs) != 1:
                    raise VerificationError(f"{archive_path.name}: expected a single root .nuspec")
                with archive.open(specs[0]) as stream:
                    spec = ElementTree.fromstring(read_limited(stream, MIB))
                metadata = spec.find("{*}metadata")
                if metadata is None:
                    raise VerificationError(f"{archive_path.name}: missing .nuspec metadata")
                actual_id = (metadata.findtext("{*}id") or "").strip()
                actual_version = (metadata.findtext("{*}version") or "").strip()
                if not actual_id or not PACKAGE_ID_RE.fullmatch(actual_id):
                    raise VerificationError(f"{archive_path.name}: invalid package ID in .nuspec")
                if not actual_version:
                    raise VerificationError(f"{archive_path.name}: missing package version in .nuspec")
        except (BadZipFile, ElementTree.ParseError, OSError, EOFError) as exc:
            raise VerificationError(f"unreadable .nupkg in local feed ({type(exc).__name__})") from exc
        indexed.setdefault(actual_id.casefold(), []).append((archive_path, actual_id, actual_version, payload))
    return indexed


def _select_local_archive(feed_index, package_id, expected_version):
    candidates = feed_index.get(package_id.casefold(), [])
    if not candidates:
        raise VerificationError("missing .nupkg in local feed")
    if expected_version is not None:
        matched = [
            entry for entry in candidates
            if versions_match(entry[2], expected_version, allow_prerelease=True)
        ]
        if not matched:
            found = ", ".join(entry[2] for entry in candidates)
            raise VerificationError(
                f"local feed version ({found}) differs from expected {expected_version}"
            )
        if len(matched) > 1:
            raise VerificationError("ambiguous .nupkg archives in local feed for expected version")
        return matched[0]
    if len(candidates) > 1:
        raise VerificationError("multiple .nupkg archives in local feed; specify --version")
    return candidates[0]


def build_candidate_receipt(module_name, rel_paths, records, source_revision, feed_mode, source_mode):
    """Return a candidate launch-ledger receipt only on a full, immutable, single-version NuGet pass."""
    if feed_mode != "nuget" or source_mode != "git" or not source_revision or not SHA40_RE.fullmatch(source_revision):
        return None
    if not records or any(record["status"] != "PASS" for record in records):
        return None
    versions = {record["version"] for record in records}
    if len(versions) != 1:
        return None
    release_version = next(iter(versions))
    if not isinstance(release_version, str) or not STABLE.fullmatch(release_version):
        return None
    sorted_ids = sorted(rel_paths.keys())
    count = len(sorted_ids)
    return {
        "module": module_name,
        "version": release_version,
        "sourceRevision": source_revision,
        "verifiedCount": count,
        "expectedCount": count,
        "packageIds": sorted_ids,
        "ledgerCell": f"{count} of {count} verified v{release_version} {source_revision} {','.join(sorted_ids)}",
        "galleryInspectionRequired": True,
        "reminder": GALLERY_REMINDER,
    }


def evaluate_module(
    module,
    root,
    expected_version=None,
    *,
    revision=None,
    working_tree=False,
    local_feed=None,
    feed_index=None,
    require_confirmed=True,
    receipt_revision=None,
):
    """Verify all registered packages for one module and return structured evidence."""
    module_name = module["name"]
    confirmed_revision = None
    if require_confirmed:
        confirmed_revision = validate_confirmed_inventory(module)
    else:
        confirmation = module.get("packages", {}).get("ownerConfirmation")
        if isinstance(confirmation, dict) and isinstance(confirmation.get("sourceRevision"), str):
            confirmed_revision = confirmation["sourceRevision"]

    rel_paths = approved_readme_paths(module)
    route_id, route_note = route_info(module_name)
    use_local_feed = local_feed is not None or feed_index is not None
    feed_mode = "local-feed" if use_local_feed else "nuget"
    source_mode = "working-tree" if working_tree else "git"

    resolved_revision = None
    git_blobs = None
    if not working_tree:
        target_ref = revision if revision is not None else confirmed_revision
        if target_ref is None:
            raise VerificationError(f"{module_name}: no Git revision available; pass --revision or --working-tree")
        resolved_revision = resolve_git_revision(root, target_ref)
        if receipt_revision is not None and resolved_revision != receipt_revision:
            raise VerificationError(
                f"{module_name}: release revision {resolved_revision} differs from "
                f"the confirmed forecast revision {receipt_revision}"
            )
        git_blobs = read_git_sources(root, resolved_revision, rel_paths)

    if feed_index is None and local_feed is not None:
        feed_index = scan_local_feed(local_feed)

    records = []
    matched = 0
    for package_id, rel_path in rel_paths.items():
        version = None
        nuspec_readme = None
        err = None
        try:
            if working_tree:
                source_path = root / rel_path
                if not source_path.is_file():
                    raise VerificationError("expected README missing from checkout")
                source_bytes = source_path.read_bytes()
            else:
                source_bytes = git_blobs[rel_path]
                if source_bytes is None:
                    raise VerificationError(f"expected README missing at revision {resolved_revision}")

            if use_local_feed:
                _archive_path, _actual_id, found_version, payload = _select_local_archive(
                    feed_index, package_id, expected_version
                )
                version = found_version
                inspected = inspect_nupkg(
                    payload,
                    package_id,
                    expected_version if expected_version is not None else version,
                    allow_prerelease=True,
                )
                nuspec_readme = inspected.nuspec_readme
                published = inspected.content
            else:
                version, url = latest_stable(package_id)
                if expected_version and not versions_match(version, expected_version, allow_prerelease=False):
                    raise VerificationError(f"latest stable version differs from expected {expected_version}")
                payload = download(url, 64 * MIB)
                inspected = inspect_nupkg(payload, package_id, version, allow_prerelease=False)
                nuspec_readme = inspected.nuspec_readme
                published = inspected.content

            if normalize(published) != normalize(source_bytes):
                raise VerificationError(f"README differs from {rel_path}")
        except VerificationError as exc:
            err = str(exc)
        except (OSError, EOFError, BadZipFile, ElementTree.ParseError, ValueError, KeyError, TypeError) as exc:
            err = f"unreadable package, source or metadata ({type(exc).__name__})"
        else:
            matched += 1

        records.append(
            {
                "packageId": package_id,
                "status": "PASS" if err is None else "FAIL",
                "version": version,
                "mappedSource": rel_path,
                "nuspecReadme": nuspec_readme,
                "nugetPageUrl": nuget_page_url(package_id, version),
                "route": route_id,
                "routeNote": route_note,
                "error": err,
            }
        )

    receipt = None
    if receipt_revision is not None and receipt_revision == confirmed_revision:
        receipt = build_candidate_receipt(
            module_name, rel_paths, records, resolved_revision, feed_mode, source_mode,
        )
    return {
        "module": module_name,
        "sourceMode": source_mode,
        "sourceRevision": resolved_revision,
        "feedMode": feed_mode,
        "route": route_id,
        "routeNote": route_note,
        "expectedCount": len(rel_paths),
        "verifiedCount": matched,
        "passed": matched == len(rel_paths),
        "packages": records,
        "candidateReceipt": receipt,
    }


def format_module_report(result):
    """Format a module evaluation result as human-readable lines."""
    lines = []
    if result["routeNote"]:
        lines.append(f"NOTE {result['module']}  {result['routeNote']}")
    for record in result["packages"]:
        label = record["packageId"]
        if record["version"]:
            label += f" {record['version']}"
        if record["status"] == "PASS":
            lines.append(
                f"PASS {label}  source={record['mappedSource']}  "
                f"nuspec={record['nuspecReadme']}  nuget={record['nugetPageUrl']}"
            )
        else:
            lines.append(f"FAIL {label}  {record['error']}")
    lines.append(
        f"{result['module']} matched {result['verifiedCount']}/{result['expectedCount']} registered packages"
    )
    receipt = result["candidateReceipt"]
    if receipt is not None:
        lines.append(f"RECEIPT {result['module']}  {receipt['ledgerCell']}")
        lines.append(f"REMINDER {result['module']}  {receipt['reminder']}")
    return lines


def verify_module(
    module,
    root,
    expected_version=None,
    *,
    revision=None,
    working_tree=None,
    local_feed=None,
    require_confirmed=None,
):
    """Verify one module and print human-readable results (backwards-compatible boolean return)."""
    has_confirmation = isinstance(module.get("packages", {}).get("ownerConfirmation"), dict)
    if require_confirmed is None:
        require_confirmed = has_confirmation
    if working_tree is None:
        working_tree = revision is None and not has_confirmation
    result = evaluate_module(
        module,
        root,
        expected_version,
        revision=revision,
        working_tree=working_tree,
        local_feed=local_feed,
        require_confirmed=require_confirmed,
    )
    for line in format_module_report(result):
        print(line)
    return result["passed"]


def _emit_error(message, *, as_json):
    if as_json:
        print(json.dumps({"passed": False, "error": message}, indent=2))
    else:
        print(f"FAIL {message}", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", help="check one confirmed publisher (default: all confirmed publishers)")
    parser.add_argument("--version", help="require this release version for the selected module")
    parser.add_argument("--revision", help="Git commit SHA or release tag to compare against (requires --module)")
    parser.add_argument(
        "--working-tree",
        action="store_true",
        help="compare against mutable working-tree README files instead of an immutable Git revision (withholds receipt)",
    )
    parser.add_argument(
        "--local-feed",
        type=Path,
        help="verify .nupkg archives in a local directory offline instead of querying api.nuget.org",
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=ROOT / REGISTRY,
        help="path to docs/module-registry.json (alternate registries withhold receipts)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        help="override local repository checkout path (only valid with --module)",
    )
    parser.add_argument("--json", action="store_true", help="emit structured JSON evidence and candidate receipts")
    args = parser.parse_args(argv)

    if args.revision is not None and not args.module:
        parser.error("--revision requires --module")
    if args.revision is not None and args.working_tree:
        parser.error("--revision and --working-tree are mutually exclusive")
    if args.repo_root is not None and not args.module:
        parser.error("--repo-root requires --module")
    if args.version is not None:
        if not args.module:
            parser.error("--version requires --module")
        if args.local_feed is None:
            if not STABLE.fullmatch(args.version):
                parser.error("--version requires a stable numeric NuGet version")
        elif not LOCAL_VERSION.fullmatch(args.version):
            parser.error("--version requires a valid SemVer version")

    try:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError) as exc:
        _emit_error(f"unreadable module registry ({type(exc).__name__})", as_json=args.json)
        return 1

    try:
        if not args.working_tree and args.local_feed is None and args.registry.absolute() == ROOT / REGISTRY:
            publishers, revisions = release_publishers(registry, args.registry, args.module)
        else:
            publishers = select_publishers(registry, args.module)
            revisions = {}
        shared_feed_index = scan_local_feed(args.local_feed) if args.local_feed is not None else None
        results = []
        for row in publishers:
            repo_dir = args.repo_root if args.repo_root is not None else repo_path(ROOT, row["name"])
            result = evaluate_module(
                row,
                repo_dir,
                args.version,
                revision=args.revision,
                working_tree=args.working_tree,
                local_feed=args.local_feed,
                feed_index=shared_feed_index,
                require_confirmed=True,
                receipt_revision=revisions.get(row["name"]),
            )
            results.append(result)
    except VerificationError as exc:
        _emit_error(str(exc), as_json=args.json)
        return 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        _emit_error(f"verification failed ({type(exc).__name__})", as_json=args.json)
        return 1

    all_passed = all(result["passed"] for result in results)
    total_verified = sum(result["verifiedCount"] for result in results)
    total_expected = sum(result["expectedCount"] for result in results)

    if args.json:
        payload = {
            "passed": all_passed,
            "publishersChecked": len(results),
            "verifiedPackages": total_verified,
            "expectedPackages": total_expected,
            "modules": results,
        }
        print(json.dumps(payload, indent=2))
    else:
        for result in results:
            for line in format_module_report(result):
                print(line)
        if len(results) > 1:
            print(
                f"Total matched {total_verified}/{total_expected} registered packages "
                f"across {len(results)} publishers"
            )

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
