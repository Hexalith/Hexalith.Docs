---
type: epic
title: "Establish a guide hub that maintainers can publish"
created: 2026-12-04
parent: initiative-docs
covers: ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R18", "R31", "R32", "R62", "R63", "R65"]
sources: ["_bmad-output/initiative-docs/initiative-docs.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
status: in-progress
---

# Establish a guide hub that maintainers can publish

## Description

Maintainers can publish a guide whose module descriptions, package inventory and quickstarts readers can verify.

## Outcome

The exposure disposition gates public linking. The standard, registry, templates and clean authoring environment pass their documented checks.

## Requirements

- R1 (parent R1): A maintainer or AI agent can read the complete standard in one authoritative document in Hexalith.Docs.
- R2 (parent R2): The front door, the About descriptions, the docs check, and the migration prompt all read one machine-readable module registry.
- R3 (parent R3): A maintainer or agent can copy a README template that already follows the README skeleton.
- R4 (parent R4): A maintainer or agent can copy a template for the development guide and for the operations page.
- R5 (parent R5): A maintainer can add a dev container to a runnable repository by copying the template.
- R6 (parent R6): A maintainer or agent can write an AI prompt from a pattern in the standard, with one variant per block type.
- R7 (parent R7): An AI agent given the migration prompt and an in-scope repository can prepare a migration for maintainer review. Realizes UJ-5.
- R8 (parent R8): A reader can learn from guides in Hexalith.Docs how Hexalith modules fit together.
- R9 (parent R18): A reader knows everything a quickstart needs before the first step.
- R10 (parent R31): Hexalith.Docs and `Hexalith/.github` are public early enough for links to them to work.
- R11 (parent R32): The repository is already public, so the check is immediate. It isn't a launch-time task.
- R12 (parent R62): A maintainer can check that a README is written for people.
- R13 (parent R63): A newcomer's agent can run a quickstart in a fresh clone.
- R14 (parent R65): Public planning folders expose no credentials or sensitive operational detail.

## Constraints

- A maintainer confirms public registry claims. Private exposure details remain with the security maintainer.
- Use the authoritative Docs rule catalog and immutable source identities for cross-repository checks.
- NFR-1 (Writing for people): The reviewer completes the readability checklist on the rendered page. Record unclear steps from the trial friction log.
- NFR-4 (Commands run as printed): A fresh user reaches the documented output using only the listed prerequisites and inputs.
- NFR-5 (One source per rule): Resolve every checker and AI.Tools rule ID against the standard’s single rule table.
- NFR-6 (Accessibility): Check meaningful link text and alt text. The optional demo and any informational image have a text equivalent.
- NFR-8 (Secret handling): Use ignored local input or a hidden prompt for credentials. A request for a secret in chat fails the trial.
- NFR-9 (Contained agent actions): Check that prompts confine changes to the clone or container, prerequisites name host changes, and maintainers control container and entry-point changes.

## Done when

The exposure disposition gates public linking. The standard, registry, templates and clean authoring environment pass their documented checks.

## Boundaries

The security review and signed-out checks gate linking. This does not turn a recorded in-progress story into an accepted disposition.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md

## Notes

- Decision: 2026-12-26 — Commit `6d73df2` advanced all 19 direct submodule pins past the 25 December renewal in `1.5` (`d5cb580`), expiring 19 of 21 owner confirmations ([reconciliation](../../launch-ledger.md#inventory-reconciliation-on-26-december-2026)); only `Hexalith.BmadSkills` and `Hexalith.Docs` remain confirmed. Leave `1.5` in review and do not slice a separate `1.6` story while Builds and CiCd pins are still advancing under Epic 2 (`2.13`→`2.10`→`2.14` and `2.7`); keep the honest `Pending` rows in `launch-ledger.md` and perform owner re-confirmation at Docs adoption (`2.7`) and inside each Epic 3 migration once pins settle.
- Decision: 2026-12-25 — Keep the original standard and inventory work (1.2) in review. [Renew package inventories (1.5)](tickets/story-renew-package-inventories-at-the-reviewed-revisions.md) follows it because [17 more ledger claims expired](../../launch-ledger.md#inventory-reconciliation-on-25-december-2026). Request the two pilot reviews first. A maintainer can record each decision independently. A later source or ID change reopens that row. Prior reviews remain evidence for their original inputs only.
