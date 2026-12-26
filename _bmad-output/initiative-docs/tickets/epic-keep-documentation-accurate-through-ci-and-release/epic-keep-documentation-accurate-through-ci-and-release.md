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

The shared pipeline is ready for pilot and repository migrations when all five checks pass.

1. `Hexalith.Docs` passes the paired, sample, published-README, agent-rule and live-link checks without blocking defects.
2. `Hexalith.Builds` releases the full docs checker, stage-3 sample step and `docs(readme)` patch selector.
3. `Hexalith.CiCd` delivers managed settings, suppressions, the planning-ID ban in commit lint, guard protection and shared SonarQube Cloud analysis with hosted evidence under R8.
4. `Hexalith.AI.Tools` publishes the documentation rules in at most 100 lines with the AD-12 quickstart exception.
5. The `Hexalith.Docs` workflow and submodule pins match the qualified revisions.

## Boundaries

- Epic 2 owns the shared enforcement tooling, verification scripts, CI/release pipeline rules, and shared agent rules across `Hexalith.Docs`, `Hexalith.Builds`, `Hexalith.CiCd`, and `Hexalith.AI.Tools`.
- Epic 3 owns migrations, package republishes and NuGet gallery reviews (R3, NFR-2). The [103 known IDs](../../launch-ledger.md#inventory-reconciliation-on-26-december-2026) are proposed pending renewed owner review after the 26 December submodule advance. The BmadSkills caller belongs to its migration (3.7). EventStore's hosted two-minute CI budget belongs to its migration (3.11). Epic 5 owns the organization caller (5.1).
- The CI, link-check and suppression reconciliations (`FR-41`, `FR-45`, `FR-46`) remain assigned to their source owners. The owner selected shared CI for `FR-40`. CiCd policy approval and hosted delivery remain outstanding.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md

## Notes

- Source conflict: R8 (parent R40, FR-40) requires shared analysis. CiCd AD-7, AD-12, AD-14 and AD-21 restrict CI credentials and retire the legacy Sonar token. Builds v6.23.3 has no shared scanner path.
- Decision: 2026-12-25 — The owner retained R8. [Story 2.7](tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md) requires CiCd to obtain the policy amendments and deliver SonarQube Cloud through shared CI. Each in-scope .NET repository must report quality gate and coverage on `main`. This scope decision grants no credential access, registry change or adoption credit.

- Decision: 2026-12-19 — After the rejected Epic 2 retrospective, keep Epic 2 as the single shared enforcement capability (`2.4`–`2.8` added for `Hexalith.Docs` remediation plus `Hexalith.Builds`, `Hexalith.CiCd`, and `Hexalith.AI.Tools` deliveries) and leave built stories `2.1`–`2.3` untouched as the initial `Hexalith.Docs` pass. Per-repository migrations, 103 live package republishes (`NFR-2`), `BmadSkills` caller (`3.7`), EventStore hosted CI timing (`3.11`), and `Hexalith/.github` caller (`5.1`) remain in Epics 3 and 5 to avoid circular dependencies.
- Decision: 2026-12-19 (superseded by the `2.4`/`2.9` split below) — Slice remediation and cross-repo deliveries into 5 stories (`2.4`–`2.8`): `2.4` lands the shared Markdown/fence/`D-PROMPT` parser, capped summary helper, paired checker, CI wiring, and live-link/audit hardening first; `2.5` fixes `.NET` sample restore and publisher coverage after `2.4`; `2.8` (`Hexalith.AI.Tools`) can run in parallel with `2.5`–`2.7` after `2.4`; `2.6` (`Hexalith.Builds`) waits on `2.4` and `2.5`; `2.7` (`Hexalith.CiCd`) waits on `2.6`. Detail `2.4` and `2.5` now; keep `2.6`–`2.8` thin until pickup.
- Decision: 2026-12-20 — The [AD-9 amendment of 2026-12-19](../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md#ad-9--readme-samples-run-as-one-builds-step) resolves the R5 restore conflict from retrospective finding 5. [Story 2.5](tickets/story-fix-package-sample-consumer-restore-and-publisher-coverage.md) verifies source mapping in Docs. Story 2.6 applies the same contract in Builds. The separate AD-12 entry-point work stays with Story 2.8.
- Decision: 2026-12-19 — Under `AD-17`, only CiCd-adopted repositories are required to use `ci.yml`; pre-adoption targets such as `Hexalith.Platform` (`badges.workflow: "tuple-ci.yml"`) validate against their registered workflow name until CiCd delivery lands.
- Decision: 2026-12-19 — Split Story `2.4` into Story `2.4` (shared Markdown/prompt parser, bounded summary helper, paired checker, and registry source checks; zero `.github/` edits, immediately unblocking `2.5`) and Story `2.9` (`after: [4]`, parallel with `2.5`: CI workflow config wiring, live-link/agent-rule/calibration hardening, local working-tree parity with `--committed`/`--audit-report`, `docs/development.md`, and `deferred-work.md`, batching both `.github/workflows/*` edits into one commit). Update `2.6` (`after: [4, 5, 9]`), `2.8` (`after: [4, 9]`), and Epic 3 pilots (`3.1`, `3.2`) to include `2.9`.
- Decision: 2026-12-19 — Normalize `refs/heads/main` to `main` on `github.com/{blob,tree,raw}/` URLs as well as `raw.githubusercontent.com` across paired Docs (`2.4`) and Builds (`2.6`) checkers (align `AD-7` when Winston updates the architecture spine).
- Decision: 2026-12-26 — Replan after [Story 2.10](tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md) withheld Builds `v6.24.0`–`v6.24.2` on three reproduced R2 guard bypasses and uncovered a missing `pull_request.types: edited` trigger in `Hexalith.CiCd` `templates/.github/workflows/ci.yml.j2`. Approve and slice [Story 2.13](tickets/story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md) (`after: [6]`, `medium` risk) in standalone Builds to patch all three bypasses and publish a release above `v6.24.2` before re-qualifying `2.10` (`after: [6, 13]`). Approve and slice [Story 2.14](tickets/story-add-pr-title-edit-trigger-and-deliver-qualified-builds-guard-in-cicd.md) (`after: [10]`, `medium` risk) in standalone CiCd to add `pull_request.types: [opened, synchronize, reopened, edited]` and replace the withheld `v6.24.1`/`v6.24.2` live deliveries independently of the pending Sonar policy/access decision (`2.11`–`2.12`). Sequence [Story 2.11](tickets/story-prove-shared-sonar-analysis-in-builds.md) on `after: [6, 13]` so Builds Sonar releases build on top of the patched guard without colliding on Builds CI workflows (maintainer policy/access approvals proceed in parallel). Keep [Story 2.7](tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md) (`after: [6, 10, 11, 12, 14]`) blocked for Sonar rollout, the four unregistered managed targets (`ChatBot`, `Platform`, `Projects`, `Timesheets`), pilot sample transition, `docs(readme)` release-policy admission, and authorized Docs adoption. Preserve built `2.1`–`2.6`, `2.8`–`2.9`, and existing `2.10`/`2.7` result files untouched.
- Decision: 2026-12-25 — Keep [CiCd integration (2.7)](tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md) blocked. Its [local result](tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md) predates the guard release. Track the remaining Builds and Docs prerequisites separately. Leave the original checker release (2.6) in review. The handoffs below gate completion of the existing CiCd story. Work on the warning configuration can continue while Sonar awaits approval.

## Rollout dependencies on 26 December 2026

**Updated baseline.** [Story 2.10](tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md) withheld `Hexalith.Builds` `v6.24.0` (`6c46e86d`), `v6.24.1` (`b921aab6`), and `v6.24.2` (`62ebf2f5`) on three reproduced guard bypasses (multi-external-parent merge, `restore`-laundered bundled `main` violation, and case-variant protected paths on Linux CI). Meanwhile `Hexalith.CiCd` merged `feat/documentation-policy` (`59a27942`) and delivered withheld `v6.24.2` to 12 `delivered/*` refs at `6b11a052` (`v2026.12.25`; `Hexalith.Works` stayed held at `16d38142` on withheld `v6.24.1`), while `templates/.github/workflows/ci.yml.j2` still omits `pull_request.types: edited`, `.github/workflows/documentation.yml` still pins `v6.23.4` (`82ffd849`), and `ChatBot`, `Platform`, `Projects`, and `Timesheets` still lack `setup/<Repo>.yml`. In `Hexalith.Docs`, `.github/workflows/documentation.yml` still pins `v6.23.3` (`d9c91e14`) while commit `6d73df2` advanced all 19 direct submodule pins (including Builds to withheld `v6.24.2` and CiCd to `963ddc3a`), expiring 19 of 21 inventory confirmations.

Two parallel tracks now gate full CiCd completion (`2.7`):

| Track / order | Owner | Story and required handoff |
| --- | --- | --- |
| Track A · Step 1 (ready after 2.6) | `Hexalith.Builds` | [Fix guard bypasses and publish patch release (2.13)](tickets/story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md) — patch all three reproduced bypasses, keep packaged `maintainer_approvals.py` intact, pass CI/release, and hand an immutable tag above `v6.24.2` to `2.10`. |
| Track A · Step 2 (`after: [6, 13]`) | `Hexalith.Builds` / Docs | [Re-qualify the released guard (2.10)](tickets/story-qualify-the-released-builds-guard-for-cicd-delivery.md) — replay the full guard/approval/restore matrix plus all three bypass regressions against the `2.13` tag and its published CLI `.nupkg` archives. |
| Track A · Step 3 (`after: [10]`) | `Hexalith.CiCd` | [Add PR title edit trigger and deliver qualified guard (2.14)](tickets/story-add-pr-title-edit-trigger-and-deliver-qualified-builds-guard-in-cicd.md) — add `pull_request.types: [opened, synchronize, reopened, edited]` to `ci.yml.j2`, retire withheld `v6.24.1`/`v6.24.2` on registered `delivered/*` refs and `v6.23.4` in CiCd's own `documentation.yml`, and verify hosted warning parity plus PR title-edit rejection without waiting on Sonar. |
| Track B · Step 1 (`after: [6, 13]`, `unknown`) | `Hexalith.CiCd` / org / `Hexalith.Builds` | [Prove shared Sonar analysis in Builds (2.11)](tickets/story-prove-shared-sonar-analysis-in-builds.md) — obtain approved CiCd AD-7/12/14/21 amendments and isolated org access in parallel, then qualify one shared `main` scan on Builds on top of the `2.13` guard patch. |
| Track B · Step 2 (`after: [4, 9, 11]`) | `Hexalith.Docs` | [Verify reusable Sonar callers in Docs (2.12)](tickets/story-verify-reusable-sonar-callers-in-docs.md) — extend the paired Docs check to trace the released Builds reusable workflow on default-branch pushes. |
| Convergence (`after: [6, 10, 11, 12, 14]`) | `Hexalith.CiCd` / modules / Docs | [Complete CiCd integration and Docs adoption (2.7)](tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md) — deliver shared Sonar analysis across eligible .NET targets, register and deliver the 4 missing targets (`ChatBot`, `Platform`, `Projects`, `Timesheets`), verify pilot native-sample transition and `docs(readme)` release-policy admission, and obtain explicit Docs maintainer adoption aligning both Docs Builds pins and renewed inventories. |

## Rollout dependencies on 25 December 2026

**Baseline.** [Builds v6.24.0](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51815724650) at `6c46e86d` includes the [guard](https://github.com/Hexalith/Hexalith.Builds/commit/c17b74ca9ad2b9f1ec5ad82e18a6197098855e3b). [CiCd delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51821241112) advanced 13 accepted refs to [`70f79dd2`](https://github.com/Hexalith/Hexalith.CiCd/tree/70f79dd2e33f88eff201333cef294a8257030549/rendered). All 13 renders use `warn` and omit both new fields. The [documentation candidate](https://github.com/Hexalith/Hexalith.CiCd/commit/277ecbdf86d4dc1d642a3cd12b349645da9a8161) still selects v6.23.4. Its explicit settings, standalone check and policy amendments have no hosted delivery evidence. The earlier 13 warning comparisons apply only to the baseline in the local result.

| Owner and order | Evidence required for the handoff |
| --- | --- |
| Builds after the checker release | [Qualify the guard (2.10)](tickets/story-qualify-the-released-builds-guard-for-cicd-delivery.md) at the selected release. Verify protected edits, commit lint and restore against the accepted approval source. Recheck if the release changes. |
| CiCd and organization maintainers in parallel | Obtain the four [Sonar policy amendments](https://github.com/Hexalith/Hexalith.CiCd/blob/277ecbdf86d4dc1d642a3cd12b349645da9a8161/docs/proposals/shared-sonar-analysis.md) and isolated access. [Builds proves the shared scan (2.11)](tickets/story-prove-shared-sonar-analysis-in-builds.md) in its own CI. [Docs verifies the reusable caller (2.12)](tickets/story-verify-reusable-sonar-callers-in-docs.md) against that release before relying on it in managed checks. |
| CiCd candidate and delivery (2.7) | Reconcile the branch with the accepted baseline. Confirm the selected release with Builds. Regenerate from setup with explicit `docs: warn`, `readmeSamples: false` and `docsSuppressions: []` unless reviewed otherwise. Require zero drift, full hosted validation including online checks, and CiCd's own hosted checker matching local output. Keep the candidate off main until qualified. Require policy admission of the README patch selector before any republish. |
| CiCd and module owners (2.7) | Match each accepted `delivered/<Repo>` revision to its caller, configuration, perimeter, Builds tag and gitlink. Record the module SHA, hosted warning run, elapsed time, local parity, suppressions and overall CI result separately. Exercise guard approvals and negative cases, weekly reporting and both pilots' native samples. Keep each missing target open. |
| Docs maintainer after verified delivery (2.7) | With explicit authorization, adopt only the validated merged CiCd revision. Reconcile the Docs workflow's v6.23.3 (`d9c91e14`) and direct Builds pin (`e7028e68`) at the same qualified release. Recheck all inventory rows, source audit, forecast and both hosted Docs jobs on the candidate. Keep CiCd pending at zero without renewed approval. |

**Managed delivery.** The 17 managed targets include AI.Tools. ChatBot, Platform, Projects and Timesheets still need registration and delivery. Keep Platform's `tuple-ci.yml` until CiCd delivers `ci.yml`.

**Sonar coverage.** Reassess all 21 repositories. The 17 provisional .NET candidates comprise 12 registered modules, the four missing targets and Builds in its own CI. For each eligible repository require one verified project and matching trusted `main` revision, CI and analysis links, quality gate and coverage. Resolve both legacy pilot projects with their owners before enrollment. Only the Docs maintainer confirms keys after delivery.

Keep the [pilot transition](../epic-migrate-the-two-package-pilots-then-the-remaining-repositories/epic-migrate-the-two-package-pilots-then-the-remaining-repositories.md#notes) separate from promotion. Neither pilot migration, EventStore timing, package publication nor a standalone caller is a prerequisite for shared delivery.
