#!/usr/bin/env python3
"""Validate and execute README package samples against an isolated same-source NuGet feed."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import difflib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from xml.sax.saxutils import escape as xml_escape

from registry_sources import MANIFESTS, GitTree, package_projects, project_id
from verify_published_readmes import (
    LOCAL_VERSION,
    PACKAGE_ID_RE,
    ROOT,
    VerificationError,
    approved_readme_paths,
    inspect_nupkg,
    normalize,
    scan_local_feed,
    select_publishers,
    versions_match,
)

PROMPT_PREFIX = "You are running a Hexalith quickstart."
INSTALL_FENCE_LANGS = frozenset({"sh", "bash", "shell", "pwsh", "powershell", "console"})
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+[ \t]*)?$")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)$")
DOTNET_ADD_PACKAGE_RE = re.compile(
    r"""\bdotnet\s+add\s+(?:[^\s;&|]+\s+)?package\s+(?:"([A-Za-z0-9][A-Za-z0-9_.-]*)"|'([A-Za-z0-9][A-Za-z0-9_.-]*)'|([A-Za-z0-9][A-Za-z0-9_.-]*))"""
)
DOTNET_NEW_CONSOLE_RE = re.compile(
    r"\bdotnet\s+new\s+console\b[^\n;&|]*(?:--name|-n)\s+([A-Za-z_][A-Za-z0-9_.-]*)"
)
TFM_RE = re.compile(r"^net[0-9]+\.[0-9]+$")
SKIP_DIRS = frozenset({"bin", "obj", ".git", "references", "tests", "test", "node_modules"})


class SampleError(Exception):
    """Structured error carrying a documentation standard rule ID and location."""

    def __init__(self, rule: str, message: str, *, file: str = "", line: int = 1):
        self.rule = rule
        self.message = message
        self.file = file
        self.line = line
        prefix = f"{file}:{line}: " if file else ""
        super().__init__(f"{prefix}{rule}: {message}")


@dataclass(frozen=True)
class FencedBlock:
    language: str
    content: str
    line: int
    raw_info: str


@dataclass(frozen=True)
class SampleGroup:
    source_file: str
    section: str
    line: int
    install_packages: tuple[str, ...]
    consumer_name: str
    type_blocks: tuple[FencedBlock, ...]
    program_block: FencedBlock
    expected_output: str
    has_prompt: bool = False
    owner_package_id: str | None = None


class _LocalTree:
    """Minimal read-only working-tree adapter matching registry_sources.GitTree."""

    def __init__(self, root: Path):
        self.root = root
        files = set()
        for current, dirs, filenames in os.walk(root):
            dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS]
            rel_dir = Path(current).relative_to(root)
            for filename in filenames:
                path = Path(current) / filename
                if path.is_symlink() or not path.is_file():
                    continue
                rel = (rel_dir / filename).as_posix() if rel_dir != Path(".") else filename
                files.add(rel)
        self.files = files

    def read(self, path: str) -> str:
        if path not in self.files:
            raise ValueError(f"missing source file {path}")
        return (self.root / path).read_text(encoding="utf-8-sig")


def make_local_version(explicit_version: str | None = None) -> str:
    """Return an explicit SemVer version or generate a unique non-public local version."""
    if explicit_version is not None:
        if not LOCAL_VERSION.fullmatch(explicit_version):
            raise SampleError("D-PACKAGE", f"invalid local package version '{explicit_version}'")
        return explicit_version
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"0.0.0-sample.{stamp}.{os.getpid()}"


def _normalize_heading(text: str) -> str:
    cleaned = text.strip().lstrip("#").strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.casefold()


def extract_section(markdown: str, heading_name: str, *, source_file: str = "README.md") -> tuple[str, int, list[tuple[int, str]]]:
    """Return (matched_heading, heading_line, [(line_no, text), ...]) for a Markdown heading section."""
    target = _normalize_heading(heading_name)
    lines = markdown.replace("\r\n", "\n").splitlines()
    fence_char = None
    fence_len = 0
    matched_level = None
    matched_title = None
    matched_line = 0
    collected: list[tuple[int, str]] = []

    for lineno, line in enumerate(lines, start=1):
        if fence_char is not None:
            if re.fullmatch(rf" {{0,3}}{re.escape(fence_char)}{{{fence_len},}}[ \t]*", line):
                fence_char = None
                fence_len = 0
            if matched_level is not None:
                collected.append((lineno, line))
            continue

        opening = FENCE_OPEN_RE.match(line)
        if opening:
            fence_char = opening.group(1)[0]
            fence_len = len(opening.group(1))
            if matched_level is not None:
                collected.append((lineno, line))
            continue

        heading = HEADING_RE.match(line)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()
            if matched_level is not None:
                if level <= matched_level:
                    break
                collected.append((lineno, line))
            elif _normalize_heading(title) == target:
                matched_level = level
                matched_title = title
                matched_line = lineno
            continue

        if matched_level is not None:
            collected.append((lineno, line))

    if matched_title is None:
        raise SampleError(
            "D-QUICKSTART",
            f"required sample section '{heading_name.lstrip('#').strip()}' not found",
            file=source_file,
            line=1,
        )
    return matched_title, matched_line, collected


def parse_fenced_blocks(section_lines: list[tuple[int, str]], *, source_file: str = "README.md") -> list[FencedBlock]:
    """Extract ordered fenced code blocks from numbered section lines."""
    blocks: list[FencedBlock] = []
    fence_char = None
    fence_len = 0
    open_line = 0
    raw_info = ""
    buf: list[str] = []

    for lineno, line in section_lines:
        if fence_char is not None:
            if re.fullmatch(rf" {{0,3}}{re.escape(fence_char)}{{{fence_len},}}[ \t]*", line):
                lang = raw_info.strip().split()[0].lower() if raw_info.strip() else ""
                blocks.append(
                    FencedBlock(
                        language=lang,
                        content="\n".join(buf),
                        line=open_line,
                        raw_info=raw_info.strip(),
                    )
                )
                fence_char = None
                fence_len = 0
                buf = []
            else:
                buf.append(line)
            continue

        opening = FENCE_OPEN_RE.match(line)
        if opening:
            fence_char = opening.group(1)[0]
            fence_len = len(opening.group(1))
            open_line = lineno
            raw_info = opening.group(2)
            buf = []

    if fence_char is not None:
        raise SampleError("D-QUICKSTART", "unclosed code fence in sample section", file=source_file, line=open_line)
    return blocks


def _is_prompt_block(block: FencedBlock) -> bool:
    for line in block.content.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped.startswith(PROMPT_PREFIX)
    return False


def _parse_install_fence(content: str) -> tuple[list[str], str | None]:
    packages: list[str] = []
    seen = set()
    consumer_name = None
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        new_match = DOTNET_NEW_CONSOLE_RE.search(stripped)
        if new_match:
            consumer_name = new_match.group(1)
        for pkg_match in DOTNET_ADD_PACKAGE_RE.finditer(stripped):
            pkg = next(group for group in pkg_match.groups() if group is not None)
            if PACKAGE_ID_RE.fullmatch(pkg) and pkg.casefold() not in seen:
                seen.add(pkg.casefold())
                packages.append(pkg)
    return packages, consumer_name


def extract_samples(
    markdown: str,
    *,
    source_file: str = "README.md",
    is_root: bool = True,
    section: str | None = None,
    owner_package_id: str | None = None,
) -> list[SampleGroup]:
    """Validate and extract AD-9 sample groups (csharp+ followed directly by one non-prompt text block)."""
    section_name = section if section is not None else ("Use the package" if is_root else "Usage")
    matched_title, section_line, section_lines = extract_section(markdown, section_name, source_file=source_file)
    blocks = parse_fenced_blocks(section_lines, source_file=source_file)

    groups: list[SampleGroup] = []
    install_packages: list[str] = []
    seen_installs: set[str] = set()
    consumer_name = "SampleConsumer"
    csharp_blocks: list[FencedBlock] = []
    pending_install_line: int | None = None
    state = "before_sample"

    for block in blocks:
        if state == "before_sample":
            if _is_prompt_block(block):
                raise SampleError(
                    "D-PROMPT",
                    "prompt block must appear after the expected-output text block, not before csharp",
                    file=source_file,
                    line=block.line,
                )
            if block.language == "csharp":
                csharp_blocks = [block]
                pending_install_line = None
                state = "collecting_csharp"
            elif block.language in INSTALL_FENCE_LANGS:
                pkgs, name = _parse_install_fence(block.content)
                for pkg in pkgs:
                    if pkg.casefold() not in seen_installs:
                        seen_installs.add(pkg.casefold())
                        install_packages.append(pkg)
                if name:
                    consumer_name = name
                pending_install_line = block.line
            else:
                raise SampleError(
                    "D-QUICKSTART",
                    f"unexpected '{block.language or 'plain'}' fence before csharp sample block",
                    file=source_file,
                    line=block.line,
                )
        elif state == "collecting_csharp":
            if block.language == "csharp":
                csharp_blocks.append(block)
            elif _is_prompt_block(block):
                raise SampleError(
                    "D-PROMPT",
                    "prompt block cannot follow a csharp block directly; place the expected-output text block first",
                    file=source_file,
                    line=block.line,
                )
            elif block.language == "text":
                if not block.content.strip():
                    raise SampleError(
                        "D-QUICKSTART",
                        "expected-output text block after csharp blocks cannot be empty",
                        file=source_file,
                        line=block.line,
                    )
                groups.append(
                    SampleGroup(
                        source_file=source_file,
                        section=matched_title,
                        line=csharp_blocks[0].line,
                        install_packages=tuple(install_packages),
                        consumer_name=consumer_name,
                        type_blocks=tuple(csharp_blocks[:-1]),
                        program_block=csharp_blocks[-1],
                        expected_output=block.content,
                        has_prompt=False,
                        owner_package_id=owner_package_id,
                    )
                )
                csharp_blocks = []
                state = "after_output"
            else:
                raise SampleError(
                    "D-QUICKSTART",
                    f"expected a 'text' output fence directly after consecutive csharp blocks, "
                    f"found '{block.language or 'plain'}'",
                    file=source_file,
                    line=block.line,
                )
        elif state == "after_output":
            if _is_prompt_block(block):
                if block.language not in ("", "text"):
                    raise SampleError(
                        "D-PROMPT",
                        f"prompt block must use an unlabelled or 'text' code fence, found '{block.language}'",
                        file=source_file,
                        line=block.line,
                    )
                last = groups[-1]
                if last.has_prompt:
                    raise SampleError(
                        "D-PROMPT",
                        "expected at most one quickstart prompt block after sample output",
                        file=source_file,
                        line=block.line,
                    )
                groups[-1] = SampleGroup(
                    source_file=last.source_file,
                    section=last.section,
                    line=last.line,
                    install_packages=last.install_packages,
                    consumer_name=last.consumer_name,
                    type_blocks=last.type_blocks,
                    program_block=last.program_block,
                    expected_output=last.expected_output,
                    has_prompt=True,
                    owner_package_id=last.owner_package_id,
                )
            elif block.language == "csharp":
                install_packages = []
                seen_installs = set()
                consumer_name = "SampleConsumer"
                csharp_blocks = [block]
                pending_install_line = None
                state = "collecting_csharp"
            elif block.language in INSTALL_FENCE_LANGS:
                install_packages = []
                seen_installs = set()
                consumer_name = "SampleConsumer"
                pkgs, name = _parse_install_fence(block.content)
                for pkg in pkgs:
                    if pkg.casefold() not in seen_installs:
                        seen_installs.add(pkg.casefold())
                        install_packages.append(pkg)
                if name:
                    consumer_name = name
                pending_install_line = block.line
                state = "before_sample"
            elif block.language == "text":
                raise SampleError(
                    "D-QUICKSTART",
                    "expected exactly one 'text' output block after csharp blocks",
                    file=source_file,
                    line=block.line,
                )
            else:
                raise SampleError(
                    "D-QUICKSTART",
                    f"unexpected '{block.language or 'plain'}' fence after sample output",
                    file=source_file,
                    line=block.line,
                )

    if state == "collecting_csharp":
        raise SampleError(
            "D-QUICKSTART",
            "missing expected-output 'text' block directly after csharp blocks",
            file=source_file,
            line=csharp_blocks[-1].line,
        )
    if not groups:
        raise SampleError(
            "D-QUICKSTART",
            f"no csharp sample block found in section '{matched_title}'",
            file=source_file,
            line=section_line,
        )
    if state == "before_sample" and pending_install_line is not None:
        raise SampleError(
            "D-QUICKSTART",
            "trailing install fence has no following csharp sample block",
            file=source_file,
            line=pending_install_line,
        )
    return groups


def resolve_target_framework(
    repo_root: Path,
    explicit_tfm: str | None = None,
    *,
    runner=subprocess.run,
) -> str:
    """Determine the consumer TargetFramework (net<major>.0) from global.json SDK major."""
    if explicit_tfm is not None:
        if not TFM_RE.fullmatch(explicit_tfm):
            raise SampleError("D-PREREQUISITES", f"invalid target framework '{explicit_tfm}'")
        return explicit_tfm

    global_json = repo_root / "global.json"
    if global_json.is_file():
        try:
            data = json.loads(global_json.read_text(encoding="utf-8-sig"))
            sdk_version = data["sdk"]["version"]
            if not isinstance(sdk_version, str):
                raise TypeError("sdk.version must be a string")
            major_match = re.match(r"^([0-9]+)\.", sdk_version.strip())
            if not major_match:
                raise ValueError("sdk.version must start with a numeric major version")
            return f"net{int(major_match.group(1))}.0"
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise SampleError(
                "D-PREREQUISITES",
                f"unable to determine SDK major from global.json ({type(exc).__name__})",
                file="global.json",
                line=1,
            ) from exc

    result = runner(["dotnet", "--version"], cwd=str(repo_root), capture_output=True, text=True)
    if result.returncode != 0:
        raise SampleError("D-PREREQUISITES", "unable to determine .NET SDK version via 'dotnet --version'")
    major_match = re.match(r"^([0-9]+)\.", result.stdout.strip())
    if not major_match:
        raise SampleError("D-PREREQUISITES", f"unrecognized dotnet --version output: '{result.stdout.strip()}'")
    return f"net{int(major_match.group(1))}.0"


def discover_packable_projects(
    repo_root: Path,
    *,
    module_row: dict | None = None,
    explicit_projects: list[Path] | None = None,
    revision: str | None = None,
) -> dict[str, str]:
    """Return {package_id: relative_csproj_path} for packable projects in repo_root."""
    if explicit_projects:
        tree = _LocalTree(repo_root)
        projects: dict[str, str] = {}
        for proj in explicit_projects:
            resolved = proj if proj.is_absolute() else (repo_root / proj)
            try:
                rel = resolved.resolve().relative_to(repo_root.resolve()).as_posix()
            except ValueError as exc:
                raise SampleError("D-PACKAGE", f"project {proj} is outside repository root") from exc
            if rel not in tree.files:
                raise SampleError("D-PACKAGE", f"project file not found: {rel}")
            pkg_id, _packable = project_id(tree, rel)
            projects[pkg_id] = rel
        return projects

    if module_row is not None:
        source = module_row["packages"]["inventorySource"]
        if revision is not None:
            paths = set(MANIFESTS) | {"README.md", "src"}
            tree = GitTree(repo_root, revision, paths, include_root_projects=True)
        else:
            tree = _LocalTree(repo_root)
        try:
            return package_projects(tree, source)
        except ValueError as exc:
            raise SampleError("D-PACKAGE", str(exc)) from exc

    tree = _LocalTree(repo_root)
    manifests = MANIFESTS & tree.files
    if manifests:
        try:
            return package_projects(tree, sorted(manifests)[0])
        except ValueError as exc:
            raise SampleError("D-PACKAGE", str(exc)) from exc

    discovered: dict[str, str] = {}
    for rel in sorted(tree.files):
        if not rel.endswith(".csproj"):
            continue
        try:
            pkg_id, packable = project_id(tree, rel)
        except ValueError as exc:
            raise SampleError("D-PACKAGE", str(exc), file=rel) from exc
        if packable == "false":
            continue
        if packable == "true" or "/" not in rel or rel.startswith("src/libraries/"):
            if pkg_id in discovered:
                raise SampleError("D-PACKAGE", f"ambiguous package project for {pkg_id}", file=rel)
            discovered[pkg_id] = rel
    if not discovered:
        raise SampleError("D-PACKAGE", "no packable .csproj files found to pack")
    return discovered


def mapped_readme_paths(
    repo_root: Path,
    projects: dict[str, str],
    *,
    module_row: dict | None = None,
) -> dict[str, str]:
    """Return {package_id: relative_readme_path} matching registry_sources rules."""
    if module_row is not None:
        approved = approved_readme_paths(module_row)
        if projects:
            unknown = [pkg_id for pkg_id in projects if pkg_id not in approved]
            if unknown:
                raise SampleError(
                    "D-PACKAGE",
                    f"explicit project package ID(s) not in module registry inventory: {', '.join(sorted(unknown))}",
                )
            return {pkg_id: approved[pkg_id] for pkg_id in projects}
        return approved
    mapping: dict[str, str] = {}
    for pkg_id, csproj_rel in projects.items():
        local_readme = PurePosixPath(csproj_rel).with_name("README.md").as_posix()
        if local_readme != "README.md" and (repo_root / local_readme).is_file():
            mapping[pkg_id] = local_readme
        else:
            mapping[pkg_id] = "README.md"
    return mapping


def pack_projects(
    repo_root: Path,
    projects: dict[str, str],
    output_feed: Path,
    version: str,
    *,
    runner=subprocess.run,
) -> None:
    """Pack source projects in Release configuration into output_feed at the unique local version."""
    resolved_feed = output_feed.resolve()
    resolved_feed.mkdir(parents=True, exist_ok=True)
    env = {
        **os.environ,
        "DOTNET_NOLOGO": "1",
        "DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER": "1",
    }
    for pkg_id, csproj_rel in projects.items():
        csproj_path = (repo_root / csproj_rel).resolve()
        cmd = [
            "dotnet",
            "pack",
            str(csproj_path),
            "--configuration",
            "Release",
            "--output",
            str(resolved_feed),
            f"-p:PackageVersion={version}",
            f"-p:Version={version}",
            f"-p:MinVerVersionOverride={version}",
        ]
        result = runner(cmd, cwd=str(repo_root), capture_output=True, text=True, env=env)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "").strip()
            raise SampleError(
                "D-PACKAGE",
                f"dotnet pack failed for {pkg_id} ({csproj_rel}): {detail}",
                file=csproj_rel,
            )


def verify_feed_readmes(
    repo_root: Path,
    feed_dir: Path,
    expected_readmes: dict[str, str],
    expected_version: str | None = None,
) -> dict[str, str]:
    """Verify every expected package's .nupkg <id>, <version>, <readme>, and bytes offline."""
    try:
        feed_index = scan_local_feed(feed_dir)
    except VerificationError as exc:
        raise SampleError("D-PACKAGE", str(exc)) from exc

    verified_versions: dict[str, str] = {}
    targets = expected_readmes
    if not targets:
        # When inspecting an ad-hoc feed without explicit projects, verify all .nupkg files against README.md.
        targets = {}
        for entries in feed_index.values():
            for _path, actual_id, _ver, _payload in entries:
                targets[actual_id] = "README.md"
        if not targets:
            raise SampleError("D-PACKAGE", "local feed contains no .nupkg files")

    for pkg_id, rel_readme in targets.items():
        candidates = feed_index.get(pkg_id.casefold(), [])
        if not candidates:
            raise SampleError("D-PACKAGE", f"{pkg_id}: missing .nupkg in local feed", file=rel_readme)
        if expected_version is not None:
            matched = [
                entry for entry in candidates
                if versions_match(entry[2], expected_version, allow_prerelease=True)
            ]
            if not matched:
                found = ", ".join(entry[2] for entry in candidates)
                raise SampleError(
                    "D-PACKAGE",
                    f"{pkg_id}: local feed version ({found}) differs from expected {expected_version}",
                    file=rel_readme,
                )
            if len(matched) > 1:
                raise SampleError("D-PACKAGE", f"{pkg_id}: ambiguous .nupkg archives in local feed", file=rel_readme)
            _path, _actual_id, actual_version, payload = matched[0]
        else:
            if len(candidates) > 1:
                raise SampleError(
                    "D-PACKAGE",
                    f"{pkg_id}: multiple .nupkg archives in local feed; specify --version",
                    file=rel_readme,
                )
            _path, _actual_id, actual_version, payload = candidates[0]

        try:
            inspected = inspect_nupkg(
                payload,
                pkg_id,
                expected_version if expected_version is not None else actual_version,
                allow_prerelease=True,
            )
            source_path = repo_root / rel_readme
            if not source_path.is_file():
                raise VerificationError(f"expected source README missing: {rel_readme}")
            if normalize(inspected.content) != normalize(source_path.read_bytes()):
                raise VerificationError(f"packed README differs from {rel_readme}")
        except VerificationError as exc:
            raise SampleError("D-PACKAGE", f"{pkg_id}: {exc}", file=rel_readme) from exc
        except (OSError, ValueError, ElementTree.ParseError) as exc:
            raise SampleError(
                "D-PACKAGE",
                f"{pkg_id}: unreadable archive or README ({type(exc).__name__})",
                file=rel_readme,
            ) from exc

        verified_versions[inspected.package_id] = inspected.version

    return verified_versions


