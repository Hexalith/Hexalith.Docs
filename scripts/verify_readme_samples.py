#!/usr/bin/env python3
"""Validate and execute README package samples against an isolated same-source NuGet feed."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
import difflib
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from xml.sax.saxutils import escape as xml_escape

from markdown_utils import FencedBlock, INLINE_CODE_RE, PROMPT_PREFIX, is_prompt, scan_markdown
from registry_sources import MANIFESTS, GitTree, package_projects, project_id, repo_path
from verify_published_readmes import (
    LOCAL_VERSION,
    ROOT,
    VerificationError,
    approved_readme_paths,
    inspect_nupkg,
    normalize,
    scan_local_feed,
    select_publishers,
    versions_match,
)

UPSTREAM = "https://api.nuget.org/v3/index.json"
DOTNET_TIMEOUT = 180
TOOL_COMMANDS = {
    "Hexalith.Builds.Module.Cli": "hexalith-module",
    "Hexalith.Builds.Evidence.Cli": "hexalith-evidence",
    "Hexalith.McpCli": "hexalith",
}
INSTALL_FENCE_LANGS = frozenset({"sh", "bash", "shell", "pwsh", "powershell", "console"})
DOTNET_ADD_PACKAGE_RE = re.compile(
    r"""\bdotnet\s+(?:add\s+(?:[^\s;&|]+\s+)?package|package\s+add)\s+(?:"([A-Za-z0-9][A-Za-z0-9_.-]*)"|'([A-Za-z0-9][A-Za-z0-9_.-]*)'|([A-Za-z0-9][A-Za-z0-9_.-]*))"""
)
DOTNET_NEW_CONSOLE_RE = re.compile(
    r"\bdotnet\s+new\s+console\b[^\n;&|]*(?:--name|-n)\s+([A-Za-z_][A-Za-z0-9_.-]*)"
)
README_TFM = "net11.0"
SDK_VERSION = re.compile(r"11\.0\.[0-9]{3}")
SKIP_DIRS = frozenset({"bin", "obj", ".git", "references", "node_modules"})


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
    return f"0.0.0-sample.v{secrets.token_hex(12)}"


def extract_section(markdown: str, heading_name: str, *, source_file: str = "README.md"):
    """Read the selected heading and its fences, preserving the shared scanner's context."""
    target = " ".join(heading_name.lstrip("# ").casefold().split())
    heading = None
    blocks = []
    for item in scan_markdown(markdown):
        if isinstance(item, FencedBlock):
            if heading:
                if not item.closed:
                    raise SampleError("D-QUICKSTART", "unclosed code fence in sample section",
                                      file=source_file, line=item.line)
                blocks.append(item)
        elif item.heading:
            if heading and item.heading.level <= heading.level:
                break
            if not heading and item.sections[-1] == target:
                heading = item.heading
    if not heading:
        raise SampleError("D-QUICKSTART", f"required sample section '{heading_name}' not found", file=source_file)
    return heading, blocks


def _prompt(block: FencedBlock, source_file: str) -> bool:
    if not is_prompt(block):
        return False
    if block.language != "text":
        raise SampleError("D-PROMPT", "prompt block must use a 'text' code fence", file=source_file, line=block.line)
    if block.first_nonempty != PROMPT_PREFIX:
        raise SampleError("D-PROMPT", f"prompt must begin with '{PROMPT_PREFIX}' on its own line",
                          file=source_file, line=block.line)
    return True


def _commands(block: FencedBlock):
    for line in block.content.splitlines():
        visible = INLINE_CODE_RE.sub(" ", line).split("#", 1)[0]
        for command in re.split(r"&&|;|\|\|", visible):
            command = command.strip().removeprefix("$ ")
            if command:
                yield command


def _installed_tool(command: str) -> str | None:
    """Read the package operand without treating option arguments as package IDs."""
    try:
        args = iter(shlex.split(command)[3:])
    except ValueError:
        return None
    for word in args:
        if not word.startswith("-"):
            return word.split("@")[0].casefold()
        if word in {"--tool-path", "--version", "--add-source", "--configfile", "--tool-manifest",
                    "--arch", "-a", "--framework", "--verbosity", "-v", "--source"}:
            next(args, None)
    return None


