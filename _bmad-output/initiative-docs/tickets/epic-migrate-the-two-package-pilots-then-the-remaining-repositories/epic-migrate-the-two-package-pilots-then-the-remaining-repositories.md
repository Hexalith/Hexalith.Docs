---
type: epic
title: "Migrate the two package pilots, then the remaining repositories"
created: 2026-12-04
parent: initiative-docs
covers: ["R9", "R10", "R11", "R12", "R13", "R14", "R15", "R16", "R17", "R18", "R19", "R21", "R22", "R28", "R34", "R36", "R37", "R38", "R39", "R48", "R56", "R57", "R60", "R62", "R63"]
sources: ["_bmad-output/initiative-docs/initiative-docs.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
status: in-progress
---

# Migrate the two package pilots, then the remaining repositories

## Description

Each repository gives its intended reader a verified first action. Commons and PolymorphicSerializations establish the evidence and review effort for the remaining 19 migrations.

## Outcome

Both pilots and each remaining repository have an evidenced Level 1 disposition against the common criteria.

## Requirements

- R1 (parent R9): The README of every in-scope repository contains these sections in this order, with nothing after License:
- R2 (parent R10): A reader can take in a README quickly.
- R3 (parent R11): The same one-sentence description identifies a repository wherever a reader meets it.
- R4 (parent R12): Every repository README renders correctly on GitHub and follows the NuGet-safe source rules below. A README packed in a published package must also render correctly on its NuGet page.
- R5 (parent R13): Checked pages, the front door, and the community files contain no internal planning content.
- R6 (parent R14): Content that isn't for README readers moves to where it belongs.
- R7 (parent R15): Once a repository's migration lands, every package it publishes gets a new version, before launch.
- R8 (parent R16): Any repository may keep or add per-package READMEs. Hexalith.Commons already has them.
- R9 (parent R17): A reader sees a first action that matches what they came to do.
- R10 (parent R18): A reader knows everything a quickstart needs before the first step.
- R11 (parent R19): A developer can add a package and make a working call. Realizes UJ-2.
- R12 (parent R21): A developer can install a tool and run a first command.
- R13 (parent R22): A newcomer can hand any quickstart block to their AI coding agent.
- R14 (parent R28): A visitor browsing the organization page sees accurate metadata on every in-scope repository.
- R15 (parent R34): The community files apply everywhere, because no in-scope repository overrides them.
- R16 (parent R36): A contributor can build and test any in-scope repository that has code by following one page. Realizes UJ-4.
- R17 (parent R37): An operator finds runbooks and release procedures in `docs/`, not in the README.
- R18 (parent R38): A README shows at most five badges, all from the allowed set.
- R19 (parent R39): Every badge reads a live source about its own repository.
- R20 (parent R48): An agent that starts work in any in-scope repository reaches the documentation rules.
- R21 (parent R56): Maintainers and agents can see each in-scope repository's progress and evidence in one place.
- R22 (parent R57): An in-scope repository reaches Level 1 "Clean" when every item below holds.
- R23 (parent R60): Every in-scope repository has its own LICENSE file. The organization can't supply one as a default.
- R24 (parent R62): A maintainer can check that a README is written for people.
- R25 (parent R63): A newcomer's agent can run a quickstart in a fresh clone.

## Constraints

- Keep module README and guide changes in the owning repository and leave CiCd-owned files to CiCd.
- Record package exemptions only for a maintainer-confirmed empty set bound to a source revision.
- NFR-1 (Writing for people): The reviewer completes the readability checklist on the rendered page. Record unclear steps from the trial friction log.
- NFR-2 (Rendering parity): Review GitHub rendering for each migration and the actual NuGet page for each confirmed package ID.
- NFR-4 (Commands run as printed): A fresh user reaches the documented output using only the listed prerequisites and inputs.
- NFR-6 (Accessibility): Check meaningful link text and alt text. The optional demo and any informational image have a text equivalent.
- NFR-7 (CI time budget): Measure the added documentation-check time on EventStore. The PRD budget is two minutes or less.

## Done when

Both pilots and each remaining repository have an evidenced Level 1 disposition against the common criteria.

## Boundaries

Start the pilots once the shared standard, templates, checker and package verification are available. Start the remaining migrations after pilot review.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md

## Common Level 1 criteria

Stories 3.1–3.21 use these criteria. Begin the remaining migrations after pilot review, in CiCd adoption order for managed modules. Each module owner supplies evidence for its own row in the launch ledger.

1. **Identify the candidate.** Record the owning repository SHA, Docs template and registry revision, AI.Tools revision and released Builds checker SHA. Verify managed adoption where applicable, a hosted warning run, merged documentation rules and any registered Sonar analysis. Use the source identities in the Docs acceptance commit even when a developer has newer checkouts.
2. **Review the pages a reader sees.** Check the nine-section README order, 150-line maximum, five-line audience description and 30-line quickstart limit. Record any PRD-permitted time/length exception. Match the confirmed description, quickstarts and package list to the registry. Verify NuGet-safe absolute links and images, live badges, the repository’s own root MIT license, inherited community files, agent entry points, readable GitHub rendering and accessibility. Move release history, contributor steps, operator runbooks and planning material to their designated locations. Follow checked guide links and run the documented commands.
3. **Prove each first action.** Before publishing a package or tool block, one fresh, unaided agent session reaches the documented result on the immutable candidate. This package or tool trial is untimed. Hosted CI must also run each displayed package sample at that revision. A repository can reach Level 1 with its planned Run it block still unpublished. Link to the development guide until the applicable timed qualification passes. A module running in its own workspace needs a v2 manifest, a direct Platform gitlink and the matching pinned module tool. EventStore, Memories and McpCli use Platform’s workspace. Platform alone starts its AppHost with `aspire run`. For flagged frozen CLI or MCP packages, publish an obsolescence notice pointing to McpCli, omit quickstarts and keep every ID in the release count.
4. **Close the checks.** Link the 21-repository calibration from Story 2.1. After warning review, the configuration owner promotes the candidate. Record the hosted fail-mode run URL, the passing Docs registry and pinned-link check at the same module revision, and live-link results when the migration lands. Record a disposition for each mandatory rule, including affirmative manual or report-only review. An unresolved mandatory finding keeps the row open.
5. **Close the release and review.** The maintainer records the readability review and date. For publishers, Story 2.2 supplies a verified public page and matching archive for every confirmed package ID. Record source-built results separately from public results. Only an owner-confirmed empty inventory at the accepted source revision qualifies for a package exemption.

**Common requirements** FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-21, FR-22, FR-28, FR-34, FR-36, FR-37, FR-38, FR-39, FR-48, FR-56, FR-57, FR-60, FR-62, FR-63.

## Notes

- Decision: 2026-12-26 — Keep Commons (3.1) and PolymorphicSerializations (3.2) in progress with promotion, hook removal, `docs(readme)` release, and Level 1 acceptance held behind [CiCd integration (2.7)](../epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-26-december-2026) — now double-blocked on Track A (Builds guard patch `2.13` → guard re-qualification `2.10` → CiCd PR-title edit trigger and qualified-guard re-delivery `2.14`) and Track B (Sonar policy/access and proof `2.11` → Docs caller verification `2.12`) — and behind fresh owner inventory confirmation after the [26 December submodule advance](../../launch-ledger.md#inventory-reconciliation-on-26-december-2026). Live `delivered/Hexalith.Commons` and `delivered/Hexalith.PolymorphicSerializations` (`v2026.12.25`, `6b11a052`) run withheld Builds `v6.24.2` without `pull_request.types: edited` and cannot qualify fail-mode promotion. All 19 remaining migrations (`3.3`–`3.21`) stay blocked on `3.1` and `3.2`; `ChatBot` (`3.9`), `Platform` (`3.17`), `Projects` (`3.18`), and `Timesheets` (`3.20`) also await CiCd registration in `2.7`.
- Decision: 2026-12-25 — Keep Commons (3.1) and PolymorphicSerializations (3.2) in progress. Hold promotion, release and acceptance for [CiCd integration (2.7)](../epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-25-december-2026) and [each pilot's own inventory review](../../launch-ledger.md#inventory-reconciliation-on-25-december-2026). The 12 and two IDs are proposed. Both pilots can supply evidence to CiCd before migration acceptance. The other 19 migrations still wait for both pilots.
- For each pilot, keep its hook until hosted native execution covers every existing example once after successful units and before stage 4. Prove a broken sample blocks stage 4. Remove only duplicate sample work with the owner. Preserve Commons package, symbol and full-family consumer checks. Before promotion verify current 21-source calibration, hosted warning results and maintainer review. Require hosted fail-mode and paired evidence at the same revision for acceptance. Each release requires its own owner decision.
- Decision: 2026-12-19 — After Epic 2’s rejected retrospective, repoint `3.1` (*Pilot Commons*) and `3.2` (*Pilot PolymorphicSerializations*) prerequisites to `2.4`–`2.8` (remediated Docs checks, fixed sample restore, Builds release, CiCd delivery, and published AI.Tools documentation rules) while leaving their existing v6 carry-over plans untouched.
- Decision: 2026-12-19 — Following the split of Story `2.4` into `2.4` + `2.9`, add `2.9` to `3.1` and `3.2` prerequisites so pilot migrations wait on CI workflow wiring and live-link/agent-rule hardening as well.