def write_isolated_nuget_config(config_path: Path, feed_dir: Path, cache_dir: Path) -> None:
    """Write a NuGet.Config that clears all sources and fallback folders and exposes only feed_dir."""
    xml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<configuration>\n"
        "  <packageSources>\n"
        "    <clear />\n"
        f'    <add key="local-sample-feed" value="{xml_escape(str(feed_dir.resolve()))}" />\n'
        "  </packageSources>\n"
        "  <fallbackPackageFolders>\n"
        "    <clear />\n"
        "  </fallbackPackageFolders>\n"
        "  <config>\n"
        f'    <add key="globalPackagesFolder" value="{xml_escape(str(cache_dir.resolve()))}" />\n'
        "  </config>\n"
        "</configuration>\n"
    )
    config_path.write_text(xml, encoding="utf-8")


def write_consumer_project(
    consumer_dir: Path,
    sample: SampleGroup,
    tfm: str,
    package_refs: list[tuple[str, str]],
    feed_dir: Path,
    cache_dir: Path,
) -> tuple[Path, Path, list[Path]]:
    """Materialize an isolated consumer project from an extracted AD-9 sample group."""
    consumer_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    nuget_config = consumer_dir / "NuGet.Config"
    write_isolated_nuget_config(nuget_config, feed_dir, cache_dir)

    written_files: list[Path] = []
    for index, block in enumerate(sample.type_blocks, start=1):
        type_file = consumer_dir / f"SampleTypes{index}.cs"
        type_file.write_text(block.content + "\n", encoding="utf-8")
        written_files.append(type_file)

    program_file = consumer_dir / "Program.cs"
    program_file.write_text(sample.program_block.content + "\n", encoding="utf-8")
    written_files.append(program_file)

    refs_xml = "\n".join(
        f'    <PackageReference Include="{xml_escape(pkg_id)}" Version="{xml_escape(ver)}" />'
        for pkg_id, ver in package_refs
    )
    csproj = consumer_dir / f"{sample.consumer_name}.csproj"
    csproj.write_text(
        '<Project Sdk="Microsoft.NET.Sdk">\n'
        "  <PropertyGroup>\n"
        "    <OutputType>Exe</OutputType>\n"
        f"    <TargetFramework>{xml_escape(tfm)}</TargetFramework>\n"
        "    <ImplicitUsings>enable</ImplicitUsings>\n"
        "    <Nullable>enable</Nullable>\n"
        "    <TreatWarningsAsErrors>false</TreatWarningsAsErrors>\n"
        "    <RestoreIgnoreFailedSources>false</RestoreIgnoreFailedSources>\n"
        "  </PropertyGroup>\n"
        "  <ItemGroup>\n"
        f"{refs_xml}\n"
        "  </ItemGroup>\n"
        "</Project>\n",
        encoding="utf-8",
    )
    return csproj, nuget_config, written_files