def extract_tool(markdown: str, module_row: dict, source_file: str) -> dict:
    """Check the documented tool sequence without executing README shell commands."""
    heading, blocks = extract_section(markdown, "Use the tool", source_file=source_file)
    tool = first = output = None
    prompt = False
    for block in blocks:
        if _prompt(block, source_file):
            if not output or prompt:
                raise SampleError("D-PROMPT", "place one prompt after the tool output",
                                  file=source_file, line=block.line)
            prompt = True
        elif block.language in INSTALL_FENCE_LANGS and not output:
            for command in _commands(block):
                words = command.split()
                if words[:3] == ["dotnet", "tool", "install"]:
                    operand = _installed_tool(command)
                    for package in module_row["packages"]["ids"]:
                        if package in TOOL_COMMANDS and package.casefold() == operand:
                            tool = package
                            break
                elif tool and not first:
                    if words[:3] == ["dotnet", "tool", "run"]:
                        words = words[3:]
                    if not words:
                        continue
                    executable = words[0].strip("'\"").replace("\\", "/")
                    if PurePosixPath(executable).name.removesuffix(".exe") == TOOL_COMMANDS[tool]:
                        first = command
        elif block.language == "text" and first and not output and block.content.strip():
            output = block.content
        else:
            raise SampleError("D-QUICKSTART", "expected tool installation, first command and text output in order",
                              file=source_file, line=block.line)
    if not output:
        raise SampleError("D-QUICKSTART", "missing tool installation, first command or text output",
                          file=source_file, line=heading.line)
    return {"sourceFile": source_file, "section": heading.title, "line": heading.line,
            "installPackages": [tool], "firstCommand": first, "expectedOutput": output,
            "hasPrompt": prompt, "status": "PASS"}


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
    heading, blocks = extract_section(markdown, section_name, source_file=source_file)
    groups = []
    installs = {}
    consumer_name = "SampleConsumer"
    code = []
    pending_install = None

    for block in blocks:
        if _prompt(block, source_file):
            if code or pending_install or not groups:
                raise SampleError("D-PROMPT", "place the prompt after the expected-output text block",
                                  file=source_file, line=block.line)
            if groups[-1].has_prompt:
                raise SampleError("D-PROMPT", "expected at most one quickstart prompt block after sample output",
                                  file=source_file, line=block.line)
            groups[-1] = replace(groups[-1], has_prompt=True)
        elif block.language == "csharp":
            code.append(block)
            pending_install = None
        elif code:
            if block.language != "text":
                raise SampleError("D-QUICKSTART", "expected a 'text' output fence directly after consecutive csharp blocks",
                                  file=source_file, line=block.line)
            if not block.content.strip():
                raise SampleError("D-QUICKSTART", "expected-output text block cannot be empty",
                                  file=source_file, line=block.line)
            groups.append(SampleGroup(
                source_file=source_file, section=heading.title, line=code[0].line,
                install_packages=tuple(installs.values()), consumer_name=consumer_name,
                type_blocks=tuple(code[:-1]), program_block=code[-1], expected_output=block.content,
                owner_package_id=owner_package_id,
            ))
            code = []
            installs = {}
            consumer_name = "SampleConsumer"
        elif block.language in INSTALL_FENCE_LANGS:
            pending_install = block.line
            for command in _commands(block):
                if match := DOTNET_NEW_CONSOLE_RE.match(command):
                    consumer_name = match[1]
                if match := DOTNET_ADD_PACKAGE_RE.match(command):
                    package_id = next(group for group in match.groups() if group is not None)
                    installs.setdefault(package_id.casefold(), package_id)
        else:
            raise SampleError("D-QUICKSTART", "expected exactly one 'text' output block after csharp blocks",
                              file=source_file, line=block.line)
    if code:
        raise SampleError("D-QUICKSTART", "missing expected-output 'text' block directly after csharp blocks",
                          file=source_file, line=code[-1].line)
    if not groups:
        raise SampleError("D-QUICKSTART", f"no csharp sample block found in section '{heading.title}'",
                          file=source_file, line=heading.line)
    if pending_install:
        raise SampleError("D-QUICKSTART", "trailing install fence has no following csharp sample block",
                          file=source_file, line=pending_install)
    return groups


def _dotnet(runner, cmd, cwd, *, rule="D-QUICKSTART", env=None):
    """subprocess.run terminates and waits for the process on timeout."""
    try:
        return runner(cmd, cwd=str(cwd), capture_output=True, text=True, env=env, timeout=DOTNET_TIMEOUT)
    except subprocess.TimeoutExpired as exc:
        raise SampleError(rule, f"dotnet {cmd[1]} timed out after {exc.timeout} seconds") from exc


