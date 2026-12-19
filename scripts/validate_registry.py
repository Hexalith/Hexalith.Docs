"""Validate the Docs registry without network access or package dependencies."""
import argparse
import html
import json
import re
import sys
from pathlib import Path, PurePosixPath

from inventory import forecast, ledger_rows, valid_ids
from registry_sources import (
    DOCS, EXTERNAL, LEDGER, MANIFESTS, REGISTRY, RULE, check_docs_review, check_module_review, check_source,
    docs_inventory_revision, external_revision, preview_inputs, source_pins,
)

ROOT = Path(__file__).resolve().parents[1]
QUICKSTARTS = {"Use the package", "Run it", "Use the tool"}


def relative_file(path):
    return (isinstance(path, str) and bool(path) and "\\" not in path
            and ":" not in path and "\x00" not in path and not PurePosixPath(path).is_absolute()
            and all(part not in {".", "..", ""} for part in path.split("/")))


def visible_lines(markdown):
    """Keep line boundaries intact when skipping examples and HTML comments."""
    fence = None
    closing = None
    for line in markdown.splitlines():
        if fence:
            if re.fullmatch(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*", line):
                fence = None
            yield ""
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if opening and not closing:
            fence = opening[1]
            yield ""
            continue
        visible = ""
        while line:
            marker = re.search(closing or r"<!--|<pre(?=\s|>|$)", line, re.I)
            if not marker:
                if not closing:
                    visible += line
                break
            if closing:
                closing = None
            else:
                visible += line[:marker.start()] + " "
                closing = "-->" if marker[0] == "<!--" else r"</pre\s*>"
            line = line[marker.end():]
        yield visible


def rule_catalog(standard):
    lines = list(visible_lines(standard))
    headers = [i for i, line in enumerate(lines) if re.match(r"^\|\s*Rule\s*\|", line)]
    if len(headers) != 1:
        raise ValueError("expected one Markdown rule table")
    start = headers[0]
    if (lines[start] != "| Rule | Requirement | Verification |" or start + 1 >= len(lines)
            or not re.fullmatch(r"\|(?:\s*:?-{3,}:?\s*\|){3}", lines[start + 1])):
        raise ValueError("invalid rule table header")
    rules = set()
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        cells = [part.strip() for part in line.strip("|").split("|")]
        if len(cells) != 3 or not all(cells) or not RULE.fullmatch(cells[0]):
            raise ValueError(f"invalid rule table entry: {line}")
        if cells[0] in rules:
            raise ValueError(f"duplicate rule {cells[0]}")
        rules.add(cells[0])
    if not rules or len(RULE.findall(standard)) != len(rules):
        raise ValueError("rule IDs must appear once in the rule table")
    return rules


def navigation(markdown):
    """Keep normal Markdown text, excluding indented examples and inline code."""
    text = "\n".join(line if not line.startswith(("    ", "\t")) else ""
                     for line in visible_lines(markdown))
    return re.sub(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", " ", text, flags=re.S)


def has_link(text, target):
    # Require an ordinary link with readable text, excluding images and escapes.
    links = re.finditer(rf"(?<![!\\])\[([^\[\]\n]+)\]\({re.escape(target)}\)", text)
    for link in links:
        label = html.unescape(re.sub(r"<[^>]*>", "", link[1]))
        if any(c.isalnum() for c in label):
            return True
    return False


def check_hub(root):
    readme = (root / "README.md").read_text(encoding="utf-8")
    section = re.search(r"^### Start here[ \t]*\n(.*?)(?=^#{1,3}\s|\Z)", navigation(readme), re.M | re.S)
    start = section[1] if section else ""
    for page in ("overview.md", "documentation-standard.md", "module-registry.json"):
        target = f"https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/{page}"
        if not has_link(start, target) or not (root / "docs" / page).is_file():
            raise ValueError(f"missing Start here link or target: {page}")
    overview = (root / "docs/overview.md").read_text(encoding="utf-8")
    if not has_link(navigation(overview), "module-registry.json"):
        raise ValueError("overview needs a link to the module registry")
    return rule_catalog((root / "docs/documentation-standard.md").read_text(encoding="utf-8"))


def check_rows(registry, root, pins, rules, check_sources, *, check_catalog=False):
    problems = []
    if (not isinstance(registry, dict) or type(registry.get("schemaVersion")) is not int
            or registry["schemaVersion"] != 1 or not isinstance(registry.get("modules"), list)):
        return ["expected schemaVersion 1 and a modules array"]
    expected = dict.fromkeys(pins, "direct")
    expected[DOCS] = "self"
    expected[EXTERNAL] = "external"
    all_ids = set()
    if len(registry["modules"]) != 21:
        problems.append("expected one row for each of the 21 in-scope repositories")
    names = set()
    for row in registry["modules"]:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            problems.append("module requires a repository name")
            continue
        name = row["name"]
        before = len(problems)

        def require(condition, reason):
            if not condition:
                problems.append(f"{name}: {reason}")

        require(name not in names, "duplicate module")
        names.add(name)
        require(name in expected and row.get("checkout") == expected.get(name), "checkout disagrees with .gitmodules and workspace membership")
        description = row.get("description")
        require(isinstance(description, str) and 0 < len(description.strip()) <= 120, "description must be 1–120 characters")
        require(row.get("descriptionStatus") in ("confirmed", "proposed"), "description needs a review status")
        category = row.get("category")
        require("category" in row and ((category is None and row.get("categoryStatus") == "unconfirmed")
                or (category in ("technical", "business") and row.get("categoryStatus") in ("confirmed", "proposed"))), "invalid category or review status")
        blocks = row.get("quickstarts")
        require(isinstance(blocks, list) and all(isinstance(b, str) and b in QUICKSTARTS for b in blocks)
                and len(set(blocks)) == len(blocks), "invalid or duplicate quickstart block")
        require(row.get("ciOwnerTarget") in ("CiCd", "self", "caller"), "unknown CI owner")
        packages = row.get("packages")
        badges = row.get("badges")
        if not isinstance(packages, dict) or not isinstance(badges, dict):
            problems.append(f"{name}: packages and badges are required")
            continue
        ids = packages.get("ids")
        if not valid_ids(ids):
            problems.append(f"{name}: invalid NuGet package IDs")
            continue
        require(type(packages.get("count")) is int and packages["count"] == len(ids), "package count disagrees")
        folded = {i.casefold() for i in ids}
        require(not all_ids.intersection(folded), "package IDs already listed in another repository")
        all_ids.update(folded)
        require("primary" in packages and (packages["primary"] in ids if ids else packages["primary"] is None), "primary package must belong to this inventory")
        source = packages.get("inventorySource")
        valid_source = isinstance(source, str) and (
            source in MANIFESTS or source in ("src", "src/libraries")
            or (name == "Hexalith.Builds" and re.fullmatch(
                r"https://github\.com/Hexalith/Hexalith\.Builds/releases/download/v[\d.]+/hexalith-package-publication\.v1\.json",
                source)))
        require("inventorySource" in packages and (valid_source if ids else source is None), "package inventory needs a relative path or HTTPS source")
        require(not (isinstance(blocks, list) and "Use the package" in blocks) or bool(ids), "package quickstart needs a package")
        require("workflow" in badges and "licenseFile" in badges and "sonarKey" in badges, "missing badge sources")
        require(badges.get("sonarKey") in (None, "Hexalith_" + name), "invalid Sonar key")
        reads = packages.get("projectReadmes")
        if not isinstance(reads, list):
            problems.append(f"{name}: expected projectReadmes array")
            continue
        if all(relative_file(f) for f in reads):
            owners = [PurePosixPath(f).parent.name for f in reads]
            require(all(PurePosixPath(f).name == "README.md" for f in reads) and set(owners) <= set(ids)
                    and len(set(owners)) == len(owners), "per-package README paths must identify distinct inventory IDs")
        files = reads.copy()
        for key in ["appHost", "development", "operations", "devContainer"]:
            require(key in row, "missing " + key)
            if row.get(key) is not None:
                files.append(row[key])
        if badges.get("licenseFile") is not None:
            files.append(badges["licenseFile"])
        if badges.get("workflow") is not None:
            filename = badges["workflow"]
            require(isinstance(filename, str) and re.fullmatch(r"[\w.-]+\.ya?ml", filename), "badge workflow must be a filename")
            files.append(".github/workflows/" + str(filename))
        if not all(relative_file(f) for f in files):
            problems.append(f"{name}: expected a repository-relative file path")
            continue
        if check_sources and len(problems) == before:
            try:
                check_source(
                    root, row, pins[name], files, rules,
                    preview_root=None if check_catalog else root,
                )
            except (OSError, ValueError) as error:
                problems.append(f"{name} at {pins[name]}: {error}")
    for name in sorted(set(expected) - names):
        problems.append(f"missing registry entry for {name}")
    return problems


def audit(registry, root, check_sources=False, check_catalog=False, include_forecast=False,
          *, registry_path=None):
    try:
        pins = source_pins(root)
        rules = check_hub(root)
        problems = check_rows(registry, root, pins, rules, check_sources, check_catalog=check_catalog)
        if problems:
            return problems, None
        rows = registry["modules"]
        revision = pins[DOCS]
        preview = preview_inputs(root, revision, registry, registry_path)
        docs = next(row for row in rows if row["name"] == DOCS)
        verify_history = check_sources or check_catalog or include_forecast
        inventory_pins = pins.copy()
        inventory_pins[DOCS] = docs_inventory_revision(
            root, docs["packages"], revision, verify_history=verify_history)
        ledger = (root / LEDGER).read_text(encoding="utf-8")

        def verify_docs_review(repository, reviewed):
            if repository != DOCS:
                return check_module_review(root, reviewed, pins, repository, verify_history=verify_history)
            if set(preview) - {LEDGER} or external_revision(ledger) != pins[EXTERNAL]:
                raise ValueError("Docs review requires unchanged catalog inputs and external pin")
            return check_docs_review(root, reviewed, revision, pins[EXTERNAL], verify_history=verify_history)

        report = forecast(rows, inventory_pins, ledger_rows(ledger), verify_docs_review=verify_docs_review)
        report["docsRevision"] = revision
        report["previewInputs"] = preview
        if check_catalog:
            if preview:
                problems.append(f"catalog requires committed inputs at HEAD {revision}, preview: {', '.join(preview)}")
            for row in rows:
                if row["descriptionStatus"] != "confirmed" or row["categoryStatus"] != "confirmed":
                    problems.append(f"{row['name']}: catalog requires confirmed description and category")
            if not report["inventoryComplete"]:
                problems.append("catalog requires owner-confirmed inventories")
        return problems, report
    except (OSError, ValueError) as error:
        return [str(error)], None


def validate(registry, root, check_sources=False):
    return audit(registry, root, check_sources)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=ROOT / REGISTRY, help="preview an alternate registry")
    parser.add_argument("--check-sources", action="store_true", help="verify local Git objects for all 21 source revisions")
    parser.add_argument("--check-catalog", action="store_true", help="require committed maintainer confirmations")
    parser.add_argument("--forecast", action="store_true", help="print the outstanding workload as JSON")
    args = parser.parse_args()
    try:
        data = json.loads(args.registry.read_text(encoding="utf-8"))
        problems, report = audit(data, ROOT, args.check_sources, args.check_catalog, args.forecast,
                                 registry_path=args.registry)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    if args.forecast:
        print(json.dumps(report, indent=2))
        return 0
    if report["previewInputs"]:
        print(f"Preview against {report['docsRevision']}: {', '.join(report['previewInputs'])}")
    if report["repositories"][DOCS]["sourceRevision"] is None:
        print(f"{DOCS}: shallow history, inventory approval unverified")
    pending = report["pendingInventories"]
    noun = "inventory" if pending == 1 else "inventories"
    print(f"Validated {len(data['modules'])} module registry entries, {pending} {noun} pending")
    return 0


if __name__ == "__main__":
    sys.exit(main())