def compare_stdout_lines(actual: str, expected: str) -> str | None:
    """Compare stdout and expected output strictly line by line; return unified diff on mismatch."""
    actual_lines = actual.replace("\r\n", "\n").splitlines()
    expected_lines = expected.replace("\r\n", "\n").splitlines()
    if actual_lines == expected_lines:
        return None
    diff = difflib.unified_diff(
        expected_lines,
        actual_lines,
        fromfile="expected",
        tofile="actual",
        lineterm="",
    )
    return "\n".join(diff)


def resolve_sample_references(
    sample: SampleGroup,
    feed_versions: dict[str, str],
) -> list[tuple[str, str]]:
    """Select exact (packageId, version) pairs from the isolated feed for a sample consumer."""
    by_folded = {pkg_id.casefold(): (pkg_id, ver) for pkg_id, ver in feed_versions.items()}
    if sample.install_packages:
        refs = []
        for req in sample.install_packages:
            match = by_folded.get(req.casefold())
            if match is None:
                raise SampleError(
                    "D-QUICKSTART",
                    f"sample installs '{req}' which is not present in the isolated local feed",
                    file=sample.source_file,
                    line=sample.line,
                )
            refs.append(match)
        return refs

    if sample.owner_package_id is not None:
        match = by_folded.get(sample.owner_package_id.casefold())
        if match is None:
            raise SampleError(
                "D-PACKAGE",
                f"package '{sample.owner_package_id}' is missing from the isolated local feed",
                file=sample.source_file,
                line=sample.line,
            )
        return [match]

    if not feed_versions:
        raise SampleError(
            "D-PACKAGE",
            "isolated local feed contains no verified packages",
            file=sample.source_file,
            line=sample.line,
        )
    if len(feed_versions) == 1:
        return list(feed_versions.items())

    raise SampleError(
        "D-QUICKSTART",
        "root sample must declare 'dotnet add package <PackageId>' when the local feed contains multiple packages",
        file=sample.source_file,
        line=sample.line,
    )