def require_framework(tfm: str) -> None:
    if tfm != README_TFM:
        raise SampleError("D-PREREQUISITES", f"README samples require {README_TFM}")


def check_sdk(directory: Path, runner, env=None) -> None:
    result = _dotnet(runner, ["dotnet", "--version"], directory, rule="D-PREREQUISITES", env=env)
    if result.returncode or not SDK_VERSION.fullmatch(result.stdout.strip()):
        raise SampleError("D-PREREQUISITES", "README samples require the .NET 11 SDK")


def resolve_target_framework(
    repo_root: Path,
    explicit_tfm: str | None = None,
    *,
    packing: bool = False,
    runner=subprocess.run,
) -> str:
    """Validate the publisher SDK even when the caller supplied the target."""
    if explicit_tfm is not None:
        require_framework(explicit_tfm)

    global_json = repo_root / "global.json"
    has_pin = global_json.is_file()
    if has_pin:
        try:
            data = json.loads(global_json.read_text(encoding="utf-8-sig"))
            sdk_version = data["sdk"]["version"]
            if not SDK_VERSION.fullmatch(sdk_version):
                raise ValueError("unsupported SDK")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise SampleError(
                "D-PREREQUISITES",
                "Set sdk.version to a .NET 11 SDK version (11.0.xxx).",
                file="global.json",
                line=1,
            ) from exc

    # Roll-forward can select a different major from the one requested in global.json.
    if packing or not has_pin:
        check_sdk(repo_root, runner)
    return README_TFM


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
            paths = set(MANIFESTS) | {"README.md", "src", "test", "tests"}
            tree = GitTree(repo_root, revision, paths, include_root_projects=True)
        else:
            tree = _LocalTree(repo_root)
        try:
            projects = package_projects(tree, source)
            difference = set(projects) ^ set(module_row["packages"]["ids"])
            if difference:
                raise SampleError("D-PACKAGE", f"project IDs differ from inventory: {sorted(difference)}")
            return projects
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
            "--no-restore",
            "--output",
            str(resolved_feed),
            f"-p:PackageVersion={version}",
            f"-p:Version={version}",
            f"-p:MinVerVersionOverride={version}",
        ]
        result = _dotnet(runner, cmd, repo_root, rule="D-PACKAGE", env=env)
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


def write_isolated_nuget_config(
    config_path: Path, feed_dir: Path, cache_dir: Path, feed_versions: dict[str, str | None], upstream: str = UPSTREAM,
) -> None:
    """Exact local IDs outrank the upstream wildcard, including for transitive packages."""
    if "://" not in upstream:
        # A relative directory belongs to the caller, not the temporary consumer.
        upstream = str(Path(upstream).resolve())
    config = ElementTree.Element("configuration")
    sources = ElementTree.SubElement(config, "packageSources")
    ElementTree.SubElement(sources, "clear")
    ElementTree.SubElement(sources, "add", key="local-sample-feed", value=str(feed_dir.resolve()))
    ElementTree.SubElement(sources, "add", key="upstream", value=upstream)
    mapping = ElementTree.SubElement(config, "packageSourceMapping")
    local = ElementTree.SubElement(mapping, "packageSource", key="local-sample-feed")
    for package_id in sorted(feed_versions):
        ElementTree.SubElement(local, "package", pattern=package_id)
    external = ElementTree.SubElement(mapping, "packageSource", key="upstream")
    ElementTree.SubElement(external, "package", pattern="*")
    ElementTree.SubElement(ElementTree.SubElement(config, "fallbackPackageFolders"), "clear")
    settings = ElementTree.SubElement(config, "config")
    ElementTree.SubElement(settings, "add", key="globalPackagesFolder", value=str(cache_dir.resolve()))
    ElementTree.indent(config)
    ElementTree.ElementTree(config).write(config_path, encoding="utf-8", xml_declaration=True)


