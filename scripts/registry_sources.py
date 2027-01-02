"""Read registry evidence from local Git objects without checking out or fetching."""
import json
import os
import re
import subprocess
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree

DOCS = "Hexalith.Docs"
EXTERNAL = "Hexalith.BmadSkills"
LEDGER = "_bmad-output/initiative-docs/launch-ledger.md"
REGISTRY = "docs/module-registry.json"
STANDARD = "docs/documentation-standard.md"
DOCS_CHECKERS = (
    "scripts/docs_paired_check.py",
    "scripts/markdown_utils.py",
    "scripts/check_output.py",
    "scripts/calibrate_planning.py",
    "scripts/live_link_check.py",
    "scripts/render_organization.py",
    "scripts/verify_published_readmes.py",
    "scripts/verify_readme_samples.py",
    "scripts/verify_agent_rules.py",
)
CATALOG = (REGISTRY, LEDGER, "README.md", "docs/overview.md", STANDARD,
           "scripts/validate_registry.py", "scripts/registry_sources.py", "scripts/inventory.py",
           *DOCS_CHECKERS)
CHECKER = "Github/lib/docs_check.py"
CHECKER_DIR = str(PurePosixPath(CHECKER).parent)
CI_CONFIG = ".github/hexalith-ci.json"
COPILOT = ".github/copilot-instructions.md"
MANIFESTS = {"tools/release-packages.json", "eng/release-packages.json"}
RULE = re.compile(r"\bD-[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*\b")


def repo_path(root: Path, name: str) -> Path:
    resolved = root.resolve()
    if name == DOCS:
        return resolved
    if name == EXTERNAL:
        return resolved.parent / "bmadskills"
    return resolved / "references" / name


def git_bytes(repo, *args):
    result = subprocess.run(
        ["git", "--no-replace-objects", "--literal-pathspecs", "-C", str(repo), *args],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""},
        capture_output=True,
    )
    if result.returncode:
        reason = result.stderr.decode(errors="replace").strip() or "missing evidence"
        raise ValueError(f"{repo}: git {args[0]} failed: {reason}")
    return result.stdout


def git(repo, *args):
    return git_bytes(repo, *args).decode("utf-8-sig")


def external_revision(ledger):
    """The external pin is recorded alongside exposure evidence in the ledger."""
    external = re.findall(r"^\| Hexalith\.BmadSkills \| `([a-f0-9]{40})` \|", ledger, re.M)
    if len(external) != 1:
        raise ValueError(f"{EXTERNAL}: expected one full external source revision in {LEDGER}")
    return external[0]


def source_pins(root, revision=None):
    """Use one Docs commit even if a submodule or the index has moved."""
    if revision is None:
        revision = git(root, "rev-parse", "--verify", "HEAD^{commit}").strip()
    declarations = git(root, "config", "--blob", f"{revision}:.gitmodules",
                       "--get-regexp", r"^submodule\..*\.path$").splitlines()
    paths = [line.partition(" ")[2] for line in declarations]
    links = {}
    for entry in git(root, "ls-tree", f"{revision}:references").splitlines():
        mode, kind, sha, name = entry.split(maxsplit=3)
        if (mode, kind) == ("160000", "commit"):
            links[name] = sha
    if len(links) != 19 or sorted(paths) != sorted("references/" + name for name in links):
        raise ValueError("expected 19 direct gitlinks matching the pinned .gitmodules")
    # This is a source identity only. Exposure review cannot approve an inventory.
    ledger = git(root, "show", f"{revision}:{LEDGER}")
    return {**links, DOCS: revision, EXTERNAL: external_revision(ledger)}


def preview_inputs(root, revision, registry, registry_path):
    """Only the canonical catalog and its supporting files can attest to a commit."""
    tree = GitTree(root, revision, CATALOG)
    changed = git(root, "diff", "--no-ext-diff", "--no-renames", "--name-only", revision,
                  "--", *CATALOG, ".github").splitlines()
    # Git diff can omit untracked files and changes hidden by index flags.
    for path in CATALOG:
        local = root / path
        if path not in changed and (
            path not in tree.files or not local.is_file() or local.resolve() != root.resolve() / path
            or local.read_bytes() != git_bytes(root, "cat-file", "blob", f"{revision}:{path}")
        ):
            changed.append(path)
    if registry_path is not None and registry_path.absolute() != (root / REGISTRY).absolute():
        changed.append(f"alternate registry {registry_path}")
    elif REGISTRY not in changed and registry != json.loads(git(root, "show", f"{revision}:{REGISTRY}")):
        changed.append(REGISTRY)
    return changed