def run_consumer_sample(
    sample: SampleGroup,
    feed_dir: Path,
    feed_versions: dict[str, str],
    tfm: str,
    *,
    runner=subprocess.run,
) -> dict:
    """Restore, build, run, and compare stdout for one AD-9 sample in an isolated temp workspace."""
    package_refs = resolve_sample_references(sample, feed_versions)
    with tempfile.TemporaryDirectory(prefix="hexalith-sample-") as tmp:
        tmp_path = Path(tmp)
        consumer_dir = tmp_path / "consumer"
        cache_dir = tmp_path / "packages"
        csproj, nuget_config, source_files = write_consumer_project(
            consumer_dir, sample, tfm, package_refs, feed_dir, cache_dir
        )
        env = {
            **os.environ,
            "NUGET_PACKAGES": str(cache_dir.resolve()),
            "DOTNET_NOLOGO": "1",
            "DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER": "1",
        }

        restore_cmd = [
            "dotnet",
            "restore",
            str(csproj),
            "--configfile",
            str(nuget_config),
            "--packages",
            str(cache_dir),
        ]
        restore = runner(restore_cmd, cwd=str(consumer_dir), capture_output=True, text=True, env=env)
        if restore.returncode != 0:
            detail = (restore.stderr or restore.stdout or "").strip()
            raise SampleError(
                "D-QUICKSTART",
                f"consumer restore failed against isolated local feed: {detail}",
                file=sample.source_file,
                line=sample.line,
            )

        build_cmd = [
            "dotnet",
            "build",
            str(csproj),
            "--configuration",
            "Release",
            "--no-restore",
        ]
        build = runner(build_cmd, cwd=str(consumer_dir), capture_output=True, text=True, env=env)
        if build.returncode != 0:
            detail = (build.stderr or build.stdout or "").strip()
            raise SampleError(
                "D-QUICKSTART",
                f"consumer build failed: {detail}",
                file=sample.source_file,
                line=sample.line,
            )

        run_cmd = [
            "dotnet",
            "run",
            "--project",
            str(csproj),
            "--configuration",
            "Release",
            "--no-build",
        ]
        run_res = runner(run_cmd, cwd=str(consumer_dir), capture_output=True, text=True, env=env)
        if run_res.returncode != 0:
            detail = (run_res.stderr or run_res.stdout or "").strip()
            raise SampleError(
                "D-QUICKSTART",
                f"consumer execution failed (exit {run_res.returncode}): {detail}",
                file=sample.source_file,
                line=sample.line,
            )

        diff = compare_stdout_lines(run_res.stdout, sample.expected_output)
        if diff is not None:
            raise SampleError(
                "D-QUICKSTART",
                f"sample stdout did not match expected text block:\n{diff}",
                file=sample.source_file,
                line=sample.line,
            )

        return {
            "sourceFile": sample.source_file,
            "section": sample.section,
            "line": sample.line,
            "targetFramework": tfm,
            "consumerName": sample.consumer_name,
            "sourceFiles": [p.name for p in source_files],
            "packages": [{"packageId": pid, "version": ver} for pid, ver in package_refs],
            "status": "PASS",
        }


