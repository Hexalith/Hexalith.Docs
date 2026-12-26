---
type: initiative
title: "Docs"
created: 2026-12-04
sources: ["_bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md", "_bmad-output/initiative-docs/sprint-change-proposal-2026-11-20/sprint-change-proposal-2026-11-20.md", "_bmad-output/initiative-docs/archive-v6/epics.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/brief-docs-2026-11-09/brief-docs-2026-11-09.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
status: in-progress
---

# Docs

## Description

Give newcomers a clear guide to Hexalith and give maintainers one standard, registry and verification path across the 21 in-scope repositories.

## Outcome

A newcomer finds the right module and follows its verified quickstart, up to a first project operation within 20 minutes for the organization’s Try it route.

## Requirements

- R1 (FR-1): A maintainer or AI agent can read the complete standard in one authoritative document in Hexalith.Docs.
- R2 (FR-2): The front door, the About descriptions, the docs check, and the migration prompt all read one machine-readable module registry.
- R3 (FR-3): A maintainer or agent can copy a README template that already follows the README skeleton.
- R4 (FR-4): A maintainer or agent can copy a template for the development guide and for the operations page.
- R5 (FR-5): A maintainer can add a dev container to a runnable repository by copying the template.
- R6 (FR-6): A maintainer or agent can write an AI prompt from a pattern in the standard, with one variant per block type.
- R7 (FR-7): An AI agent given the migration prompt and an in-scope repository can prepare a migration for maintainer review. Realizes UJ-5.
- R8 (FR-8): A reader can learn from guides in Hexalith.Docs how Hexalith modules fit together.
- R9 (FR-9): The README of every in-scope repository contains these sections in this order, with nothing after License:
- R10 (FR-10): A reader can take in a README quickly.
- R11 (FR-11): The same one-sentence description identifies a repository wherever a reader meets it.
- R12 (FR-12): Every repository README renders correctly on GitHub and follows the NuGet-safe source rules below. A README packed in a published package must also render correctly on its NuGet page.
- R13 (FR-13): Checked pages, the front door, and the community files contain no internal planning content.
- R14 (FR-14): Content that isn't for README readers moves to where it belongs.
- R15 (FR-15): Once a repository's migration lands, every package it publishes gets a new version, before launch.
- R16 (FR-16): Any repository may keep or add per-package READMEs. Hexalith.Commons already has them.
- R17 (FR-17): A reader sees a first action that matches what they came to do.
- R18 (FR-18): A reader knows everything a quickstart needs before the first step.
- R19 (FR-19): A developer can add a package and make a working call. Realizes UJ-2.
- R20 (FR-20): A developer can run a module and make a first call. Realizes UJ-3.
- R21 (FR-21): A developer can install a tool and run a first command.
- R22 (FR-22): A newcomer can hand any quickstart block to their AI coding agent.
- R23 (FR-23): A newcomer can go from the front door to a first Hexalith operation, run by their own AI agent, on their own machine in 20 minutes or less. They can use the setup command or the AI prompt. Realizes UJ-1.
- R24 (FR-24): An operator can deploy Platform to Kubernetes by following a how-to.
- R25 (FR-25): A first visitor learns what Hexalith is, and where to start, from one screen.
- R26 (FR-26): The front door never promises what the product doesn't do.
- R27 (FR-27): The front door may show a demo video or GIF of "Try it" in action, 30 seconds or less. It is optional and not part of the launch gate.
- R28 (FR-28): A visitor browsing the organization page sees accurate metadata on every in-scope repository.
- R29 (FR-29): The front door and pinned repositories direct visitors to current work. The maintainer records and applies a decision for each archive candidate.
- R30 (FR-30): A visitor sees the most important repositories first.
- R31 (FR-31): Hexalith.Docs and `Hexalith/.github` are public early enough for links to them to work.
- R32 (FR-32): The repository is already public, so the check is immediate. It isn't a launch-time task.
- R33 (FR-33): A contributor finds the same community files in every in-scope repository.
- R34 (FR-34): The community files apply everywhere, because no in-scope repository overrides them.
- R35 (FR-35): A security researcher has a real channel for reporting a vulnerability.
- R36 (FR-36): A contributor can build and test any in-scope repository that has code by following one page. Realizes UJ-4.
- R37 (FR-37): An operator finds runbooks and release procedures in `docs/`, not in the README.
- R38 (FR-38): A README shows at most five badges, all from the allowed set.
- R39 (FR-39): Every badge reads a live source about its own repository.
- R40 (FR-40): Every in-scope repository that has .NET code gets a quality gate and coverage from the shared CI.
- R41 (FR-41): The shared CI includes a docs check that judges checked pages against the standard.
- R42 (FR-42): Each repository's docs check mode can be seen and changed in one place.
- R43 (FR-43): The docs check runs in all 21 in-scope repositories and in `Hexalith/.github`.
- R44 (FR-44): An agent can fix a finding without opening the standard. Realizes UJ-6.
- R45 (FR-45): Links keep working, and a flaky external site doesn't turn `main` red.
- R46 (FR-46): Nobody can quietly pass the docs check by suppressing a rule.
- R47 (FR-47): An AI agent receives the documentation rules with the shared agent instructions.
- R48 (FR-48): An agent that starts work in any in-scope repository reaches the documentation rules.
- R49 (FR-49): The documentation rules stay short enough that agents follow them.
- R50 (FR-50): Public docs and agent instructions name module categories the same way.
- R51 (FR-51): Every quickstart has a time target that stranger tests verify.
- R52 (FR-52): The time targets are checked against real measurements before Level 2 work starts.
- R53 (FR-53): A maintainer can run a repeatable agent stranger test on any quickstart.
- R54 (FR-54): The agent stranger test runs whenever a quickstart might have changed.
- R55 (FR-55): An outside tester confirms "Try it" before launch.
- R56 (FR-56): Maintainers and agents can see each in-scope repository's progress and evidence in one place.
- R57 (FR-57): An in-scope repository reaches Level 1 "Clean" when every item below holds.
- R58 (FR-58): Every timed quickstart meets its time target, and "Try it" works.
- R59 (FR-59): The organization has a public `Hexalith/.github` repository.
- R60 (FR-60): Every in-scope repository has its own LICENSE file. The organization can't supply one as a default.
- R61 (FR-61): A maintainer or agent can run a stranger test the same way every time.
- R62 (FR-62): A maintainer can check that a README is written for people.
- R63 (FR-63): A newcomer's agent can run a quickstart in a fresh clone.
- R64 (FR-64): An agent can run the docs check before pushing.
- R65 (FR-65): Public planning folders expose no credentials or sensitive operational detail.
- R66 (FR-66): Once ChatBot's chat ships in Platform's one-command composition, "Try it" ends at a first chat message. This is an upgrade after launch, not a launch condition.
- R67 (approved sprint change): Protect the whole log transaction and test concurrent acknowledgements.
- R68 (approved sprint change): Reconcile the naming contract against distribution guidance and verify both IDE copies.
- R69 (approved sprint change): Adopt its existing reviewed repair and validate direct declarations without initializing nested modules.

## Constraints

- Keep one authoritative standard and registry. Inputs identify the owning repository, version, and candidate revision.
- Keep public documentation free of internal planning references. Keep private review findings outside publication.
- Route shared CI and package release policy through the owning teams. Maintainers retain confirmation, release and launch decisions.
- Keep the PRD launch scope unchanged. Chat, cloud-provider deploys and hosted demos remain later work.
- NFR-1 (Writing for people): The reviewer completes the readability checklist on the rendered page. Record unclear steps from the trial friction log.
- NFR-2 (Rendering parity): Review GitHub rendering for each migration and the actual NuGet page for each confirmed package ID.
- NFR-3 (Honest claims): Trace each badge, public capability and time claim to a live source or eligible trial.
- NFR-4 (Commands run as printed): A fresh user reaches the documented output using only the listed prerequisites and inputs.
- NFR-5 (One source per rule): Resolve every checker and AI.Tools rule ID against the standard’s single rule table.
- NFR-6 (Accessibility): Check meaningful link text and alt text. The optional demo and any informational image have a text equivalent.
- NFR-7 (CI time budget): Measure the added documentation-check time on EventStore. The PRD budget is two minutes or less.
- NFR-8 (Secret handling): Use ignored local input or a hidden prompt for credentials. A request for a secret in chat fails the trial.
- NFR-9 (Contained agent actions): Check that prompts confine changes to the clone or container, prerequisites name host changes, and maintainers control container and entry-point changes.

## Done when

Launch happens only when all of these hold:

1. "Try it" passes the human stranger test (FR-55). That requires Platform stories 3.2 to 3.8 (D-2).
2. All 21 in-scope repositories reach Level 1 "Clean", with the docs check in fail mode (FR-57).
3. Every published quickstart block meets its time target in its latest agent stranger test (FR-58).
4. Every package has a republished version that shows its migrated README (FR-15).
5. The front door is published with the "Try it" link, lists only in-scope repositories, and the pinned set is chosen (FR-25, FR-26, FR-30).
6. The community files are live in the public `Hexalith/.github`, and private vulnerability reporting is on (FR-33 to FR-35, FR-59).
7. The documentation rules are published in Hexalith.AI.Tools and reachable from every in-scope repository (FR-47, FR-48).
8. Hexalith.Docs is public with the overview guide (FR-8, FR-31).
9. One independent agent completes the Kubernetes how-to unaided and obtains its documented result. This gate has no time limit (FR-24).
10. The exposure reviews are complete (FR-32, FR-65), and the archive decisions are applied (FR-29).

## Boundaries

Docs owns the shared guidance, catalog, migration evidence and launch decision record. The owning repositories retain module documentation, runbooks, product work and CI configuration.

## References

- prd — _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md
- prd addendum — _bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md
- brief — _bmad-output/initiative-docs/brief-docs-2026-11-09/brief-docs-2026-11-09.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- approved workspace changes — _bmad-output/initiative-docs/sprint-change-proposal-2026-11-20/sprint-change-proposal-2026-11-20.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md
- archived backlog — _bmad-output/initiative-docs/archive-v6/epics.md
- archived tracker — _bmad-output/initiative-docs/archive-v6/sprint-status.yaml

## Notes

- Decision: 2026-12-26 — Replan Epic 2 cross-repo handoffs after [Story 2.10](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md) withheld Builds `v6.24.0`–`v6.24.2` on three reproduced guard bypasses and flagged a missing `pull_request.types: edited` trigger in `Hexalith.CiCd`. Approve [Builds guard patch release (2.13)](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md) ahead of `2.10` re-qualification and [CiCd PR-title trigger and qualified-guard delivery (2.14)](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-add-pr-title-edit-trigger-and-deliver-qualified-builds-guard-in-cicd.md) ahead of `2.7` so live withheld `v6.24.1`/`v6.24.2` deliveries are retired without waiting on Sonar, and sequence `2.11` (`after: [6, 13]`) so Builds Sonar releases include the patched guard while policy/access approvals proceed in parallel. Pilots (`3.1`, `3.2`) and migrations (`3.3`–`3.21`) remain held behind `2.7` and renewed inventories after the 26 December submodule advance (`6d73df2`); defer bulk owner re-confirmation to `2.7` and Epic 3 migrations without slicing a new Epic 1 story. Organization entry-point publishing (`5.1`, without "Try it") and the **1 January 2027 Go/No-Go checkpoint** (`5.2`, tracking toward an evidenced no-go/deferral under PRD §8.4) remain unblocked. Keep all six epics, ten launch gates, and upstream PRD/architecture companions unchanged.
- Decision: 2026-12-25 — The owner approved the four follow-up stories for inventory renewal (1.5), guard qualification (2.10), shared Sonar analysis (2.11) and reusable caller verification (2.12). Inventory confirmations, Sonar policy and access, and rollout authorization remain with the designated maintainers.
- Decision: 2026-12-25 — [Inventory renewal](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/tickets/story-renew-package-inventories-at-the-reviewed-revisions.md) runs alongside [shared CI qualification](tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-25-december-2026). Each migration needs its own current approval. The full forecast needs all 21. Keep the 1 January review open to evidence and a no-go while the [forecast](launch-ledger.md#launch-checkpoints) is incomplete. Keep the six epics and ten launch conditions unchanged.
- Move the launch date rather than waive a gate. The original timing plan and fallback remain in PRD §8.4.
- Decision: 2026-12-04 — Keep the approved six epics and 36 story IDs, criteria and recorded states. The archived v6 backlog is the historical source for the ticket mapping. This Method migration did not accept any product work.
- Decision: 2026-12-04 — Declare existing cross-epic dependencies in the initiative index and list workspace reliability before module migration. Only the Conversations migration needs the workspace pin repair. Other module migrations do not wait for that epic.
- The 19 December Method trace maps all 69 requirements to entries. Nine plans still lack epic-local requirement references. Use the [launch ledger](launch-ledger.md#launch-gates-on-19-december-2026) for acceptance evidence.
- Decision: 2026-12-04 — Move the first launch go/no-go from 1 December 2026 to 1 January 2027. Evidence collection can continue under Decide launch (5.2). The 15 December Try it checkpoint and the ten launch gates are unchanged. The new checkpoint is not a launch date. [Launch ledger](launch-ledger.md#publication-and-release-decisions)
- 2026-12-19 — The [confirmed catalog](launch-ledger.md#public-catalog-on-19-december-2026) resolves both missing Folders and Projects package IDs. Signed-out checks saw the maintainer commit. The completed exposure review covers the earlier baseline only. Continued visibility of the observed revision requires immediate review.
- 2026-12-19 — The [authoring rehearsal](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/tickets/story-supply-authoring-materials-plan.md#authoring-checks-on-19-december-2026) covers the corrected prompts, filled templates, overview and one pilot audit. Run it and Try it still need qualifying environments and first calls. The [workspace checks](tickets/epic-keep-the-documentation-workspace-reliable/epic-keep-the-documentation-workspace-reliable.md#notes) remain separate.
- 2026-12-19 — Both [pilots](launch-ledger.md#pilot-checks-on-19-december-2026) remain in warning mode. The 15 December Try it checkpoint lacks a qualifying run. The [launch checkpoints](launch-ledger.md#launch-checkpoints) record the January fallback rule, missing capacity inputs and outstanding maintainer decisions.
- Decision: 2026-12-19 — After Epic 2’s rejected [retrospective](tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md), keep Epic 2 as the shared enforcement capability (`2.4`–`2.8` covering `Hexalith.Docs` remediation plus `Hexalith.Builds`, `Hexalith.CiCd`, and `Hexalith.AI.Tools` deliveries) and keep per-repository adoption (103 package republishes, `BmadSkills` caller `3.7`, EventStore hosted timing `3.11`, and `Hexalith/.github` caller `5.1`) in Epics 3 and 5. Repoint `3.1` and `3.2` prerequisites to `2.4`–`2.8`.
- Decision: 2026-12-19 — Multi-repository epic boundary rule: never mark a cross-repository story built on a single-repository slice without either explicit sibling-repository child tickets or an approved single-repository scope before planning.
- Decision: 2026-12-19 — Split Epic 2 Story `2.4` into Story `2.4` (shared parser, bounded summaries, paired checker, and registry source checks) and Story `2.9` (CI workflow wiring, live-link/agent-rule/calibration hardening, and Docs workflow parity) and add `2.9` to `3.1` and `3.2` prerequisites.