def docs_changes(root, approved, current, verify_history):
    """Compare immutable trees, or withhold credit if shallow CI lacks ancestry."""
    if approved == current:
        return set()
    try:
        ancestor = git(root, "merge-base", approved, current).strip()
    except ValueError as error:
        if not verify_history and git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
            return None  # Offline CI can check recorded evidence but cannot grant credit.
        raise ValueError(f"{DOCS}: need history from {approved} to {current}: {error}") from error
    if ancestor != approved:
        raise ValueError(f"{DOCS}: {approved} is not an earlier Docs commit")
    changes = git(root, "diff", "--no-ext-diff", "--no-renames", "--ignore-submodules=none",
                  "--name-only", "-z", approved, current)
    return set(changes.split("\0")) - {""}


def package_input(path):
    inputs = {"src", "tests", "eng", "tools", ".github", "README.md",
              "Directory.Build.props", "Directory.Build.targets", "Directory.Packages.props"}
    return path.partition("/")[0] in inputs or ("/" not in path and path.endswith(".csproj"))


def docs_inventory_revision(root, packages, current, *, verify_history=True):
    """A later Docs commit can record approval of identical package inputs."""
    evidence = packages.get("ownerConfirmation")
    if not isinstance(evidence, dict) or evidence.get("status") != "confirmed":
        return current
    approved = evidence.get("sourceRevision")
    if not isinstance(approved, str) or not re.fullmatch("[a-f0-9]{40}", approved):
        return current
    changes = docs_changes(root, approved, current, verify_history)
    if changes is None:
        return None
    return current if any(map(package_input, changes)) else approved


def check_docs_review(root, reviewed, current, external, *, verify_history=True):
    """Allow a later evidence entry only for the same published and validated inputs."""
    changes = docs_changes(root, reviewed, current, verify_history)
    if changes is None:
        return False
    inputs = {"docs", "templates", "scripts", "references", ".gitmodules"}
    for path in sorted(changes):
        if package_input(path) or path.partition("/")[0] in inputs:
            raise ValueError(f"{DOCS}: review at {reviewed} predates a change to {path}")
    if LEDGER in changes and external_revision(git(root, "show", f"{reviewed}:{LEDGER}")) != external:
        raise ValueError(f"{DOCS}: review at {reviewed} predates a change to the {EXTERNAL} pin")
    return True


def check_module_review(root, reviewed, pins, repository, *, verify_history=True):
    """The Docs acceptance commit must include this module's hosted revision."""
    if reviewed == pins[DOCS]:
        return True
    if docs_changes(root, reviewed, pins[DOCS], verify_history) is None:
        return False
    if source_pins(root, reviewed).get(repository) != pins[repository]:
        raise ValueError(f"readability commit {reviewed} must pin {repository} at {pins[repository]}")
    return True


class GitTree:
    """Expose regular files at one immutable revision, without following symlinks."""

    def __init__(self, repo, revision, paths, *, include_root_projects=False):
        if not (repo / ".git").exists():
            raise ValueError(f"missing local repository {repo} for {revision}")
        if git(repo, "cat-file", "-t", revision).strip() != "commit":
            raise ValueError(f"{revision} is not a commit")
        if include_root_projects:
            paths.update(path for path in git(repo, "ls-tree", "-z", "--name-only", revision).split("\0")
                         if path.endswith(".csproj"))
        entries = git(repo, "ls-tree", "-rz", revision, "--", *sorted(paths)).split("\0")
        self.files = {entry.split("\t", 1)[1] for entry in entries
                      if entry.startswith(("100644 blob ", "100755 blob "))}
        self.symlinks = {entry.split("\t", 1)[1] for entry in entries if entry.startswith("120000 blob ")}
        self.repo = repo
        self.revision = revision

    def read(self, path):
        if path not in self.files:
            raise ValueError(f"missing source file {path}")
        return git(self.repo, "cat-file", "blob", f"{self.revision}:{path}")


