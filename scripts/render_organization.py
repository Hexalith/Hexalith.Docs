"""Render the two organization page sections from a pinned Docs checkout."""
import argparse
from pathlib import Path
import re
import sys
from urllib.parse import quote

from markdown_utils import visible_lines
from registry_sources import DOCS, docs_inputs, reject_symlinks, source_pins
from validate_registry import check_rows

BEGIN = "<!-- hexalith-docs:begin -->"
END = "<!-- hexalith-docs:end -->"
BASE = "https://github.com/Hexalith/"
PROFILE = "profile/README.md"
CONTRIBUTING = "CONTRIBUTING.md"


def sections(registry, pins):
    # Check membership and file paths without requiring the nested module checkouts.
    problems = check_rows(registry, None, pins, set(), False)
    if problems:
        raise ValueError("\n".join(problems))
    rows = sorted(registry["modules"], key=lambda row: row["name"])
    for row in rows:
        description = row["description"]
        if (row["descriptionStatus"] != "confirmed" or row["categoryStatus"] != "confirmed"
                or len(description.splitlines()) != 1 or description != description.strip()
                or "hexalith-docs:" in description):
            raise ValueError(f"{row['name']}: require a confirmed category and single-line description")
    revision = pins[DOCS][:16]
    hub = f"{BASE}{DOCS}/blob/{revision}/docs"
    profile = [f"[How the modules fit together]({hub}/overview.md) · "
               f"[Documentation standard]({hub}/documentation-standard.md)"]
    guides = []
    for category in ("business", "technical"):
        profile.extend(["", f"## {category.capitalize()} modules", ""])
        for row in rows:
            if row["category"] != category:
                continue
            name = row["name"]
            description = row["description"]
            url = BASE + name
            ref = revision if name == DOCS else "main"
            target = f"{url}/tree/{ref}" if name == DOCS else url
            profile.append(f"- [{name}]({target}) — {description}")
            if row["development"]:
                path = quote(row["development"])
                guides.append(f"- [{name} development guide]({url}/blob/{ref}/{path})")
    return {PROFILE: profile, CONTRIBUTING: sorted(guides)}


def render(root, content, *, write=False):
    updates = {}
    for name, body in content.items():
        path = root / name
        reject_symlinks(path)
        original = path.read_bytes()
        lines = original.decode("utf-8").splitlines(keepends=True)
        markers = [(i, line.rstrip("\r\n")) for i, line in enumerate(lines) if "hexalith-docs:" in line]
        if [value for _, value in markers] != [BEGIN, END]:
            raise ValueError(f"{name}: expected one ordered pair of hexalith-docs markers")
        start, end = [i for i, _ in markers]
        newline = "\r\n" if lines[start].endswith("\r\n") else "\n"
        result = "".join(lines[:start + 1] + [line + newline for line in body] + lines[end:])
        if list(visible_lines(result))[start + 1:start + 1 + len(body)] != body:
            raise ValueError(f"{name}: keep the generated section visible outside code and comments")
        if name == PROFILE and (len(result.splitlines()) > 60 or re.search(r"\btry\s+it\b", result, re.I)):
            raise ValueError("keep the profile within 60 lines and withhold the unqualified link")
        if original != result.encode():
            updates[path] = result.encode()
    if updates and not write:
        raise ValueError("generated content differs in " + ", ".join(map(str, updates)))
    for path, data in updates.items():
        path.write_bytes(data)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-path", required=True, type=Path, help="Hexalith/.github checkout")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    try:
        docs = args.repo_path / "references" / DOCS
        reject_symlinks(docs)
        if not (docs / ".git").exists():
            raise ValueError(f"missing Docs checkout at {docs}")
        pins = source_pins(docs)
        approved = args.repo_path / ".github/docs-revision"
        reject_symlinks(approved)
        if pins[DOCS] != approved.read_text(encoding="ascii").strip():
            raise ValueError("Docs checkout does not match the reviewed revision")
        registry, _ = docs_inputs(docs, pins, committed=True)
        render(args.repo_path, sections(registry, pins), write=args.write)
        print(f"Checked organization pages against {DOCS} {pins[DOCS]}")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
