"""Read registry evidence from local Git objects without checking out or fetching."""
import json
import os
import re
import subprocess
from pathlib import PurePosixPath
from xml.etree import ElementTree

DOCS = "Hexalith.Docs"
EXTERNAL = "Hexalith.BmadSkills"
LEDGER = "_bmad-output/initiative-docs/launch-ledger.md"
CHECKER = "Github/lib/docs_check.py"
MANIFESTS = {"tools/release-packages.json", "eng/release-packages.json"}
RULE = re.compile(r"\bD-[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*\b")


def git(repo, *args):
    result = subprocess.run(
        ["git", "--no-replace-objects", "--literal-pathspecs", "-C", str(repo), *args],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""},
        capture_output=True,
    )
    if result.returncode:
        reason = result.stderr.decode(errors="replace").strip() or "missing evidence"
        raise ValueError(f"{repo}: git {args[0]} failed: {reason}")
    return result.stdout.decode("utf-8-sig")


def source_pins(root):
    """Use one Docs commit even if a submodule or the index has moved."""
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
    external = re.findall(r"^\| Hexalith\.BmadSkills \| `([a-f0-9]{40})` \|", ledger, re.M)
    if len(external) != 1:
        raise ValueError(f"{EXTERNAL}: expected one full external source revision in {LEDGER}")
    return {**links, DOCS: revision, EXTERNAL: external[0]}


def docs_inventory_revision(root, packages, current, *, verify_history=True):
    """A later Docs commit can record approval of identical package inputs."""
    evidence = packages.get("ownerConfirmation")
    if not isinstance(evidence, dict) or evidence.get("status") != "confirmed":
        return current
    approved = evidence.get("sourceRevision")
    if not isinstance(approved, str) or not re.fullmatch("[a-f0-9]{40}", approved) or approved == current:
        return current
    if not verify_history:
        # A shallow CI checkout can check the recorded evidence but not its ancestry.
        return approved
    if git(root, "merge-base", approved, current).strip() != approved:
        raise ValueError(f"{DOCS}: {approved} is not an earlier Docs commit")
    changes = git(root, "diff", "--no-ext-diff", "--name-only", approved, current, "--",
                  "src", "tests", "eng", "tools", ".github", "README.md",
                  "Directory.Build.props", "Directory.Build.targets", "Directory.Packages.props")
    return current if changes else approved


class GitTree:
    """Expose regular files at one immutable revision, without following symlinks."""

    def __init__(self, repo, revision, paths):
        if not (repo / ".git").exists():
            raise ValueError(f"missing local repository {repo} for {revision}")
        if git(repo, "cat-file", "-t", revision).strip() != "commit":
            raise ValueError(f"{revision} is not a commit")
        entries = git(repo, "ls-tree", "-rz", revision, "--", *sorted(paths))
        self.files = {entry.split("\t", 1)[1] for entry in entries.split("\0")
                      if entry.startswith(("100644 blob ", "100755 blob "))}
        self.repo = repo
        self.revision = revision

    def read(self, path):
        if path not in self.files:
            raise ValueError(f"missing source file {path}")
        return git(self.repo, "cat-file", "blob", f"{self.revision}:{path}")


def project_id(tree, path):
    try:
        project = ElementTree.fromstring(tree.read(path))
    except ElementTree.ParseError as error:
        raise ValueError(f"{path}: invalid project XML: {error}") from error
    name = project.findtext(".//PackageId", PurePosixPath(path).stem)
    packable = ""
    for group in [project, *project.findall("{*}PropertyGroup")]:
        for setting in group.findall("{*}IsPackable"):
            if not group.get("Condition") and not setting.get("Condition"):
                packable = (setting.text or "").strip().lower()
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
        if not path.startswith(directory + "/") or not path.endswith(".csproj"):
            continue
        package, packable = project_id(tree, path)
        if packable == "true" or (path.startswith("src/libraries/") and not packable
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
    expected = set()
    fallback = False
    for package, path in projects.items():
        local = str(PurePosixPath(path).with_name("README.md"))
        if local in tree.files:
            if not tree.read(local).strip():
                raise ValueError(f"{package}: empty project README at {local}")
            expected.add(local)
        else:
            fallback = True
    if fallback and ("README.md" not in tree.files or not tree.read("README.md").strip()):
        raise ValueError("missing root README.md fallback")
    difference = expected ^ set(packages["projectReadmes"])
    if difference:
        raise ValueError(f"project README mappings disagree: {sorted(difference)}")


def check_rule_references(tree, files, rules):
    for path in sorted(files):
        unknown = set(RULE.findall(tree.read(path))) - rules
        if unknown:
            raise ValueError(f"{path}: undefined documentation rules {sorted(unknown)}")


def check_source(root, row, revision, files, rules):
    name = row["name"]
    repo = root / "references" / name
    rule_files = set()
    if name == DOCS:
        repo = root
    elif name == EXTERNAL:
        repo = root.parent / "bmadskills"
    elif name == "Hexalith.Builds":
        rule_files.add(CHECKER)
    elif name == "Hexalith.AI.Tools":
        rule_files = {path for path in git(repo, "ls-tree", "--name-only", revision).splitlines()
                      if path.endswith("instructions.md")}
        if "hexalith-llm-instructions.md" not in rule_files:
            raise ValueError("missing AI.Tools instructions")
    paths = set(files) | MANIFESTS | rule_files | {"README.md", "src", "tests"}
    tree = GitTree(repo, revision, paths)
    for path in set(files) - set(row["packages"]["projectReadmes"]):
        tree.read(path)
    check_packages(tree, row["packages"])
    check_rule_references(tree, rule_files, rules)