def reject_symlinks(path):
    """Check every component before reading a local input, including a broken link."""
    for candidate in (*reversed(path.parents), path):
        if candidate.is_symlink():
            raise ValueError(f"unsafe preview path: symlink at {candidate}")


class DocsWorkingTree(GitTree):
    """Expose current Docs files, including untracked additions and excluding deletions."""

    def __init__(self, root):
        reject_symlinks(root)
        self.repo = root
        self.files = set()
        self.symlinks = set()
        paths = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
        # Skip unrelated links (e.g. editor integrations) without following them.
        checked = {"README.md", "AGENTS.md", "CLAUDE.md", "docs", "src", ".github", "templates"}
        directories = {root}
        for path in paths.split("\0"):
            if not path or path.startswith("references/"):
                continue
            # A tracked directory can be replaced by an ignored or broken link.
            local = root
            for part in path.split("/")[:-1]:
                local /= part
                if local not in directories:
                    if local.is_symlink():
                        raise ValueError(f"unsafe preview path: symlink at {local}")
                    directories.add(local)
            local = root / path
            if local.is_symlink():
                if path.partition("/")[0] in checked:
                    raise ValueError(f"unsafe preview path: symlink at {path}")
                self.symlinks.add(path)
            elif local.is_file():
                self.files.add(path)

    def read(self, path):
        if path not in self.files:
            raise ValueError(f"missing source file {path}")
        local = self.repo / path
        reject_symlinks(local)
        return local.read_text(encoding="utf-8-sig")


def docs_inputs(root, pins, registry_path=None, *, committed=False):
    """Select one Docs view for the default registry, standards, config and content."""
    tree = GitTree(root, pins[DOCS], []) if committed else DocsWorkingTree(root)
    if registry_path is None:
        content = tree.read(REGISTRY)
    else:
        reject_symlinks(registry_path)
        content = registry_path.read_text(encoding="utf-8-sig")
    return json.loads(content), tree


def project_properties(element, conditional=False):
    """Yield static project properties in order, flagging unevaluated branches."""
    for child in element:
        key = child.tag.rsplit("}", 1)[-1].lower()
        guarded = conditional or bool(child.get("Condition"))
        if key in ("propertygroup", "choose", "when", "otherwise"):
            yield from project_properties(child, guarded or key == "choose")
        elif key in ("packageid", "ispackable"):
            yield key, (child.text or "").strip(), guarded


def project_id(tree, path):
    try:
        project = ElementTree.fromstring(tree.read(path))
    except ElementTree.ParseError as error:
        raise ValueError(f"{path}: invalid project XML: {error}") from error
    name = PurePosixPath(path).stem
    packable = ""
    # MSBuild properties are assigned in order. A later unconditional assignment
    # can resolve an earlier conditional value, even across property groups.
    for key, value, conditional in project_properties(project):
        if key == "packageid":
            if not conditional:
                name = value
            elif name != value:
                name = None
        elif not conditional:
            packable = value.lower()
    if name is None:
        raise ValueError(f"{path}: unresolved conditional PackageId")
    return name, packable


def package_projects(tree, source):
    """Prefer release manifests. Otherwise use the repository's static project evidence."""
    manifests = MANIFESTS & tree.files
    if manifests:
        if manifests != {source}:
            raise ValueError(f"inventory source must match release manifest {sorted(manifests)}")
        try:
            entries = json.loads(tree.read(source))["packages"]
            projects = {entry["id"]: entry["project"] for entry in entries}
        except (KeyError, TypeError, json.JSONDecodeError) as error:
            raise ValueError(f"invalid release manifest {source}: {error}") from error
        if not isinstance(entries, list) or len(entries) != len(projects):
            raise ValueError(f"invalid or duplicate packages in {source}")
        for package, project in projects.items():
            if not isinstance(project, str) or not project.endswith(".csproj"):
                raise ValueError(f"{source}: invalid project for {package}")
            name, packable = project_id(tree, project)
            if name != package:
                raise ValueError(f"{source}: project does not identify {package}")
            if packable == "false":
                raise ValueError(f"{source}: {project} explicitly sets IsPackable to false")
        return projects

    # Builds publishes an HTTPS receipt. Check its packable tool projects locally.
    directory = "src/libraries" if source and source.startswith("https://") else source or "src"
    projects = {}
    for path in sorted(tree.files):
        if not path.endswith(".csproj") or ("/" in path and not path.startswith(directory + "/")):
            continue
        package, packable = project_id(tree, path)
        if packable == "true" or (("/" not in path or path.startswith("src/libraries/")) and not packable
                                  and not (source or "").startswith("https://")):
            if package in projects:
                raise ValueError(f"ambiguous package project for {package}")
            projects[package] = path
    if source and not projects:
        raise ValueError(f"missing package project evidence under {directory}")
    return projects