def has_section(markdown: str, heading_name: str) -> bool:
    """Return True when markdown contains the named heading outside code fences."""
    try:
        extract_section(markdown, heading_name)
    except SampleError:
        return False
    return True


def _resolve_readme_owner(
    repo_root: Path,
    rel: str,
    readme_to_pkg: dict[str, str],
) -> str:
    if rel in readme_to_pkg:
        return readme_to_pkg[rel]
    parent_dir = (repo_root / rel).parent
    if parent_dir.is_dir():
        csprojs = sorted(p for p in parent_dir.glob("*.csproj") if p.is_file() and not p.is_symlink())
        if len(csprojs) == 1:
            csproj_rel = csprojs[0].resolve().relative_to(repo_root.resolve()).as_posix()
            try:
                pkg_id, _packable = project_id(_LocalTree(repo_root), csproj_rel)
                return pkg_id
            except ValueError:
                pass
    return PurePosixPath(rel).parent.name


def collect_readme_targets(
    repo_root: Path,
    *,
    explicit_readmes: list[Path] | None = None,
    module_row: dict | None = None,
    all_readmes: bool = False,
    explicit_projects: list[Path] | None = None,
    section: str | None = None,
) -> list[tuple[str, bool, str | None]]:
    """Return [(relative_readme_path, is_root, owner_package_id), ...]."""
    if explicit_readmes:
        readme_to_pkg: dict[str, str] = {}
        try:
            projects = discover_packable_projects(
                repo_root,
                module_row=module_row,
                explicit_projects=explicit_projects,
            )
        except SampleError:
            projects = {}
        for pkg_id, csproj_rel in sorted(projects.items(), key=lambda item: item[1]):
            local_readme = PurePosixPath(csproj_rel).with_name("README.md").as_posix()
            if local_readme != "README.md" and local_readme not in readme_to_pkg:
                readme_to_pkg[local_readme] = pkg_id

        targets = []
        for path in explicit_readmes:
            resolved = path if path.is_absolute() else (repo_root / path)
            try:
                rel = resolved.resolve().relative_to(repo_root.resolve()).as_posix()
            except ValueError as exc:
                raise SampleError("D-QUICKSTART", f"README {path} is outside repository root") from exc
            is_root = rel == "README.md"
            owner = None if is_root else _resolve_readme_owner(repo_root, rel, readme_to_pkg)
            targets.append((rel, is_root, owner))
        return targets

    quickstarts = module_row.get("quickstarts") if module_row is not None else None
    include_root = section is not None or quickstarts is None or "Use the package" in quickstarts
    targets: list[tuple[str, bool, str | None]] = [("README.md", True, None)] if include_root else []
    if all_readmes:
        if module_row is not None:
            for rel in sorted(module_row["packages"]["projectReadmes"]):
                targets.append((rel, False, PurePosixPath(rel).parent.name))
        else:
            projects = discover_packable_projects(repo_root)
            seen_readmes: set[str] = set()
            for pkg_id, csproj_rel in sorted(projects.items(), key=lambda item: item[1]):
                local_readme = PurePosixPath(csproj_rel).with_name("README.md").as_posix()
                if local_readme != "README.md" and local_readme not in seen_readmes and (repo_root / local_readme).is_file():
                    seen_readmes.add(local_readme)
                    targets.append((local_readme, False, pkg_id))
    return targets


