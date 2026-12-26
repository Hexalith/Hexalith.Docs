---
id: 2
type: story
title: "Decide launch"
parent: epic-publish-the-organization-entry-point
covers: [R2, R3, R11, R12, R13, R14]
invariants: [NFR-3, NFR-6]
context: [_bmad-output/initiative-docs/launch-ledger.md, _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md, _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, docs/stranger-test.md, docs/development.md, docs/module-registry.json]
after: []
refined: true
hitl: true
risk: high
---

# Decide launch

## Description

The launch maintainer executes scheduled Go/No-Go checkpoints — starting with the **1 January 2027** review deferred from 1 December 2026 — and authorizes public launch only after every PRD §8.3 gate holds with linked evidence in the launch ledger.

- **Go/No-Go checkpoints (`[HUMAN]`):** Evaluate pilot dispositions, Platform/Projects/McpCli D-2 feasibility (including the missed 15 December Try it checkpoint and its January 2027 fallback), and both capacity forecasts (all registry package IDs — currently 103 proposed — and all 21 Level 1 migrations). A checkpoint can record an evidenced No-Go and move the launch target without waiving any gate or recording final launch acceptance.
- **Pre-announcement and final launch gate (`[HUMAN]`):** Confirm an eligible outside tester and backup, gate the front door's "Try it" link on both Story 4.2 agent qualifications, verify the optional demo and accessibility rules, and record dated final acceptance across all ten launch gates before announcing Hexalith.

## Requirements

- **R12 — Checkpoint record:** WHEN conducting the 1 January 2027 Go/No-Go checkpoint (or a subsequent scheduled checkpoint), the launch maintainer shall record a dated checkpoint disposition in the launch ledger stating pilot status, Platform/Projects/McpCli dependency feasibility (including the missed 15 December Try it checkpoint and its January 2027 fallback), and both capacity forecast comparisons (or incomplete-forecast status) against maintainer-confirmed stabilization and launch dates.
- **R12 — Incomplete forecast:** IF any repository inventory is pending, any package count is unknown, or measured pilot review/release/verification rates or owner working days are unavailable, THEN the launch maintainer shall mark the capacity forecast incomplete rather than computing a finish date.
- **R12 — No-Go deferral:** IF any checkpoint condition fails or required evidence is absent, THEN the launch maintainer shall record a dated No-Go disposition moving the launch target under PRD §8.4 without waiving any launch gate or recording final launch acceptance.
- **R2 — Try it link gate:** IF Platform's 15-minute Run it agent set or 20-minute Try it agent set has not passed on the same candidate revision in Story 4.2, THEN the launch maintainer shall withhold the front door's "Try it" link and any "deploys in minutes" claim.
- **R11 — Outside tester setup:** IF an eligible outside tester, a backup tester, or a predeclared command or prompt path is unconfirmed, THEN the launch maintainer shall withhold the human stranger test.
- **R11 — Outside trial pass:** WHEN the outside tester runs "Try it" unaided from the live organization page on their own clean machine, the launch maintainer shall record the 20-minute same-tenant project create/list outcome and friction log using role-only identity with zero secrets.
- **R11 — Human friction tracking:** WHEN the human stranger test logs any friction item, the launch maintainer shall record a tracked issue reference for every friction item.
- **R11 — Outside trial failure:** IF the outside tester fails "Try it", THEN the launch maintainer shall require issue fixes, agent requalification, and a fresh run by the backup tester before accepting launch gate 1.
- **R13 — Level 1 and republish gate:** IF any of the 21 in-scope repositories lacks owner-confirmed inventory status (including confirmed empty sets) or Level 1 fail-mode acceptance, or any owner-confirmed package ID in the module registry lacks a verified release version, nuspec-selected README match, and rendered NuGet page review, THEN the launch maintainer shall withhold launch approval.
- **R14 — Quickstart and Kubernetes gate:** IF any published quickstart lacks a passing latest timed agent stranger test within its target or the Kubernetes how-to lacks one unaided independent agent pass, THEN the launch maintainer shall withhold launch approval.
- **R3 — Optional demo:** IF an optional front-door demo exceeds 30 seconds, diverges from the current product UI, or lacks a text alternative, THEN the launch maintainer shall require its removal or repair before launch.
- **R2 — Incomplete launch gates:** IF any of the ten PRD §8.3 launch gates lacks a linked verified ledger receipt or public launch surfaces lack meaningful link text, alt text, or text equivalents for informational images, THEN the launch maintainer shall withhold final launch acceptance.
- **R2 — Final launch approval:** WHEN all ten PRD §8.3 launch gates hold with linked verified ledger receipts and verified accessibility across public launch surfaces, the launch maintainer shall record dated final launch acceptance in the launch ledger before public announcement.

## Invariants & Boundaries

