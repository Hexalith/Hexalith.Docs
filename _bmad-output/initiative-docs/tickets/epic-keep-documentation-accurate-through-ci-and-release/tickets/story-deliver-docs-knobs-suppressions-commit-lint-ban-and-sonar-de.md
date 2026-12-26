---
id: 7
type: story
title: "Deliver docs knobs, suppressions, commit-lint ban, and Sonar decision in CiCd"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R1, R2, R3, R8, R9, R10, R11, R14]
invariants: [NFR-3, NFR-5, NFR-7, NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/launch-ledger.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds-plan.md, _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md, references/Hexalith.CiCd/_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md, references/Hexalith.CiCd/docs/ad-12-native-readme-samples.md, docs/documentation-standard.md, docs/module-registry.json, docs/development.md]
after: [6, 10, 11, 12, 14]
refined: true
hitl: true
risk: medium
---

# Deliver docs knobs, suppressions, commit-lint ban, and Sonar decision in CiCd

## Description

A maintainer can reproduce a managed module’s documentation checks and see its real SonarQube Cloud results on `main`. Implement the shared policy and delivery in standalone `Hexalith.CiCd`. Start from the [Builds handoff](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds-plan.md#hosted-comparison).

Use the [26 December rollout dependencies](../epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-26-december-2026) (superseding the [25 December baseline](../epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-25-december-2026)) for the remaining work. Completion requires the Builds guard patch (2.13), re-qualified guard (2.10), CiCd PR-title edit trigger and qualified-guard re-delivery (2.14), released shared scanner (2.11), and paired Docs verifier (2.12). Recheck the guard on the exact scanner release selected for delivery.

CiCd and Builds maintainers confirm the inputs before rendering. The organization maintainer provisions Sonar access and verifies each project. Pilot owners coordinate the sample transition. The Docs maintainer controls registry keys and adoption of the verified CiCd revision.

## Requirements

- **R10 — Settings** WHEN rendering `setup/<Repo>.yml`, CiCd shall write the reviewed settings explicitly in the managed `.github/hexalith-ci.json`.
- **R10 — Defaults** WHEN rendering a new registration without overrides, CiCd shall supply `docs: warn`, `readmeSamples: false` and `docsSuppressions: []`.
- **R10 — Invalid input** IF setup violates the selected Builds contract, THEN CiCd shall reject the render before delivery.
- **R9 — Prepare** WHEN enabled, shared CI shall run the offline module check between the guard and restore, including for `solution: none`.
- **R9 — Blocking** IF an unsuppressed fail-level finding affects a checked page in fail mode, THEN shared CI shall stop before restore.
- **R14 — Scope** WHEN checking managed content, Builds shall honor only a reasoned `D-PLANNING` exception for the exact file and full SHA of a verified action or gitlink pin.
- **R14 — Visibility** WHEN the check runs, Builds shall report the suppression count in the job summary.
- **R1 — Examples** WHEN enabled after successful units and any hosted Debug/source qualification, shared CI shall execute the packaged README examples once at the end of stage 3.
- **R1 — Failure** IF the selected README or a sample fails verification, THEN shared CI shall stop before environment setup even in `warn` or `off`.
- **R2 — Commit lint** IF a commit subject or scope contains a story, epic, FR or other planning ID, THEN the shared guard shall reject the commit.
- **R2 — Protected files** IF an entry-point or dev container change lacks trusted maintainer approval for that revision, THEN the guard shall reject it before product checks.
- **R3 — Release policy** WHEN validating an eligible module’s documentation-only history, CiCd shall admit the existing patch selector only for the exact `docs(readme)` type and scope.
- **R8 — Admission** IF CiCd lacks approved amendments to AD-7, AD-12, AD-14 or AD-21, THEN CiCd shall withhold scanner delivery.
- **R8 — Identity** WHEN enabling a repository, CiCd shall bind the shared scan to one maintainer-verified Sonar project for that repository.
- **R8 — Analysis** WHEN an in-scope .NET repository’s `main` build has authorized access, shared CI shall run SonarQube Cloud once for that repository’s project at the built commit.
- **R8 — Results** WHEN the analysis completes, shared CI shall report the quality gate and coverage for that commit.
- **R8 — No access** IF the organization token is unavailable or the event is an untrusted fork, THEN shared CI shall skip analysis without failing the build.
- **R8 — Scanner errors** IF an authorized scan errors or times out, THEN shared CI shall report a failed analysis step.
- **R8 — Evidence** IF analysis fails to complete, is skipped, is stale or names another project, THEN the reviewer shall withhold Sonar acceptance.
- **R11 — Own CI** WHEN CiCd validates its own repository, CiCd shall run the released checker with its committed standalone settings.
- **R11 — Delivery** WHEN a module passes delivery validation, CiCd shall deliver a consistent set of callers, configuration, perimeter and Builds gitlink.
- **R11 — Adoption** WHEN authorized after verified delivery, the Docs maintainer shall advance the direct CiCd gitlink to the validated merged revision.
- **R11 — Incomplete proof** IF required delivery or adoption evidence is missing, THEN the reviewer shall keep this story open.

## Invariants & Boundaries

- NFR-3 — Honest claims.
- NFR-5 — One source per rule.
- NFR-7 — CI time budget.
- NFR-9 — Contained agent actions.
- CiCd owns setup, templates, generated output, guard policy and delivery. Keep variation in setup. No hand-edited renders, module-local workflows, lint configs, scanner hooks or module CI reads of Docs. Own CI and standalone callers use `.github/hexalith-docs.json`.
- Builds owns shared execution and commitlint. Keep the existing guard, skip-marker ban, audit and product gates. Keep all dependency checkouts read-only.
- Maintainers alone change entry points or containers. Preserve foreign text, settings and the byte-identical `bmad:context` blocks. CiCd writes only its owned regions.
- Keep promotion, migrations, public badges, package republication and gallery checks in Epic 3. EventStore timing belongs to 3.11. Caller rollout belongs to 3.7 and 5.1. No release, visibility or launch approval follows from this work.

## Verification

| Case / ID | Input or condition | Expected observable output | Method |
| --- | --- | --- | --- |
| R10 | Fresh setup, reviewed settings, older delivered JSON | New renders contain all three fields. Preserve explicit modes, enabled samples and reviewed exceptions. Legacy omissions still mean off, disabled and empty. | Render twice against the tagged schema and strict reader. Expect byte parity. |
| R10, R14 | Unknown field, invalid mode, quoted boolean, null, samples without a solution, duplicate or malformed exception | Render fails. Previous accepted delivery stays intact. | Isolated negative registrations |
| R9, R10, NFR-5 | Same committed stale workflow badge in the root README with and without a solution | Off skips content. Warn reports `D-BADGE` with exit 0. Fail stops before restore. Report-only findings never block. | Compare local and hosted findings, suppression counts and exits using the same revision, configuration and module profile. |
| R14 | Unique `{file, rule, match, reason}` with repository-relative path, exact lowercase 40-hex pin and nonblank reason | One matching occurrence counts once. Reject `D-BADGE`, short hashes and blank reasons. Wrong file, unpinned prose and stale matches leave findings visible with `D-ENFORCEMENT`. | Replay valid and invalid cases through setup and the enabled checker. Confirm summary counts and weekly reporting. |
| R1 | Both pilots, successful units, native samples enabled | One run uses same-revision Release packages on SDK 11 and `net11.0` before the hook. Failed units or disabled samples yield no run. Stale archive or output mismatch blocks stage 4. | Compare hosted order, package identity, output and local check. |
| R2, R3 | Story, epic, FR, NFR, UJ and SM identifiers separately in subject and scope. Frozen histories from 2.3.4. | Reject planning IDs locally and in CI. Allow ordinary versions and scopes. Exact README scope selects 2.3.5. Other docs select nothing. Feature and breaking changes take precedence. Builds excludes docs, test and style. | Exercise the effective guard and selector without publishing. |
| R2, NFR-9 | Change, add or delete `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `.devcontainer.json` or files under `.devcontainer/` | Reject even outside-marker edits with missing, self-asserted or stale approval. Accept externally verified maintainer approval bound to the changed revision. Preserve normal product edits. | Exercise guard, delivery and restore. Compare unowned bytes before and after each operation. |
| R8, NFR-3 | In-scope .NET repository, trusted `main` push, provisioned organization and one verified project | Record repository, source SHA, CI run URL, matching Sonar analysis URL, gate status and measured coverage. | Inspect live results for the same revision. A workflow name, scanner help output or existing key proves nothing. |
| R8 | Completed red gate versus scanner error or timeout | A red gate is a real result. A failed scan provides no metrics. Apply the approved CiCd failure policy and preserve AD-16’s requirement for successful CI before release. | Exercise each outcome separately. Compare the step status, CI conclusion and release eligibility without dispatch. |
| R8, NFR-9 | Missing token, fork, skipped or PR-only scan, unrelated project, non-.NET repository | Tokenless and fork runs skip safely. No credential reaches product hooks, untrusted code, logs or artifacts. No Sonar credit for missing or mismatched results. No scan required for a non-.NET target. | Inspect event results and permitted credential scope without exposing values. |
| R8, NFR-3 | Delivered reusable caller at its pinned release, matching registry key and actual `main` result | Docs can verify the shared path and both badge targets. An unrelated workflow, missing key, wrong project or unsupported metric fails badge review. | Replay the delivered caller through the paired Docs check. It currently recognizes only direct scanner steps. Require Docs owner follow-up if it cannot verify the shared path. Never add a duplicate scan. |
| R11, NFR-5 | CiCd own CI, with no managed configuration | The committed `warn` mode, `module` profile and empty suppressions produce the same findings locally and in hosted CI. | Compare run output against the identical release. Resolve IDs against the Docs catalog. |
| R11, NFR-7 | CiCd registration, generated configuration, delivery record and module commit | Match the accepted `delivered/<Repo>` revision, caller tag, `buildsTag`, perimeter and resolved gitlink. Record checker elapsed time and hosted run per target. | Compare delivery report with committed files. Report skipped targets separately. |
| R11 | Authorized Docs adoption | Direct CiCd pin equals the merged policy SHA. Reconcile inventory evidence and totals at that revision. Without renewed approval use `Pending (0 proposed)` for CiCd. | Check the committed gitlink, source audit and both hosted Docs jobs against local results. |

Verify: Run `run-with-temp uv run --locked --script --python 3.12 tools/render.py --check` from standalone CiCd with the selected tag available locally. Expect zero drift. Require full CiCd validation on the committed candidate before delivery. Run `run-with-temp python3 references/Hexalith.Builds/check.py` from an adopted standalone module. In Docs use `run-with-temp python3 scripts/validate_registry.py --check-sources` with full history, 19 direct pins and the owner-approved BmadSkills revision. Retain the release, policy and target revisions with run links.

### Handoff and rollout

The revisions in steps 1–3 describe the original handoff. On 25–26 December, `Hexalith.CiCd` merged `feat/documentation-policy` (`59a27942`) and delivered withheld `v6.24.2` to 12 `delivered/*` refs (`6b11a052`, `v2026.12.25`; `Hexalith.Works` stayed held at `16d38142` on `v6.24.1`), while `templates/.github/workflows/ci.yml.j2` still omits `pull_request.types: edited` and `ChatBot`, `Platform`, `Projects`, and `Timesheets` still lack registration. [Story 2.13](story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md), [Story 2.10](story-qualify-the-released-builds-guard-for-cicd-delivery.md), and [Story 2.14](story-add-pr-title-edit-trigger-and-deliver-qualified-builds-guard-in-cicd.md) replace those withheld deliveries and close the PR-title trigger gap ahead of Sonar completion here.

1. **Verify the baseline.** Story 2.6 is built and in review. Builds release run `51684768046` published `v6.23.3` at `d9c91e14376677edf7483a9b085b383963930d4f`. Both Docs PR #6 jobs passed in run `51710227013` on the tree of `e5e1e185`. Docs snapshot `37740baa` selected that release in its workflow but pinned Builds `e7028e68` directly. Use the released tag for parity. Reconcile this difference before claiming fresh Docs parity.
2. **Confirm managed inputs with Builds.** Docs pins CiCd `3dbeee98c2fa4b846906f6ad9d54a60446a03431`. Its `builds-version` already selects v6.23.3. The 13 registered module commits match the rendered configuration and release gitlink. They use `warn` and omit both new fields. Recheck all 17 targets at delivery. ChatBot, Platform, Projects and Timesheets lack setup at this snapshot. Keep Platform’s registered `tuple-ci.yml` until CiCd delivers `ci.yml`.
3. **Qualify missing shared behavior.** v6.23.3 supplies the checker, native samples and selector. It lacks the planning-ID ban and shared Sonar path. The current perimeter protects only CiCd markers in entry points. Require Builds release evidence for missing runtime behavior before delivery. Validate the selected successor in lockstep across callers, configuration, perimeters and gitlinks. Never infer support from a render alone.
4. **Preserve pilot coverage.** Keep both existing sample hooks until each pilot receives working native execution. Coordinate removal of only duplicate sample work with the Commons and PolymorphicSerializations owners. Preserve Commons package, symbol and full-family consumer checks. Block transition if any previously covered example would disappear.
5. **Verify coverage.** Record delivery and hosted warning evidence against all 17 targets. Keep each undelivered target open with its owner. Check Sonar eligibility across all 21 registry rows, including Builds in its own CI. Require actual `main` results for every eligible .NET repository. Never count an unregistered target as delivered or a skipped scan as coverage.
6. **Keep acceptance separate.** Require AD-8 calibration, hosted warning evidence and maintainer review before promotion. Require CiCd admission of the module patch rule before first republish. Module owners separately authorize each release and accompanying changes.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md, Requirements and Notes
- handoff — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds-plan.md, Publication on 25 December 2026, Qualification and Hosted comparison
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-2, AD-6, AD-8, AD-9, AD-11, AD-12 and AD-15 through AD-17
- requirements — _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md, FR-13 through FR-15, FR-38 through FR-43, FR-46 and FR-57
- Sonar projects — _bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md, B.6
- verification limits — _bmad-output/initiative-docs/deferred-work.md, default-branch scan conditions and context bytes
- policy — references/Hexalith.CiCd/_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md, AD-1, AD-3 through AD-8, AD-10, AD-12, AD-14 through AD-17 and AD-21
- sample transition — references/Hexalith.CiCd/docs/ad-12-native-readme-samples.md, Decision and Consequences
- verification — references/Hexalith.CiCd/README.md, Linux maintainer quickstart and Online validation
- inventory — docs/module-registry.json, ciOwnerTarget and badges
- adoption — docs/development.md, Review inventory and forecast capacity
- catalog — docs/documentation-standard.md, D-BADGE, D-PLANNING and D-ENFORCEMENT
- evidence — _bmad-output/initiative-docs/launch-ledger.md, Trustworthy signals and agent rules

## Notes

- Decision: 2026-12-25 — The owner chose shared SonarQube Cloud analysis for .NET repositories under R8. See the [epic decision](../epic-keep-documentation-accurate-through-ci-and-release.md#notes). Scope the maintainer-provisioned organization token to the approved analysis path. Keep it out of setup, chat, logs and hooks.
- Before the pilots, the maintainer records the disposition of the legacy Commons and PolymorphicSerializations projects. A legacy key alone confers no approval. Do not clear keys or delete projects during rollout.
- Use the maintainer-approved project identity for initial qualification. After delivery, only the Docs maintainer sets or confirms `sonarKey`. The registry is the sole source for published keys. Compare the delivered identity and live result against it before admitting `alert_status` or `coverage` badges.
- Decision: 2026-12-25 — The owner approved the requirements and verification for one CiCd story after the Builds handoff. A completed analysis with a failing quality gate reports the failure without blocking Level 1. A scanner error supplies no qualifying result.
- Medium risk because a shared configuration error can interrupt every managed build.