def check_packages(tree, packages):
    projects = package_projects(tree, packages["inventorySource"])
    difference = set(projects) ^ set(packages["ids"])
    if difference:
        raise ValueError(f"IDs differ from pinned package evidence: {sorted(difference)}")
    overrides = {PurePosixPath(path).parent.name: path for path in packages["projectReadmes"]}
    if len(overrides) != len(packages["projectReadmes"]) or not overrides.keys() <= projects.keys():
        raise ValueError("project README mappings must identify distinct package IDs")
    fallback = False
    for package, path in projects.items():
        local = str(PurePosixPath(path).with_name("README.md"))
        expected = local if local != "README.md" and local in tree.files else None
        if overrides.get(package) != expected:
            raise ValueError(f"{package}: project README mappings require {expected or 'root fallback'}")
        if local in tree.files:
            if not tree.read(local).strip():
                raise ValueError(f"{package}: empty project README at {local}")
        else:
            fallback = True
    if fallback and ("README.md" not in tree.files or not tree.read("README.md").strip()):
        raise ValueError("missing root README.md fallback")


def check_rule_references(tree, files, rules, *, preview_root=None):
    for path in sorted(files):
        local = None
        if preview_root is not None:
            local = preview_root
            for part in path.split("/"):
                local = local / part
                if part in ("", ".", "..") or local.is_symlink():
                    raise ValueError(f"missing source file {path}: unsafe preview path or symlink")
            if local.resolve() != preview_root.resolve() / path:
                raise ValueError(f"unsafe preview path {path}: redirected outside its expected location")
            if local.exists() and not local.is_file():
                raise ValueError(f"expected regular preview file {path}")
        content = local.read_text(encoding="utf-8-sig") if local and local.is_file() else tree.read(path)
        unknown = set(RULE.findall(content)) - rules
        if unknown:
            raise ValueError(f"{path}: undefined documentation rules {sorted(unknown)}")


def cicd_adopted(row, tree):
    """Target ownership alone does not establish adoption at a pinned revision."""
    return row.get("ciOwnerTarget") == "CiCd" and CI_CONFIG in tree.files


def check_source(root, row, revision, files, rules, *, preview_root=None):
    name = row["name"]
    repo = repo_path(root, name)
    paths = set(files) | MANIFESTS | {"README.md", "src", "tests", CI_CONFIG}
    rule_files = set()
    if name == DOCS:
        rule_files.update(DOCS_CHECKERS)
    elif name == "Hexalith.Builds":
        paths.add(CHECKER_DIR)
        rule_files.add(CHECKER)  # Require the entry point even if the directory is absent.
    elif name == "Hexalith.AI.Tools":
        rule_files = {path for path in git(repo, "ls-tree", "--name-only", revision).splitlines()
                      if path.endswith("instructions.md")}
        if "hexalith-llm-instructions.md" not in rule_files:
            raise ValueError("missing AI.Tools instructions")
        rule_files.add(COPILOT)
    tree = GitTree(repo, revision, paths | rule_files, include_root_projects=True)
    if name == "Hexalith.Builds":
        # Include every runtime helper, even when the pinned checker delegates
        # rules to a newly named file. Never scan test-only negative fixtures.
        rule_files.update(path for path in tree.files
                          if path.startswith(CHECKER_DIR + "/") and path.endswith(".py")
                          and "/tests/" not in path)
    if cicd_adopted(row, tree) and row["badges"]["workflow"] != "ci.yml":
        raise ValueError("CiCd-managed repositories must register ci.yml as the badge workflow")
    for path in set(files) - set(row["packages"]["projectReadmes"]):
        tree.read(path)
    check_packages(tree, row["packages"])
    check_rule_references(tree, rule_files, rules, preview_root=preview_root if name == DOCS else None)