def write_consumer_project(
    consumer_dir: Path,
    sample: SampleGroup,
    tfm: str,
    package_refs: list[tuple[str, str]],
    feed_dir: Path,
    cache_dir: Path,
    feed_versions: dict[str, str | None],
    upstream: str = UPSTREAM,
) -> tuple[Path, Path, list[Path]]:
    """Materialize an isolated consumer project from an extracted AD-9 sample group."""
    require_framework(tfm)
    consumer_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    nuget_config = consumer_dir / "NuGet.Config"
    write_isolated_nuget_config(nuget_config, feed_dir, cache_dir, feed_versions, upstream)

    written_files: list[Path] = []
    for index, block in enumerate(sample.type_blocks, start=1):
        type_file = consumer_dir / f"SampleTypes{index}.cs"
        type_file.write_text(block.content + "\n", encoding="utf-8")
        written_files.append(type_file)

    program_file = consumer_dir / "Program.cs"
    program_file.write_text(sample.program_block.content + "\n", encoding="utf-8")
    written_files.append(program_file)

    refs_xml = "\n".join(
        f'    <PackageReference Include="{xml_escape(pkg_id)}" Version="[{xml_escape(ver)}]" />'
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

    return sorted(feed_versions.items())


def check_restored_versions(
    consumer_dir: Path, package_refs: list[tuple[str, str]], feed_versions: dict[str, str | None],
):
    """Reject NuGet substitution anywhere in the resolved graph before compiling."""
    try:
        assets = json.loads((consumer_dir / "obj/project.assets.json").read_text(encoding="utf-8-sig"))
        libraries = assets["libraries"]
        if not isinstance(libraries, dict):
            raise ValueError("invalid libraries")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise SampleError("D-PACKAGE", "missing or invalid obj/project.assets.json") from exc

    verified = {name.casefold(): version for name, version in feed_versions.items()}
    missing = {name.casefold() for name, _ in package_refs}
    for key, metadata in libraries.items():
        name, _, version = key.partition("/")
        folded = name.casefold()
        if folded not in verified:
            continue
        if verified[folded] is None:
            raise SampleError("D-PACKAGE", f"restored {key} without a verified local version")
        if not isinstance(metadata, dict) or metadata.get("type") != "package" or not versions_match(
            version, verified[folded], allow_prerelease=True
        ):
            raise SampleError("D-PACKAGE", f"restored {key}, expected local package {name}/{verified[folded]}")
        missing.discard(folded)
    if missing:
        raise SampleError("D-PACKAGE", f"missing restored local packages: {sorted(missing)}")


def run_consumer_sample(
    sample: SampleGroup,
    feed_dir: Path,
    feed_versions: dict[str, str],
    tfm: str,
    *,
    reserved_ids: tuple[str, ...] = (),
    global_json: Path | None = None,
    upstream: str = UPSTREAM,
    runner=subprocess.run,
) -> dict:
    """Restore, build, run, and compare stdout for one AD-9 sample in an isolated temp workspace."""
    package_refs = resolve_sample_references(sample, feed_versions)
    # --project limits which archives are verified, never which IDs must stay local.
    local_versions = dict.fromkeys(reserved_ids) | feed_versions
    with tempfile.TemporaryDirectory(prefix="hexalith-sample-") as tmp:
        tmp_path = Path(tmp)
        if global_json is not None and global_json.is_file():
            shutil.copyfile(global_json, tmp_path / "global.json")
        consumer_dir = tmp_path / "consumer"
        cache_dir = tmp_path / "packages"
        csproj, nuget_config, source_files = write_consumer_project(
            consumer_dir, sample, tfm, package_refs, feed_dir, cache_dir, local_versions, upstream
        )
        env = {
            **os.environ,
            "NUGET_PACKAGES": str(cache_dir.resolve()),
            "DOTNET_NOLOGO": "1",
            "DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER": "1",
        }

        # Environment overrides can otherwise add sources or package folders to a clean config.
        for key in list(env):
            if key.casefold() in {"nuget_fallback_packages", "restoresources", "restoreadditionalsources",
                                  "restoreadditionalprojectsources", "restorefallbackfolders",
                                  "restoreadditionalprojectfallbackfolders"}:
                del env[key]

        check_sdk(consumer_dir, runner, env)
        restore_cmd = [
            "dotnet",
            "restore",
            str(csproj),
            "--configfile",
            str(nuget_config),
            "--packages",
            str(cache_dir),
        ]
        restore = _dotnet(runner, restore_cmd, consumer_dir, env=env)
        if restore.returncode != 0:
            detail = (restore.stderr or restore.stdout or "").strip()
            raise SampleError(
                "D-QUICKSTART",
                f"consumer restore failed against isolated local feed: {detail}",
                file=sample.source_file,
                line=sample.line,
            )

        check_restored_versions(consumer_dir, package_refs, local_versions)

        build_cmd = [
            "dotnet",
            "build",
            str(csproj),
            "--configuration",
            "Release",
            "--no-restore",
        ]
        build = _dotnet(runner, build_cmd, consumer_dir, env=env)
        if build.returncode != 0:
            detail = (build.stderr or build.stdout or "").strip()
            raise SampleError(
                "D-QUICKSTART",
                f"consumer build failed: {detail}",
                file=sample.source_file,
                line=sample.line,
            )

        # Execute in the timed process itself so a timeout also stops the sample.
        assembly = consumer_dir / "bin" / "Release" / tfm / f"{csproj.stem}.dll"
        run_cmd = ["dotnet", "exec", str(assembly)]
        run_res = _dotnet(runner, run_cmd, consumer_dir, env=env)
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
    return any(
        not isinstance(item, FencedBlock) and item.heading and item.sections[-1] == heading_name.casefold()
        for item in scan_markdown(markdown)
    )


def collect_readme_targets(
    repo_root: Path,
    *,
    explicit_readmes: list[Path] | None = None,
    module_row: dict | None = None,
    all_readmes: bool = False,
) -> list[tuple[str, bool, str | None]]:
    """Return [(relative_readme_path, is_root, owner_package_id), ...]."""
    if explicit_readmes:
        targets = []
        for path in explicit_readmes:
            resolved = path if path.is_absolute() else (repo_root / path)
            try:
                rel = resolved.resolve().relative_to(repo_root.resolve()).as_posix()
            except ValueError as exc:
                raise SampleError("D-QUICKSTART", f"README {path} is outside repository root") from exc
            is_root = rel == "README.md"
            owner = None if is_root else PurePosixPath(rel).parent.name
            targets.append((rel, is_root, owner))
        return targets

    targets: list[tuple[str, bool, str | None]] = [("README.md", True, None)]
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
    upstream: str = UPSTREAM,
    extract_only: bool = False,
    runner=subprocess.run,
) -> dict:
    """Extract AD-9 README samples, verify packed nuspec READMEs, and run isolated consumers."""
    if tfm is not None:
        require_framework(tfm)
    readme_targets = collect_readme_targets(
        repo_root,
        explicit_readmes=explicit_readmes,
        module_row=module_row,
        all_readmes=all_readmes,
    )
    all_samples: list[SampleGroup] = []
    tools = []
    for rel_path, is_root, owner_pkg in readme_targets:
        full_path = repo_root / rel_path
        if not full_path.is_file():
            raise SampleError("D-QUICKSTART", f"README file not found: {rel_path}", file=rel_path)
        markdown = full_path.read_text(encoding="utf-8-sig")
        if not is_root and not explicit_readmes and section is None and not has_section(markdown, "Usage"):
            continue
        if (is_root and module_row and module_row.get("quickstarts") == ["Use the tool"]
                and section in (None, "Use the tool")):
            tools.append(extract_tool(markdown, module_row, rel_path))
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
            "samples": tools + [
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

    resolved_tfm = resolve_target_framework(repo_root, packing=pack, runner=runner) if all_samples or pack else None
    if local_feed is not None:
        local_feed = local_feed.resolve()

    with tempfile.TemporaryDirectory(prefix="hexalith-feed-") as temp_feed_str:
        feed_dir = Path(temp_feed_str).resolve() if pack or local_feed is None else local_feed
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
        reserved_ids = tuple(module_row["packages"]["ids"]) if module_row and explicit_projects else ()
        results = [
            run_consumer_sample(sample, feed_dir, feed_versions, resolved_tfm, reserved_ids=reserved_ids,
                                global_json=repo_root / "global.json", upstream=upstream, runner=runner)
            for sample in all_samples
        ]
        if pack and local_feed is not None:
            local_feed.mkdir(parents=True, exist_ok=True)
            for archive in feed_dir.glob("*.nupkg"):
                shutil.copyfile(archive, local_feed / archive.name)

    return {
        "mode": "pack-and-run" if pack else "local-feed-run",
        "passed": True,
        "targetFramework": resolved_tfm,
        "localVersion": expected_version,
        "verifiedPackages": feed_versions,
        "samples": tools + results,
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
    parser.add_argument("--upstream", default=UPSTREAM, help="consumer restore source for external packages and targeting packs (default: NuGet.org)")
    parser.add_argument("--tfm", help="confirm the README sample target (net11.0 only)")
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
            repo_root = args.repo if args.repo is not None else repo_path(ROOT, args.module)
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
            upstream=args.upstream,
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
