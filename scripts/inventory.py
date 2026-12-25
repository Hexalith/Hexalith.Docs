"""Reconcile the launch ledger and forecast outstanding work from one inventory."""
import re
from datetime import date

from registry_sources import DOCS

STABLE = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}(?:\+[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?")


def valid_ids(ids):
    return (isinstance(ids, list)
            and all(isinstance(i, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", i)
                    for i in ids)
            and len({i.casefold() for i in ids}) == len(ids))


def inventory_confirmed(packages, revision):
    """Treat missing or stale owner evidence as pending, including zero IDs."""
    evidence = packages.get("ownerConfirmation")
    if evidence is None:
        return False
    if (not isinstance(evidence, dict) or evidence.get("status") not in ("confirmed", "proposed")
            or not isinstance(evidence.get("sourceRevision"), str)
            or not re.fullmatch("[0-9a-f]{40}", evidence["sourceRevision"])
            or not valid_ids(evidence.get("ids"))):
        raise ValueError("ownerConfirmation requires status, full sourceRevision and unique ids")
    return (evidence["status"] == "confirmed" and evidence["sourceRevision"] == revision
            and set(evidence["ids"]) == set(packages["ids"]))


def ledger_rows(text):
    """Read only the first table. Later exposure records also contain repository names."""
    table = text.partition("| Repository |")[2].split("\n\n", 1)[0].splitlines()
    if not table or not table[0].endswith("| Owner inventory review | Verified republish count |"):
        raise ValueError("missing inventory columns in launch ledger")
    rows = {}
    for line in table[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 6 or cells[0] in rows:
            raise ValueError(f"invalid or duplicate inventory row in launch ledger: {cells[0]}")
        rows[cells[0]] = cells[1:]
    return rows


def outstanding_work(packages, revision, ledger, repository=None, *, verify_docs_review=None):
    acceptance, readability, hosted, review, progress = ledger
    # In a shallow checkout check the recorded claim for consistency, then withhold credit.
    recorded = revision
    if revision is None and review.startswith("Confirmed"):
        recorded = packages["ownerConfirmation"]["sourceRevision"]
    confirmed = inventory_confirmed(packages, recorded)
    count = len(packages["ids"])
    expected = f"Confirmed ({count})" if confirmed else f"Pending ({count} proposed)"
    if review != expected:
        raise ValueError(f"ledger inventory must be '{expected}'")
    if count:
        match = re.fullmatch(rf"(\d+) of {count} verified(?: (.+))?", progress)
        if not match or int(match[1]) > count or (not confirmed and int(match[1])):
            raise ValueError(f"invalid ledger progress for {count} IDs, pending inventories get no credit")
        if int(match[1]):
            receipt = (match[2] or "").split(" ", 2)
            if (len(receipt) != 3 or not STABLE.fullmatch(receipt[0].removeprefix("v")) or receipt[1] != recorded
                    or sorted(receipt[2].split(",")) != sorted(packages["ids"])):
                raise ValueError("verified progress requires a release version, matching revision and exact IDs")
        remaining = count - int(match[1])
    else:
        expected = "Not applicable" if confirmed else "Pending"
        if progress != expected:
            raise ValueError(f"ledger package evidence must be '{expected}'")
        remaining = 0 if confirmed else None
    accepted = acceptance not in ("", "Pending")
    reviewed = None
    if accepted:
        day, _, role = acceptance.partition(" / ")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or not role.strip():
            raise ValueError("expected a Level 1 acceptance date and reviewer role or Pending")
        try:
            date.fromisoformat(day)
        except ValueError as error:
            raise ValueError(f"invalid Level 1 acceptance date {day}") from error
        if not confirmed or remaining:
            raise ValueError("migration must stay open until inventory and verification are complete")
        for label, result, check, repo in (
            ("readability", readability, "Docs", DOCS),
            ("hosted docs check", hosted, "fail-mode", repository),
        ):
            target = re.escape(repo) if repo else r"[\w.-]+"
            run = rf"https://github\.com/Hexalith/{target}/actions/runs/[1-9][0-9]*"
            evidence = re.fullmatch(rf"Passed ([0-9a-f]{{40}}) \[{check}\]\({run}\)", result)
            expected = reviewed if repository == DOCS else recorded
            if not evidence or (check == "fail-mode" and evidence[1] != expected):
                raise ValueError(f"{label} needs Passed, the reviewed source SHA and a [{check}] run link")
            if check == "Docs":
                reviewed = evidence[1]
        accepted = verify_docs_review is not None and verify_docs_review(repository, reviewed)
    if revision is None:
        confirmed = accepted = False
        remaining = count or None
    return {
        "sourceRevision": revision,
        "reviewRevision": reviewed if accepted else None,
        "inventory": "confirmed" if confirmed else "pending",
        "migrationOpen": not accepted,
        "packageExempt": confirmed and not count,
        "idsAwaitingVerification": remaining,
    }


def forecast(modules, pins, ledger, *, verify_docs_review=None):
    names = {row["name"] for row in modules}
    if names != set(ledger):
        raise ValueError(f"ledger and registry repositories differ: {sorted(names ^ set(ledger))}")
    work = {}
    for row in modules:
        name = row["name"]
        try:
            work[name] = outstanding_work(row["packages"], pins[name], ledger[name], name,
                                          verify_docs_review=verify_docs_review)
        except ValueError as error:
            raise ValueError(f"{name}: {error}") from error
    pending = sum(item["inventory"] == "pending" for item in work.values())
    counts = [item["idsAwaitingVerification"] for item in work.values()]
    return {
        "inventoryComplete": pending == 0,
        "pendingInventories": pending,
        "openMigrations": sum(item["migrationOpen"] for item in work.values()),
        "publishersAwaitingVerification": sum(bool(n) for n in counts),
        "knownIdsAwaitingVerification": sum(n for n in counts if n is not None),
        "unknownPackageCounts": counts.count(None),
        "repositories": work,
    }
