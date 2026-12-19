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

The shared enforcement and verification pipeline is ready for pilot and repository migrations: `Hexalith.Docs` offline paired, sample, published-README, agent-rule, and live-link checks pass without blocking defects; `Hexalith.Builds` releases the full docs checker, stage-3 sample step, and `docs(readme)` patch selector; `Hexalith.CiCd` delivers managed knobs, suppressions, commit-lint planning-ID bans, guard protection, and the FR-40 Sonar disposition; `Hexalith.AI.Tools` publishes the `<= 100`-line documentation rules and AD-12 quickstart exception; and `Hexalith.Docs` workflow and submodule pins match those released revisions.

## Boundaries

- Epic 2 owns the shared enforcement tooling, verification scripts, CI/release pipeline rules, and shared agent rules across `Hexalith.Docs`, `Hexalith.Builds`, `Hexalith.CiCd`, and `Hexalith.AI.Tools`.
- Out of Epic 2 (owned downstream): per-repository migrations and the 103 live package republishes / NuGet gallery reviews (`R3` / `FR-15`, `NFR-2`) belong to Epic 3 (`3.1`–`3.21`); `Hexalith.BmadSkills` caller wiring belongs to `3.7`; EventStore’s hosted ≤ 2-minute CI timing measurement (`NFR-7`) belongs to `3.11`; and `Hexalith/.github` caller wiring belongs to Epic 5 (`5.1`).
- The CI, link-check, and suppression reconciliations (`FR-41`, `FR-45`, `FR-46`) remain assigned to their source owners, and `FR-40` (SonarQube Cloud) remains open pending the `Hexalith.CiCd` / owner disposition.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md

## Notes

- Decision: 2026-12-19 — After the rejected Epic 2 retrospective, keep Epic 2 as the single shared enforcement capability (`2.4`–`2.8` added for `Hexalith.Docs` remediation plus `Hexalith.Builds`, `Hexalith.CiCd`, and `Hexalith.AI.Tools` deliveries) and leave built stories `2.1`–`2.3` untouched as the initial `Hexalith.Docs` pass. Per-repository migrations, 103 live package republishes (`NFR-2`), `BmadSkills` caller (`3.7`), EventStore hosted CI timing (`3.11`), and `Hexalith/.github` caller (`5.1`) remain in Epics 3 and 5 to avoid circular dependencies.
- Decision: 2026-12-19 (superseded by the `2.4`/`2.9` split below) — Slice remediation and cross-repo deliveries into 5 stories (`2.4`–`2.8`): `2.4` lands the shared Markdown/fence/`D-PROMPT` parser, capped summary helper, paired checker, CI wiring, and live-link/audit hardening first; `2.5` fixes `.NET` sample restore and publisher coverage after `2.4`; `2.8` (`Hexalith.AI.Tools`) can run in parallel with `2.5`–`2.7` after `2.4`; `2.6` (`Hexalith.Builds`) waits on `2.4` and `2.5`; `2.7` (`Hexalith.CiCd`) waits on `2.6`. Detail `2.4` and `2.5` now; keep `2.6`–`2.8` thin until pickup.
- Source conflict (R5 / AD-9): `AD-9` in `_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md` specifies a `<clear />`-only consumer `NuGet.Config`, which contradicts real `.NET` package restore (`NU1101` on packages with external dependencies such as `Hexalith.Commons` and non-host TFMs such as `net10.0` on SDK `11.0.101`, verified in retrospective Finding #5). Hand off to Winston (`bmad-agent-architect`) to amend `AD-9` to `<packageSourceMapping>` (and `AD-12` for identical `bmad:context` blocks) before `2.5` builds.
- Decision: 2026-12-19 — Under `AD-17`, only CiCd-adopted repositories are required to use `ci.yml`; pre-adoption targets such as `Hexalith.Platform` (`badges.workflow: "tuple-ci.yml"`) validate against their registered workflow name until CiCd delivery lands.
- Decision: 2026-12-19 — Split Story `2.4` into Story `2.4` (shared Markdown/prompt parser, bounded summary helper, paired checker, and registry source checks; zero `.github/` edits, immediately unblocking `2.5`) and Story `2.9` (`after: [4]`, parallel with `2.5`: CI workflow config wiring, live-link/agent-rule/calibration hardening, local working-tree parity with `--committed`/`--audit-report`, `docs/development.md`, and `deferred-work.md`, batching both `.github/workflows/*` edits into one commit). Update `2.6` (`after: [4, 5, 9]`), `2.8` (`after: [4, 9]`), and Epic 3 pilots (`3.1`, `3.2`) to include `2.9`.
- Decision: 2026-12-19 — Normalize `refs/heads/main` to `main` on `github.com/{blob,tree,raw}/` URLs as well as `raw.githubusercontent.com` across paired Docs (`2.4`) and Builds (`2.6`) checkers (align `AD-7` when Winston updates the architecture spine).
