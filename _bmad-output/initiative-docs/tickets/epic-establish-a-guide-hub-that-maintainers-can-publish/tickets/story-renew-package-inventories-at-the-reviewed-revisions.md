---
id: 5
type: story
title: "Renew package inventories at the reviewed revisions"
parent: epic-establish-a-guide-hub-that-maintainers-can-publish
covers: [R2]
invariants: [NFR-5]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/launch-ledger.md, docs/development.md, docs/module-registry.json]
after: [2]
refined: true
hitl: true
risk: medium
---

# Renew package inventories at the reviewed revisions

## Description

Module owners review the proposed IDs at each pinned revision and the Docs maintainer records their decisions. The ledger and forecast show which repositories can claim a package exemption or proceed to release verification.

## Requirements

- **R2 — Source** WHEN an owner reviews an inventory, the Docs maintainer shall identify the exact package set at the source selected by the Docs candidate.
- **R2 — Approval** WHEN the owner approves that set, the Docs maintainer shall record the approval against its full source SHA in a maintainer commit.
- **R2 — Expiry** IF evidence is missing, the reviewed source changes or any ID changes, THEN the ledger shall show that inventory as pending.
- **R2 — Exemption** IF the proposed set is empty without current approval, THEN the forecast shall report an unknown package count.
- **R2 — Receipt** WHEN checking a release receipt, the reviewer shall match it to the currently confirmed forecast row for that repository.
- **R2 — Completion** IF any inventory remains pending, THEN the Docs maintainer shall withhold catalog acceptance.

## Invariants & Boundaries

- NFR-5 — One source per rule.
- Use the existing registry, 19 direct pins, Docs history and the owner-approved external BmadSkills revision. Record Docs approval in a later commit with unchanged package inputs. Coordinate ledger writes with each migration owner.
- Confirmations do not establish gallery, release, exposure or Level 1 evidence. Keep historical reviews intact.

## Verification

| Case | Expected result | Check |
| --- | --- | --- |
| R2 · Reconciled baseline in the ledger | 20 pending, 103 known IDs in 16 repositories, four unknown counts and 21 open migrations. Only BmadSkills is exempt. | Compare the source forecast with all 21 rows. |
| R2 · One pilot renewed | Only that pilot has a current inventory for verification. The other pilot and complete forecast stay open. | Compare both forecast rows. Reject receipts based solely on historical owner records. |
| R2 · Same count with a replaced ID, changed pin or missing approval | Pending, zero verification credit, migration open. Empty sets stay pending until approved. | Run the inventory tests and compare the candidate to its parent. |
| R2 · Approved nonempty or empty set | Exact IDs require independent verification. Only approved empty sets show `Not applicable`. | Inspect the maintainer commit against each review. |

Verify: Run `run-with-temp python3 scripts/validate_registry.py --check-sources --forecast` with full history on each candidate. Repeat after CiCd adoption changes pins or the Docs workflow. Require `--check-sources --check-catalog --forecast` on the final committed inputs with no previews and zero pending inventories. Recalculate totals when the approved sets change.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/epic-establish-a-guide-hub-that-maintainers-can-publish.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-1, AD-6 and AD-16
- review — docs/development.md, Review inventory and forecast capacity
- baseline — _bmad-output/initiative-docs/launch-ledger.md, Inventory reconciliation on 25 December 2026

## Notes

- Medium risk. An incorrect exemption could conceal an unverified package.
