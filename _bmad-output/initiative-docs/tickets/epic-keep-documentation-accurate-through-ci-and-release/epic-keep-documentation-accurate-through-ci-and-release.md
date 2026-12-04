---
type: epic
title: "Keep documentation accurate through CI and release"
created: 2026-12-04
parent: initiative-docs
covers: ["R12", "R13", "R15", "R16", "R19", "R38", "R39", "R40", "R41", "R42", "R43", "R44", "R45", "R46", "R47", "R48", "R49", "R50", "R63", "R64"]
sources: ["_bmad-output/initiative-docs/initiative-docs.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
status: in-progress
---

# Keep documentation accurate through CI and release

## Description

A maintainer can reproduce a CI finding locally and verify that the README a consumer receives belongs to the released package.

## Outcome

The same rules run locally and in CI. Package examples and publishing are verified, and badge and agent guidance are traceable.

## Requirements

- R1 (parent R12): Every repository README renders correctly on GitHub and follows the NuGet-safe source rules below. A README packed in a published package must also render correctly on its NuGet page.
- R2 (parent R13): Checked pages, the front door, and the community files contain no internal planning content.
- R3 (parent R15): Once a repository's migration lands, every package it publishes gets a new version, before launch.
- R4 (parent R16): Any repository may keep or add per-package READMEs. Hexalith.Commons already has them.
- R5 (parent R19): A developer can add a package and make a working call. Realizes UJ-2.
- R6 (parent R38): A README shows at most five badges, all from the allowed set.
- R7 (parent R39): Every badge reads a live source about its own repository.
- R8 (parent R40): Every in-scope repository that has .NET code gets a quality gate and coverage from the shared CI.
- R9 (parent R41): The shared CI includes a docs check that judges checked pages against the standard.
- R10 (parent R42): Each repository's docs check mode can be seen and changed in one place.
- R11 (parent R43): The docs check runs in all 21 in-scope repositories and in `Hexalith/.github`.
- R12 (parent R44): An agent can fix a finding without opening the standard. Realizes UJ-6.
- R13 (parent R45): Links keep working, and a flaky external site doesn't turn `main` red.
- R14 (parent R46): Nobody can quietly pass the docs check by suppressing a rule.
- R15 (parent R47): An AI agent receives the documentation rules with the shared agent instructions.
- R16 (parent R48): An agent that starts work in any in-scope repository reaches the documentation rules.
- R17 (parent R49): The documentation rules stay short enough that agents follow them.
- R18 (parent R50): Public docs and agent instructions name module categories the same way.
- R19 (parent R63): A newcomer's agent can run a quickstart in a fresh clone.
- R20 (parent R64): An agent can run the docs check before pushing.

## Constraints

- Keep checkout-local checks in Builds, paired inventory/pin checks in Docs and managed suppressions in CiCd.
- Match the release-tag package README and rendered public page to the confirmed source inventory.
- NFR-2 (Rendering parity): Review GitHub rendering for each migration and the actual NuGet page for each confirmed package ID.
- NFR-3 (Honest claims): Trace each badge, public capability and time claim to a live source or eligible trial.
- NFR-5 (One source per rule): Resolve every checker and AI.Tools rule ID against the standard’s single rule table.
- NFR-7 (CI time budget): Measure the added documentation-check time on EventStore. The PRD budget is two minutes or less.
- NFR-9 (Contained agent actions): Check that prompts confine changes to the clone or container, prerequisites name host changes, and maintainers control container and entry-point changes.

## Done when

The same rules run locally and in CI. Package examples and publishing are verified, and badge and agent guidance are traceable.

## Boundaries

The CI, link-check and suppression reconciliations remain assigned to their source owners.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md