- Binding invariants: `NFR-3` (Honest claims), `NFR-6` (Accessibility).
- Must not change: The ten PRD §8.3 launch gate conditions, the fixed 20-minute "Try it" target, or historical baseline dates recorded for traceability (10 December stabilization assumption, 15 December checkpoint, December launch target).
- Scope boundary: Only the launch maintainer records Go/No-Go dispositions and final launch acceptance; a checkpoint decision is not a launch approval. Organization community files, archive dispositions, pins, and the front door (without "Try it") stay with Story `5.1`; executing Platform/McpCli agent sets, the outside trial run, and Kubernetes qualification stay with Story `4.2` (while Story `5.2` confirms outside-tester eligibility/backup and records Gate 1 acceptance); repository migrations and package republishes stay with Epic 3; post-launch chat qualification stays with Story `4.3`.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R12, NFR-3 · 1 January 2027 checkpoint (open evidence) | Current 26 December state: pilots held behind `2.7`, 19 inventories pending after `6d73df2`, zero measured pilot rates, and D-2 unresolved | Ledger records a dated No-Go / deferral disposition under PRD §8.4, marks both forecasts incomplete, names the next review trigger or date, waives zero gates, and leaves final launch acceptance unrecorded | Review updated checkpoint section in `launch-ledger.md` against live registry forecast |
| R12, NFR-3 · Complete forecast at a subsequent checkpoint | All 21 inventories confirmed, measured pilot review/release/verification rates, and owner working days supplied | Ledger records both projected finish dates compared explicitly against maintainer-confirmed stabilization and launch dates | Re-run source catalog forecast and verify calculations in `launch-ledger.md` |
| R2, R11, NFR-3 · Try it link and outside trial | Before Story `4.2` passes vs after both agent passes and live link | Front door withholds "Try it" and timing claims until Story `4.2` passes; once live, confirmed outside tester and predeclared path complete the same-tenant create/list unaided on their own clean machine in ≤ 20 minutes with role-only friction log and a tracked issue for every friction item (or failure triggers fixes, agent requalification, and backup tester run) | Inspect organization front door signed out and verify trial record and issue links from `launch-ledger.md` |
| R13, R14, R2, NFR-3 · Ten-gate launch checklist | All ten PRD §8.3 conditions (gates 1–10) | Every gate links to individual verified receipts in `launch-ledger.md` (all 21 owner-confirmed inventories and Level 1 fail-mode rows, all owner-confirmed package IDs verified against latest stable releases, nuspec-selected READMEs, and rendered NuGet pages, latest timed quickstarts, untimed Kubernetes pass, community files/private reporting, agent rules, public Docs disposition, archive dispositions); any open gate blocks final launch acceptance | Audit all ten rows of the ledger launch-gate table against PRD §8.3 |
| R3, NFR-6 · Optional demo and accessibility | Optional front-door demo (present or omitted) and public launch links/images | If present, demo is ≤ 30 seconds, shows current UI, and has a text alternative (otherwise recorded as omitted); meaningful link text, alt text, and text equivalents for informational images verified on front door and public launch surfaces | Manual accessibility and rendering review on signed-out GitHub pages |

Verify: From a full-history `Hexalith.Docs` checkout, run `python3 scripts/validate_registry.py --check-sources --forecast` for a Go/No-Go checkpoint (or `python3 scripts/validate_registry.py --check-sources --check-catalog --forecast` for final launch approval), then audit `_bmad-output/initiative-docs/launch-ledger.md` to confirm either (a) a dated checkpoint No-Go/deferral with zero waived gates or (b) linked verified receipts for all ten PRD §8.3 gates and dated launch-maintainer acceptance.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-publish-the-organization-entry-point/epic-publish-the-organization-entry-point.md, Requirements and Constraints
- evidence — _bmad-output/initiative-docs/launch-ledger.md, Launch checkpoints and Launch gates on 19 December 2026
- requirements — _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md, §8.3 Launch gate and §8.4 Rollout sequence and decision points
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-4, AD-5, AD-11, AD-16 and Delivery boundaries
- protocol — docs/stranger-test.md, Prepare the run, Time the journey and Record the outcome
- forecast — docs/development.md, Review inventory and forecast capacity
- inventory — docs/module-registry.json

## Notes

- High risk. Announcing launch with an unverified gate or broken quickstart exposes first-time newcomers to failing setup steps and unverified package pages.
- Extra high-risk check beyond criteria: immediately before public launch announcement, a maintainer performs a signed-out browser spot-check of `github.com/Hexalith`, the live "Try it" link, `Hexalith.Docs` "Start here" links, and one sampled republished NuGet package page.
- 1 January 2027 checkpoint snapshot (26 December 2026): Epic 2 Track A (`2.13`→`2.10`→`2.14`) and Track B (`2.11`→`2.12`) keep `2.7` and both pilots (`3.1`, `3.2`) blocked (`0 of 21` Level 1, `0 of 103` proposed packages verified), 19 of 21 inventories are pending after `6d73df2` (including 3 pending empty sets: `AI.Tools`, `CiCd`, `Platform`), and D-2 (`Platform` dev container and `McpCli` Projects create) remains open — ready to record an evidenced No-Go / deferral on 1 January 2027 without recording final launch acceptance.
