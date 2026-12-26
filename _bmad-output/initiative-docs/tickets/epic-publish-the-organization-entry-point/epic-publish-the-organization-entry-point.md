---
type: epic
title: "Publish the organization entry point"
created: 2026-12-04
parent: initiative-docs
covers: ["R25", "R26", "R27", "R28", "R29", "R30", "R31", "R33", "R34", "R35", "R55", "R56", "R57", "R58", "R59"]
sources: ["_bmad-output/initiative-docs/initiative-docs.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
---

# Publish the organization entry point

## Description

A visitor can find a current module and try the qualified route from the organization page. The maintainer can trace the launch decision to its evidence.

## Outcome

The organization front door is published only on the stated evidence and the launch maintainer records a disposition for each gate.

## Requirements

- R1 (parent R25): A first visitor learns what Hexalith is, and where to start, from one screen.
- R2 (parent R26): The front door never promises what the product doesn't do.
- R3 (parent R27): The front door may show a demo video or GIF of "Try it" in action, 30 seconds or less. It is optional and not part of the launch gate.
- R4 (parent R28): A visitor browsing the organization page sees accurate metadata on every in-scope repository.
- R5 (parent R29): The front door and pinned repositories direct visitors to current work. The maintainer records and applies a decision for each archive candidate.
- R6 (parent R30): A visitor sees the most important repositories first.
- R7 (parent R31): Hexalith.Docs and `Hexalith/.github` are public early enough for links to them to work.
- R8 (parent R33): A contributor finds the same community files in every in-scope repository.
- R9 (parent R34): The community files apply everywhere, because no in-scope repository overrides them.
- R10 (parent R35): A security researcher has a real channel for reporting a vulnerability.
- R11 (parent R55): An outside tester confirms "Try it" before launch.
- R12 (parent R56): Maintainers and agents can see each in-scope repository's progress and evidence in one place.
- R13 (parent R57): An in-scope repository reaches Level 1 "Clean" when every item below holds.
- R14 (parent R58): Every timed quickstart meets its time target, and "Try it" works.
- R15 (parent R59): The organization has a public `Hexalith/.github` repository.

## Constraints

- Only the launch maintainer can accept the gates. Decline or defer if required evidence is absent.
- Publish the front door and Try it on their separate gates. Do not equate the Go/No-go decision with a launch.
- NFR-3 (Honest claims): Trace each badge, public capability and time claim to a live source or eligible trial.
- NFR-6 (Accessibility): Check meaningful link text and alt text. The optional demo and any informational image have a text equivalent.

## Done when

The organization front door is published only on the stated evidence and the launch maintainer records a disposition for each gate.

## Boundaries

The front door can go live before Try it qualifies. A Go/No-go decision can record a no-go without a premature launch claim.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md

## Notes

- Decision: 2026-12-26 — Keep `5.1` (*Publish community and organization pages*) unblocked after `2.6` (`v6.23.3` `org` profile): `Hexalith/.github` is a standalone non-.NET caller unaffected by the Builds guard withholding (`2.13`→`2.10`→`2.14`) or Sonar decision (`2.11`→`2.12`→`2.7`), so community files, private vulnerability reporting, archive dispositions, and the front door (without the "Try it" link) can proceed in parallel (reconcile continued-visibility approval if linking Docs revisions newer than `ee4044af`). Keep `5.2` (*Decide launch*) unblocked for the **1 January 2027 Go/No-Go checkpoint**: with Epic 2 (`2.13`→`2.10`→`2.14` and `2.11`→`2.12`→`2.7`), both pilots (`3.1`, `3.2`), Platform/McpCli D-2 (`4.1`/`4.2`), and 19 expired inventories (`6d73df2`) all open, record an evidenced no-go / launch-date deferral under PRD §8.4 rather than waiving any of the ten launch gates.
- Decision: 2026-12-19 — Pin `5.1` (*Publish community and organization pages*) after `2.6` (*Deliver full docs checker, sample step, and release selector in Builds*) because `5.1` wires the `Hexalith/.github` organization-profile caller workflow.
