"""Reconcile the launch ledger and forecast outstanding work from one inventory."""
import re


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


def outstanding_work(packages, revision, ledger):
    confirmed = inventory_confirmed(packages, revision)
    count = len(packages["ids"])
    acceptance, _, _, review, progress = ledger
    expected = f"Confirmed ({count})" if confirmed else f"Pending ({count} proposed)"
    if review != expected:
        raise ValueError(f"ledger inventory must be '{expected}'")
    if count:
        match = re.fullmatch(rf"(\d+) of {count} verified(?: (.+))?", progress)
        if not match or int(match[1]) > count or (not confirmed and int(match[1])):
            raise ValueError(f"invalid ledger progress for {count} IDs, pending inventories get no credit")
        if int(match[1]):
            receipt = re.fullmatch(r"v?\d+(?:\.\d+){1,3}(?:\+[\w.-]+)? ([0-9a-f]{40}) (.+)", match[2] or "")
            if (not receipt or receipt[1] != revision
                    or sorted(receipt[2].split(",")) != sorted(packages["ids"])):
                raise ValueError("verified progress requires a release version, matching revision and exact IDs")
        remaining = count - int(match[1])
    else:
        expected = "Not applicable" if confirmed else "Pending"
        if progress != expected:
            raise ValueError(f"ledger package evidence must be '{expected}'")
        remaining = 0 if confirmed else None
    accepted = acceptance not in ("", "Pending")
    if accepted and not re.fullmatch(r"\d{4}-\d{2}-\d{2} / .+", acceptance):
        raise ValueError("expected a Level 1 acceptance date and reviewer role or Pending")
    if accepted and (not confirmed or remaining):
        raise ValueError("migration must stay open until inventory and verification are complete")
    return {
        "sourceRevision": revision,
        "inventory": "confirmed" if confirmed else "pending",
        "migrationOpen": not accepted,
        "packageExempt": confirmed and not count,
        "idsAwaitingVerification": remaining,
    }


def forecast(modules, pins, ledger):
    names = {row["name"] for row in modules}
    if names != set(ledger):
        raise ValueError(f"ledger and registry repositories differ: {sorted(names ^ set(ledger))}")
    work = {}
    for row in modules:
        name = row["name"]
        try:
            work[name] = outstanding_work(row["packages"], pins[name], ledger[name])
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