def verify_samples(
    repo_root: Path,
    *,
    module_row: dict | None = None,
    explicit_readmes: list[Path] | None = None,
    all_readmes: bool = False,
    section: str | None = None,
    pack: bool = False,
    explicit_projects: list[Path] | None = None,
    local_feed: Path | None = None,
    version: str | None = None,
    tfm: str | None = None,
    extract_only: bool = False,
    runner=subprocess.run,
) -> dict:
    """Extract AD-9 README samples, verify packed nuspec READMEs, and run isolated consumers."""
    readme_targets = collect_readme_targets(
        repo_root,
        explicit_readmes=explicit_readmes,
        module_row=module_row,
        all_readmes=all_readmes,
        explicit_projects=explicit_projects,
        section=section,
    )
    if module_row is not None and explicit_readmes is None and section is None:
        quickstarts = module_row.get("quickstarts")
        if isinstance(quickstarts, list) and "Use the package" not in quickstarts and "Use the tool" in quickstarts:
            root_readme = repo_root / "README.md"
            if not root_readme.is_file():
                raise SampleError("D-QUICKSTART", "README file not found: README.md", file="README.md")
            markdown = root_readme.read_text(encoding="utf-8-sig")
            _title, _line, section_lines = extract_section(markdown, "Use the tool", source_file="README.md")
            parse_fenced_blocks(section_lines, source_file="README.md")

    all_samples: list[SampleGroup] = []
    for rel_path, is_root, owner_pkg in readme_targets:
        full_path = repo_root / rel_path
        if not full_path.is_file():
            raise SampleError("D-QUICKSTART", f"README file not found: {rel_path}", file=rel_path)
        markdown = full_path.read_text(encoding="utf-8-sig")
        if not is_root and not explicit_readmes and section is None and not has_section(markdown, "Usage"):
            continue
        extracted = extract_samples(
            markdown,
            source_file=rel_path,
            is_root=is_root,
            section=section,
            owner_package_id=owner_pkg,
        )
        all_samples.extend(extracted)

    if extract_only or (not pack and local_feed is None):
        return {
            "mode": "extract-only",
            "passed": True,
            "samples": [
                {
                    "sourceFile": s.source_file,
                    "section": s.section,
                    "line": s.line,
                    "typeFiles": len(s.type_blocks),
                    "installPackages": list(s.install_packages),
                    "hasPrompt": s.has_prompt,
                    "status": "PASS",
                }
                for s in all_samples
            ],
        }

    resolved_tfm = resolve_target_framework(repo_root, tfm, runner=runner)

    with tempfile.TemporaryDirectory(prefix="hexalith-feed-") as temp_feed_str:
        feed_dir = local_feed.resolve() if local_feed is not None else Path(temp_feed_str).resolve()
        expected_version = version
        expected_readmes: dict[str, str] = {}

        if pack:
            expected_version = make_local_version(version)
            projects = discover_packable_projects(
                repo_root,
                module_row=module_row,
                explicit_projects=explicit_projects,
            )
            expected_readmes = mapped_readme_paths(repo_root, projects, module_row=module_row)
            pack_projects(repo_root, projects, feed_dir, expected_version, runner=runner)
        elif explicit_projects:
            projects = discover_packable_projects(repo_root, explicit_projects=explicit_projects)
            expected_readmes = mapped_readme_paths(repo_root, projects, module_row=module_row)
        elif module_row is not None:
            expected_readmes = approved_readme_paths(module_row)
        else:
            projects = discover_packable_projects(repo_root)
            expected_readmes = mapped_readme_paths(repo_root, projects)

        feed_versions = verify_feed_readmes(repo_root, feed_dir, expected_readmes, expected_version)
        results = [
            run_consumer_sample(sample, feed_dir, feed_versions, resolved_tfm, runner=runner)
            for sample in all_samples
        ]

    return {
        "mode": "pack-and-run" if pack else "local-feed-run",
        "passed": True,
        "targetFramework": resolved_tfm,
        "localVersion": expected_version,
        "verifiedPackages": feed_versions,
        "samples": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="repository root directory (default: current directory or --module checkout)")
    parser.add_argument("--module", help="confirmed publisher name in docs/module-registry.json")
    parser.add_argument("--registry", type=Path, default=ROOT / "docs/module-registry.json", help="path to module-registry.json")
    parser.add_argument("--readme", type=Path, action="append", help="specific README file(s) to validate (repeatable)")
    parser.add_argument("--all-readmes", action="store_true", help="include mapped package READMEs in addition to root README.md")
    parser.add_argument("--section", help="override target Markdown heading (default: 'Use the package' for root, 'Usage' for package README)")
    parser.add_argument("--pack", action="store_true", help="pack projects in Release into an isolated temporary feed at a unique local version")
    parser.add_argument("--project", type=Path, action="append", help="specific .csproj file(s) to pack (repeatable)")
    parser.add_argument("--local-feed", type=Path, help="directory containing .nupkg archives (or pack destination when combined with --pack)")
    parser.add_argument("--version", help="explicit local SemVer version to pack or expect")
    parser.add_argument("--tfm", help="override consumer target framework (default: net<major>.0 from global.json)")
    parser.add_argument("--extract-only", action="store_true", help="validate AD-9 fence syntax without running dotnet or checking .nupkg files")
    parser.add_argument("--json", action="store_true", help="emit structured JSON output")
    args = parser.parse_args(argv)

    if args.extract_only and (args.pack or args.local_feed is not None):
        parser.error("--extract-only cannot be combined with --pack or --local-feed")

    try:
        module_row = None
        if args.module:
            registry = json.loads(args.registry.read_text(encoding="utf-8"))
            module_row = select_publishers(registry, args.module)[0]
            repo_root = args.repo if args.repo is not None else (ROOT / "references" / args.module)
        else:
            repo_root = args.repo if args.repo is not None else Path.cwd()

        report = verify_samples(
            repo_root,
            module_row=module_row,
            explicit_readmes=args.readme,
            all_readmes=args.all_readmes,
            section=args.section,
            pack=args.pack,
            explicit_projects=args.project,
            local_feed=args.local_feed,
            version=args.version,
            tfm=args.tfm,
            extract_only=args.extract_only,
        )
    except (SampleError, VerificationError) as exc:
        if args.json:
            print(
                json.dumps(
                    {
                        "passed": False,
                        "error": str(exc),
                        "rule": exc.rule if isinstance(exc, SampleError) else "D-PACKAGE",
                    },
                    indent=2,
                )
            )
        else:
            print(f"FAIL {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        message = f"unexpected error ({type(exc).__name__}): {exc}"
        if args.json:
            print(json.dumps({"passed": False, "error": message}, indent=2))
        else:
            print(f"FAIL {message}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for entry in report["samples"]:
            print(
                f"PASS {entry['sourceFile']}:{entry['line']} "
                f"[{entry['section']}] ({report['mode']})"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
