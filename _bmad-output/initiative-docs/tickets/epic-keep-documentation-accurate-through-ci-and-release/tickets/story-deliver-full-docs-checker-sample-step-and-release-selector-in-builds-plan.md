---
title: 'Deliver full docs checker, sample step, and release selector in Builds'
type: feature
ticket: 6
created: '2026-12-20'
status: built
baseline_revision: 'ee4044af845a4cb8cfb6b44f30dc094c501bfcee'
route: full
route_source: auto
risk: medium
interactive: true
review: medium
review_source: default
lenses_ran: [Builds, Docs]
review_loop_iteration: 1
context:
  - _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - _bmad-output/initiative-docs/launch-ledger.md
  - docs/documentation-standard.md
  - docs/development.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R1, R2, R3, R5, R9, R11, R12, R13, R14, R20, NFR-5, NFR-7

**Problem:** The pilot checks three rules. Library tests can pass with unusable packaged examples.

**Approach:** Qualify the checkout checker, native sample step and existing patch selector together. Apply every case in the [approved story](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#verification).

## Boundaries & Constraints

**Always:** R1, R2, R3, R5, R9, R11, R12, R13, R14, R20 per the matrix. NFR-5 single catalog, NFR-7 hosted timings. Use offline Python 3.12+ stdlib for checkout checks. Keep audits and guard intact.

**Never:** Read Docs from module CI, edit dependency trees, remove pilot hooks or grant publication credit. Leave managed rollout to 2.7, agent rules to 2.8 and EventStore timing to 3.11.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R9, R11, R20 | Prepare | Guard passed | When enabled, Builds shall reproduce local findings before restore across module, hub and org profiles | Include no-solution runs. Absent/off skips content |
| R1, R9, NFR-5 | Pages | Catalog fixtures | Builds shall check every applicable local rule against the story’s page set | Flag unsafe NuGet Markdown. Reject unknown IDs in Docs audit |
| R2, R9 | Planning | Visible matches | Builds shall report calibrated patterns including profile and community content | Other docs and new or widened checks stay advisory |
| R13 | Links | Paths and anchors | Builds shall resolve self-links offline with equivalent main spellings | Flag escapes, missing targets and other refs |
| R12, R14 | Diagnostics | Committed configuration | Builds shall emit complete five-field JSONL with a bounded summary below 256 KiB | Count only reasoned exact file and verified action/gitlink SHA exceptions. Reject badge suppression |
| R9 | Modes | Warn or fail | Builds shall block only unsuppressed checked-page fail findings in fail mode | Keep configuration errors visible |
| R5 | Stage 3 | Enabled | Builds shall run samples once between successful units and the hook | Skip absent/false. Reject malformed input |
| R1, R5 | Archives | Stage-2 Release outputs | Builds shall pack fresh unique versions without rebuild or restore | Fail missing, ambiguous or stale selected READMEs |
| R5 | Examples | Root and package Usage | Builds shall execute consecutive C# blocks against one following text result | Reject malformed prompts, missing required samples, output differences and timeouts even in warn |
| R5 | Consumer | .NET 11 SDK and `net11.0` only, implicit or explicit | Builds shall isolate every cache and restore using amended AD-9 source mapping, including missing .NET 11 targeting packs | Reject other targets and SDK majors. Verify assets before build. Reject missing or substituted direct and transitive IDs |
| R3 | Selector | Frozen history | Builds shall select a module patch for exact docs(readme) alone | Preserve higher increments and Builds exclusions |
| R11, R20, NFR-7 | Adoption | Released tag | Docs shall align both pins with the qualified SHA | Require matching local and hosted evidence including timing |

</frozen-after-approval>

## Code Map

Standalone `../builds` starts at `651ce6b45ea853d3d03bb09c785396b861e60b2d`. Paths below use that root except Docs tasks. Reuse `ci_pipeline.check_documentation`, `release_build.discover_projects`, `require_expected_packages` and `product_validation.restored_candidates`. Share Markdown parsing between Builds checks using Docs fixtures for parity.

## Tasks & Acceptance

**Execution:**
- [x] `schemas/hexalith.ci.v1.json`, `Github/lib/ci_config.py`, `Github/lib/tests/fixtures/contract.json` — validate optional docsSuppressions and readmeSamples with legacy docs modes.
- [x] `Github/lib/{docs_check,docs_markdown,ci_pipeline,local_check}.py` — connect profiles, rules, links, verified suppressions and summaries to CLI and prepare. Use committed `.github/hexalith-docs.json` for own CI.
- [x] `Github/lib/readme_samples.py`, `Github/ci-unit-tests/action.yml`, `.github/workflows/ci.yml` — gate native execution using validated unit outputs. Reuse one executor locally. Keep consumer mapping separate from signed product validation.
- [x] `Samples/Hexalith.Sample/README.md` — exercise Calculator.Add. Enable samples in both `.github/hexalith-ci.json` and its guarded copy under `expected-source/rendered/Hexalith.Sample/` within the sample.
- [x] `Github/lib/tests/test_{docs_check,ci_config,ci_pipeline,ci_environment,local_check,readme_samples,release_version}.py` — exercise matrix behaviors, retaining selector regressions. Document configuration in `Tools/ci/README.md`.
- [x] Docs `scripts/registry_sources.py` and `scripts/tests/test_registry_sources.py` — audit all pinned checker helpers against the 16 rules.
- [x] Record CiCd admission of the native sample step and its managed configuration under AD-12 on 24 December 2026.
- [ ] Qualify the .NET 11-only Builds revision, including hosted execution, and record the maintainer release tag and SHA. Confirm managed inputs with Builds before rendering in Story 2.7.
- [ ] Advance Docs `.github/workflows/documentation.yml` and the direct Builds gitlink together to that SHA. Reconcile inventories in `_bmad-output/initiative-docs/launch-ledger.md` in the same change.
- [ ] Compare both hosted Docs jobs to their respective local results on the same committed candidate. Record the SHA, timings, job URLs, findings, suppressions and exits.

**Acceptance Criteria:**
- R11 — If release or hosted parity evidence is missing, then the story shall remain open.

## Implementation Notes

### CiCd approval on 24 December 2026

The maintainer approved [the CiCd amendment](https://github.com/Hexalith/Hexalith.CiCd/blob/0ef140af89c9a5ee13e693cb4ba2dbbeca1038c2/docs/ad-12-native-readme-samples.md) in this session. The accepted local CiCd files are `docs/ad-12-native-readme-samples.md` (Git blob `649f0a0328dde68c08cab705195e1ebfb34c0a9b`), the architecture spine (`8ade24fef5f34126f07a82480f564fc69bcf942b`) and `pipeline-stages.md` (`a2ff906a94e5cb31a39fc546685acda01b93157f`). CiCd render parity passed. [Docs AD-9](../../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md#ad-9--readme-samples-run-as-one-builds-step) records the approved order. Story 2.7 owns explicit rendering and pilot transition.

**Release gate remains open.** [v6.23.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.2) resolves to `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`. Its [hosted sample](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843951) and [checker](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843960) predate the restriction. The latest release and Builds main `67280ec94447d7151e5686904ad478e344bbcb2f` share executor blob `a7f02a3e49750f8ef9eebc7266ef1442d4db17a0`. Neither contains the local change below. Require fresh qualification on the frozen candidate under the [release sequence](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#release-sequence-and-evidence).

**Docs baseline only.** At `04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d`, the workflow retains `acefd8f54695ad722e0a339881a90906c9dc173d` and the gitlink retains `94e0d13a358b8e945fd20245eb46043a36fbde36`. History is complete and 19 direct checkouts match. The paired check and gitlink checker exited zero with no findings. The source preview passed with 19 of 21 inventories confirmed. The additional `--check-sources --check-catalog` check exited 1 because four inputs differ from HEAD and inventories await owner confirmation. Keep Docs and AI.Tools pending. At adoption, return Builds to pending with two proposed packages if unchanged and unconfirmed, leaving 18 of 21 confirmed. Preserve `warn`, `hub` and empty suppressions. Hosted parity on the new pin is NOT VERIFIED.

### Builds qualification preflight on 24 December 2026

**Local branch blocker.** On `f2360dd6aaacbbf44992959ffa2e07d155125d9f`, the package-family command under Verification passed four of five tests. `test_all_audited_family_owners_preserve_catalog_bytes` rejects the two conditional declarations for `Hexalith.Works.Contracts` in `Props/Directory.Packages.props` lines 457–458. The unmodified baseline reproduces the failure. No catalog, audit or version changed in this review.

**Isolated upstream replay.** Under `run-with-temp`, apply only the four README changes from the local Builds diff to `67280ec94447d7151e5686904ad478e344bbcb2f`. The diff SHA-256 was `483ee19822ada4abb75cfcf147fe47c165cc8efc59f78cd39f4b2bb15e11d541`. The resulting pipeline blob was `06071ebe54c55c4056f5995a55024970a86c7a63`. The executor matched the local blob below. All five package-family tests, 16 sample tests and three focused handoff, hook and local checks passed. The CLI rejected `net10.0`. The native fixture passed two unit tests and printed `42` from README line 19 on `net11.0` using `Hexalith.Sample/0.0.0-sample.v0a01e9b82ac62a57e96275e4`. Archive SHA-256 `63c8261a12cdcc9b7bd9998823fa392f1c6003b338a18f84dcf2d14a8ef5b147`. Replay log SHA-256 `5ae5833841f4d3f373b0054be2e2ae99ee4095d8283a95e2a2e8ba194450360e`. Repeat full qualification on the actual release revision.

### Review

The independent medium review found no issues in the approval and resume changes. It checked the CiCd decision, spine, stage order and renderer against the Builds composite, configuration, executor and Docs caller. Release and hosted parity remain unverified.

### .NET 11 alignment on 24 December 2026

The current target is `net11.0` only. The 20 December results below describe earlier revisions. The published v6.23.2 predates this restriction and cannot satisfy the new requirement. A new qualified release and both hosted Docs jobs remain outstanding.

| Local verification | Result |
| --- | --- |
| Builds worktree based on `f2360dd6aaacbbf44992959ffa2e07d155125d9f` | Pipeline blob `910010b39af07ea6da8b6f6ca99a8992a04668c2` and executor blob `454cc0644ecf8056957264173b472e559e5d9c81`. All 16 sample tests passed. The native sample passed two unit tests, packed `Hexalith.Sample/0.0.0-sample.v89b29116014aa9cccb287ad8` from the root README and printed `42` at line 19 on `net11.0`. Archive SHA-256 `f1386379888b6b280ecbd46a369b694b3ae3a51b3483496f1e659a9dbf42ed64`. |
| Controlled feeds on SDK 11.0.101 | Both runs printed `42` with local A and B at `0.0.0-sample.v430965e74bf9b69d`, upstream C and unused local D. The second restore fetched `Microsoft.NETCore.App.Ref` 11.0.1 from the explicit upstream. With originals upstream and cached, missing A or B failed NU1101, higher-only A failed NU1102 and B/1.0.0 failed assets validation. All four stopped before build. Log SHA-256 `d0fbd5c999039d042f92b1712a3081c02a13e6f7d236e2beaf706af9a7e63667`. |
| Docs worktree based on `04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d` | Verifier blob `21206d9cedf6740dd698b558b9545651849cefd5`. All 175 tests passed on Python 3.12. The source preview validated 21 repositories with two inventories pending. The committed paired check had zero findings. The real CLI passed both default packing and explicit `net11.0` local-feed execution without the installed reference pack on the second run. Both Docs and Builds rejected `--tfm net10.0`. |

**Local pipeline rerun passed.** The focused unit handoff, hook blocking and local executor checks passed. The wider `test_ci_pipeline.py` run passed 73 of 74 tests. In `test_timeout_clamps_to_remaining_job_budget_and_fails_closed_when_exhausted`, the job budget expired before the test process started. The same assertion failed on the unchanged Builds baseline and the edited copy. A Python 3.12 rerun of `run-with-temp python3 -B -m unittest discover -s Github/lib/tests -p test_ci_pipeline.py` passed all 74 tests in 186.346 seconds (log SHA-256 `dc0ccf6d9a85636bcb1ecfb4e189937186d8d2ff4552d316bb28163610c53e43`). No timeout or assertion changed.

**Reproduce the missing-pack case.** Under `run-with-temp`, copy only SDK 11.0.101, host, runtime 11.0.1 and the matching packs into a private .NET root. Point `DOTNET_ROOT` and the front of `PATH` at that copy. Keep the matching `Microsoft.NETCore.App.Ref.11.0.1.nupkg` on the explicit upstream. Prepare the publisher and first consumer normally. Copy only `packs/Microsoft.NETCore.App.Ref/11.0.1/data` to the same relative path under a separate temporary directory. Set `PrunePackageTargetingPackRoots` to that directory’s `packs` folder. Move the reference pack out of the private SDK before the second consumer restore. Retain the runtime, keep pruning enabled and use a fresh package cache. Without the pruning metadata the SDK stops at NETSDK1226 before source mapping runs. Verify the restored pack version and upstream path in the consumer’s package metadata.

### Release check on 20 December 2026

The [Builds candidate](https://github.com/Hexalith/Hexalith.Builds/commit/eb67ea70bbd960e6efe1918c8f8783edaeabaedd) includes the implementation and the fixture correction. In standalone Builds, `git tag --contains 308e835476878cd2b54ffd24c757eaeac82f6aeb --list 'v*'` returned no releases. The [CiCd stage order](https://github.com/Hexalith/Hexalith.CiCd/blob/e0c404d885e6788ecc59f3fbac5b3c935abf7c38/_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#ad-12--ci-job-shape) still lacks the native README sample step. The user confirmed that the story stays open. The workflow retains `acefd8f54695ad722e0a339881a90906c9dc173d` and the gitlink retains `94e0d13a358b8e945fd20245eb46043a36fbde36`. Change both together after qualification.

The [source audit](../../../../../docs/development.md#validate-registry-sources) found no undefined rules in the 41 pinned or 44 candidate Builds runtime files. The regression test covers nested Python helpers, excluded test fixtures and preview edits that disagree with the pin. The [catalog](../../../../../docs/documentation-standard.md#author-and-review-a-page) assigns the checks as follows.

| Rules | Coverage |
| --- | --- |
| D-README, D-LENGTH, D-LOCATION, D-COMMUNITY, D-PREREQUISITES | Builds checks local files and page structure. Maintainers review placement, rights and clean setup. |
| D-IDENTITY, D-PACKAGE, D-QUICKSTART, D-PROMPT, D-PLANNING, D-ENFORCEMENT | Builds checks source, configuration and packaged samples. Docs compares pinned sources with the registry and records calibration. |
| D-RENDER, D-BADGE, D-LINK | Builds checks local targets and source formatting. Docs checks pinned cross-repository links and schedules live checks. Reviewers verify rendering on GitHub and NuGet. |
| D-EVIDENCE, D-PUBLIC | Maintainers evaluate trial records and authorize publication separately. |

### Candidate verification on 20 December 2026

At `eb67ea70bbd960e6efe1918c8f8783edaeabaedd`, the native sample passed two unit tests and printed `42` from README line 19 with `Hexalith.Sample` version `0.0.0-sample.v66ce4710a3bcff6eba9f987c` (archive SHA-256 `985989c81f69b893e75993b8c69bebf1d8b6cbbd244db7dbfb476c598d0d5ae8`). The SDK 11 and .NET 10 consumers both printed `42`. The two missing and two higher-only local package cases stopped before build. The locked selector tests passed for the exact README patch, non-releasing scopes, higher increments and Builds exclusions.

The five package-family tests and all 934 Builds library tests passed. Two checks still require an authenticated online policy audit.

| Standalone Builds command | Result |
| --- | --- |
| `run-with-temp uv run --no-cache --locked --script --python 3.12 Tools/ci/run_python_tests.py` | 18 of 19 groups passed. The sole failure in `Tools/ci/tests` was `test_real_zizmor_enforces_committed_third_party_pinning_policy_online` with `Real online policy tests require a read-only GitHub token`. |
| `run-with-temp bash -ec 'python3 Tools/ci/lint_workflows.py --cache "$TMPDIR/tools"'` | `Workflow quality check failed: Online zizmor audits require GH_TOKEN, GITHUB_TOKEN or ZIZMOR_GITHUB_TOKEN` |

Docs passed 169 tests and the source audit of 21 repositories with one pending inventory. Both paired checks and the pinned pilot returned zero findings. The candidate hub check took 0.022 seconds locally and reported the missing MIT license. Confirm rights before adding it. The separate agent audit matched the committed baseline with four fail-level findings and one advisory. The [visibility approvals](../../../launch-ledger.md#continued-visibility-on-20-december-2026) cover only the earlier Docs revision.

### Earlier implementation verification on 20 December 2026

During verification a separate Git operation committed the 22 Builds files at `308e835476878cd2b54ffd24c757eaeac82f6aeb`. The committed files match the reviewed diff. The Docs audit and this plan remain working changes. The [release sequence](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#release-sequence-and-evidence) remains open.

| Matrix rows | Evidence | Result |
| --- | --- | --- |
| Prepare, pages, planning, links, diagnostics, modes | `test_docs_check`, `test_ci_config` and `test_local_check` | Same committed fixture through pre-push, prepare and CLI produced identical JSONL, one suppression and failure before restore. The summary test retained all 4,000 planning findings on stdout. |
| Stage 3 | `test_ci_environment`, `test_ci_pipeline` and `test_local_check` | The workflow harness ran the step once after successful units, skipped it after unit failure and blocked the hook on sample failure. The harness controlled the executor. The actual SDK run below exercised it separately. |
| Archives, examples | `test_readme_samples` and the real sample solution | Release build and two unit tests passed. The root README at line 19 produced `42` against `Hexalith.Sample` version `0.0.0-sample.v9d839f5176621e83dc72c8f2`. Archive SHA-256 was `bca1101bdbb6d19fa6fcd9870212bf8835a4df112a8cc4753fcceceb46b73de8`. |
| Consumer | SDK 11.0.101, unique version `0.0.0-sample.v9ab2f8fb65f9b931`, two controlled feeds and prewarmed ambient cache | Both frameworks printed `42`. Metadata showed local A and B, external C and upstream 10.0.16 targeting packs. D stayed unused. Missing A and B failed with NU1101. Higher-only A failed with NU1102. Higher-only B restored 1.0.0 and failed assets validation. All four stopped before build. |
| Selector | `test_release_version` with the locked analyzer | The existing exact README rule selected 2.3.5 from 2.3.4. Other documentation scopes, product precedence and Builds exclusions passed. |
| Adoption and hosted timing | Pending CiCd admission, qualified Builds release and coordinated Docs adoption | Require hosted sample execution, matching workflow and gitlink pins and both Docs job URLs at the accepted revision. Keep both visibility decisions separate under the [launch ledger](../../../launch-ledger.md#continued-visibility-review-on-19-december-2026). |

The initial clean Builds copy used the planned baseline and only the story changes. All 77 focused tests and five package-family tests passed. Workflow lint found zero new findings. Ten Docs parser and sample fixtures passed when replayed with the Builds helpers. The six planning patterns matched calibration. A separate preview found no unknown rule IDs across 44 runtime files.

On the exact Builds implementation commit the locked Python suite passed **19 of 19 groups**. The first run encountered host resource limits, a stale YAML parser and missing policy tools. A second run on the original baseline plus the story changes failed two Git fixture checks. Both passed separately and in the full rerun. Use a single `run-with-temp` workspace for setup and testing so the installed tools survive through the tests. The successful run used Node 26.13.1, `npm ci --ignore-scripts`, `npm audit signatures` (311 verified), `python3 Tools/ci/lint_workflows.py --install-only`, two .NET processors, authenticated online workflow checks, uv 0.13.10 and Python 3.12.13.

The locally observed tracking revision `3fce9e6f485dd58c6e91db00773b990796ea6ab5` changes only the parity test to pass the fixture workspace explicitly. That test passed separately with `GITHUB_WORKSPACE` pointing to the outer Builds checkout. Requalify the release revision in hosted CI. The locally available v6.22.4 at `27a6f6b1123fdc961388b149a0145ffa406a9f97` predates the implementation.

All 169 Docs tests passed. The source audit validated 21 rows with one pending inventory. The paired and pinned pilot checks returned zero findings. The candidate hub check took 0.056 seconds locally and reported one advisory about the missing MIT license. The Docs maintainer must confirm rights before supplying a license.

To reproduce the sample in a disposable copy of the Builds candidate, use `python3 -I Github/lib/ci_pipeline.py --phase all --repository Hexalith/Hexalith.Builds --module-root Samples/Hexalith.Sample --expected-source Samples/Hexalith.Sample/expected-source` under `run-with-temp`.

## Plan Change Log

24 December 2026 — The maintainer requested .NET 11 only. Replace alternate-framework execution with an isolated missing-pack test on .NET 11. The earlier evidence remains historical. This changes the framework requirement only. The maintainer subsequently approved CiCd AD-12. Hosted qualification of a new Builds release remains outstanding.

20 December 2026 — Added the warning-mode own-CI file, composite behavior test and module release-manifest comparison to the implementation tasks. An omitted local project must fail before wildcard resolution. No approved intent changed.

## Review Triage Log

## Verification

- Builds — `run-with-temp uv run --no-cache --locked --script --python 3.12 Tools/ci/run_python_tests.py`, `run-with-temp python3 -m unittest discover -s Tools/ci -p test_update_package_family.py` and `run-with-temp bash -ec 'python3 Tools/ci/lint_workflows.py --cache "$TMPDIR/tools"'` must pass.
- Exercise SDK 11 with default and explicit `--tfm net11.0` in a disposable SDK copy under `run-with-temp`. Remove only the copy’s matching reference pack for the second run. Compare archive, assets, sources and stdout. Reject other frameworks and SDK majors. Repeat all four controlled feed failures.
- Follow the story’s release sequence and Docs commands. Require both hosted jobs and the Builds sample run at their recorded revisions.

## Verification & AC Proof

### Publication on 25 December 2026

[Builds release 51684768046](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046) succeeded on attempt 1. The [publisher](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046/job/159804729659) published [immutable v6.23.3](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.3) at 00:51:41 UTC. No second dispatch occurred. The [outcome archive](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046/artifacts/17812468806) matched SHA-256 `1243200c2c5fa68e7e354638d86208aaa57940661122e98fea3c58f7646335ad` and reported `published`, release ID `496766854` and previous tag `v6.23.2`.

The outcome, GitHub ref, fetched `refs/tags/v6.23.3^{commit}`, Docs workflow and direct gitlink all resolve to `d9c91e14376677edf7483a9b085b383963930d4f`. The [release tree](https://github.com/Hexalith/Hexalith.Builds/tree/d9c91e14376677edf7483a9b085b383963930d4f) is `b993e8d7c462b1980c50d3a55109a095046c4f95`, identical to qualified branch commit `1c9b81e128501165f184695520777c8a1a2ac8ba`. Its checker blob is `8d50ce77c4604ab457345de456001b36c86c4dbd`, sample executor `6a97b7c99d0b3d6926baa8e5cddb74ba4d785735` and selector `81986f0829e7e8a31b2dddbdbd7c988331aa3613`.

The [HTTPS receipt](https://github.com/Hexalith/Hexalith.Builds/releases/download/v6.23.3/hexalith-package-publication.v1.json) returned 200 and passed the Builds schema check. Its SHA-256 `e3721241b92e83f1b2f76296b43f148d26d699435ba1d87306442ff7350c2bd0` matched GitHub asset `937652236`. The receipt binds [artifact 17810939332](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046/artifacts/17810939332), SHA-256 `74fa984ce353d114b1287fff2f608e0f3826e3fa9dd60a46f3533b4b4611f3c0`, to the same SHA, run and two IDs, `Hexalith.Builds.Evidence.Cli` and `Hexalith.Builds.Module.Cli`.

### Qualification

[Builds main CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519) passed nine jobs. Two recovery jobs skipped. The [3.12 suite](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758891849) passed all 19 groups. A fresh local replay at the released commit passed 16 checker tests, 17 sample tests and three selector tests. Log SHA-256 `14c408a143ac6b82bc5b1dfdb6722167cb154270e2d71563aea84181e9ac33da`.

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R1 | Builds `docs_check.py:370`, `readme_samples.py:303` | `test_docs_check`, `test_readme_samples` | Detected source violations and rejected missing, ambiguous or stale archive READMEs. |
| R2 | Builds `docs_check.py:404` | Profile, visible-pattern and promotion fixtures | Checked and unlinked pages produced the expected levels. |
| R3 | Builds `release_version.py:29` | Locked plugin tests against frozen histories | Exact module `docs(readme)` selected 2.3.5 from 2.3.4. Other docs selected none. Feature and breaking precedence held. Builds excluded docs, test and style. |
| R5 | Builds `ci_pipeline.py:961`, `readme_samples.py:405` | [Hosted sample](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758891972) and local sample tests | One stage-3 invocation printed `42` from README line 19 on `net11.0` in 13.6 s. Version `0.0.0-sample.v6dcd8b87334a4c1d25968672`, archive SHA-256 `f1983e0b15c7c2b0f081d134b803f657ad2d94beeae31d4d55a2e4757339e20b`. |
| R9 | Builds `ci_pipeline.py:461` | Prepare, mode and checked-page fixtures | README-only preparation ran. Off skipped, warn returned zero and a qualifying fail stopped preparation. |
| R11 | [Docs workflow](../../../../../.github/workflows/documentation.yml#L38-L49) | Fetch tag, resolve gitlink and inspect committed caller settings | Both pins and tag matched. Caller blob `b9bf69b8fe94e37d208700972cac90408c5f5c62` retained warn, hub and no exceptions. See hosted comparison below. |
| R12 | Builds `docs_check.py:430` | Complete stdout and bounded summary test | Five-field findings remained available past the summary limit. Both Docs summaries stayed below 256 KiB. |
| R13 | Builds `docs_check.py:135` | Resolver fixtures | Both main spellings resolved. Invalid refs, paths, escapes and fragments produced `D-LINK`. |
| R14 | Builds `docs_check.py:469` | Committed configuration and exact pin fixtures | Invalid exceptions stayed visible. Only reasoned exact planning pins counted. |
| R20 | Builds `docs_check.py:469`, [paired step](../../../../../.github/workflows/documentation.yml#L23-L24) | Compare standalone Builds run with [hosted prepare](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758892039) | All 386 JSON lines matched, SHA-256 `dd4187d07ce491cc92af68ec8cff141c9e4191d4f05ee41fd81781ec2800bbd6`. Warn exited 0 with one fail-level finding, 385 reports and no suppressions. See Docs comparison below. |
| NFR-5 | [Source audit](../../../../../scripts/registry_sources.py#L367-L394) | [Helper regression](../../../../../scripts/tests/test_registry_sources.py#L470-L484) and full source audit | The baseline missed an unknown helper rule. The new check rejected it, excluded test fixtures and matched all 44 runtime files against the 16-rule catalog. |
| NFR-7 | Builds `docs_check.py:524` | Hosted prepare timing and standalone replay | Builds took 0.250 s hosted and 0.294 s locally. Story 3.11 owns EventStore timing. |

The approved 24 December R5 amendment requires .NET 11 only. The older alternate-target example in the base ticket predates this decision. The prior identical-tree SDK 11.0.101 qualification used both default and explicit `net11.0`, including a missing reference pack. Local A and B, upstream C and the upstream targeting pack resolved. Missing and higher-only A and B stopped before build. Matrix log SHA-256 `ada90063c8b4c9d4a31b5e7a8d20232e897554dd379c2d4109a3be23825f42f3`. [CiCd AD-12](https://github.com/Hexalith/Hexalith.CiCd/blob/0ef140af89c9a5ee13e693cb4ba2dbbeca1038c2/docs/ad-12-native-readme-samples.md) admits the native step.

### Docs candidate

Commit `e5e1e1856ca3a766af12c6d725f7f6274fa90af9`, tree `782f2ffb622988a5d5d85fa924249529860898be`, directly follows `ee4044af845a4cb8cfb6b44f30dc094c501bfcee`. Only Builds changed among 19 gitlinks. BmadSkills remained `c0b2171aa205ba2743413a7e61732a16762d4b8b`. The workflow blob is `2a3560d26ea2c2ef7073d08822c52e51282f6d6d`. The adoption commit excludes unpublished local work.

The [story verification commands](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#release-sequence-and-evidence) passed using Python 3.12.13 and full history. All 169 tests passed, log SHA-256 `87fd5e58e56da8887c6b2657f2cc069dc9e1b5f312a68e45a90a8415406f0015`. Source validation covered 21 repositories. A clean shallow clone without submodules reproduced both job commands and passed all 169 tests. The forecast had no preview inputs. The [ledger](../../../launch-ledger.md) shows 19 confirmed inventories. Docs remains pending with zero proposed IDs and Builds with two. Earlier confirmations apply to their earlier SHAs only. The separate `--check-sources --check-catalog` gate exited 1 solely for missing current owner confirmations. No migration or republish credit was granted.

### Hosted comparison

[Docs PR #6](https://github.com/Hexalith/Hexalith.Docs/pull/6) contains only adoption commit `e5e1e1856ca3a766af12c6d725f7f6274fa90af9`. [Documentation run 51710227013](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51710227013) passed on attempt 1 on 25 December 2026. Both jobs checked out the PR test merge `60bcf5ac85387ceeb927eb82418b556cfbbe5019`. Git verified both parents and the identical candidate tree `782f2ffb622988a5d5d85fa924249529860898be`. The checker job also checked out Builds `d9c91e14376677edf7483a9b085b383963930d4f`.

A second local replay used the exact PR test merge with depth one, no submodules and a separate pinned Builds checkout. The registry output matched this shallow replay, including the notice about unavailable Docs approval history. The paired stdout and standalone JSONL each matched both local checkouts byte for byte. The checker totals and suppression counts agreed separately from the elapsed times.

| Job | Local command on the candidate | Local result | Hosted result |
| --- | --- | --- | --- |
| [Documentation registry](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51710227013/job/159852377672) | `python3 scripts/docs_paired_check.py --repo Hexalith.Docs --committed --mode config` | Exit 0, zero findings, zero suppressed. Stdout SHA-256 `489aaf7b076603c0441d130c3528558f765076ef6f4389ef3942fe9769322f6d`. | Exit 0, zero findings, zero suppressed. The paired step took 0.150 s from command to summary. The registry validated 21 entries with two inventories pending. All 169 tests passed in 2.977 s. |
| [Documentation check](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51710227013/job/159852377881) | `python3 references/Hexalith.Builds/Github/lib/docs_check.py --root . --mode warn --repository Hexalith/Hexalith.Docs` | Exit 0 in 0.051 s on the candidate and 0.024 s on the PR test merge. JSONL SHA-256 `c36c5dca1e3b789531836068b2326d515b76a7b69cc15a0658fc76bc4dff6e01`. | Exit 0 in 0.019 s. The hub profile reported the same single `D-COMMUNITY` advisory at `LICENSE:1`, zero fail and zero suppressed. Confirm rights before adding a local MIT license. |

The hosted registry and checker logs have SHA-256 `fbfb06dc23333492b32b4568072301ac0bbfc80ae8d3d36809563b60d5308897` and `b585677eaa9173a647c2ebc1bd7e415faa3aef5d0decb84b9fcb08fbd66f57c3`, respectively. The shallow replay passed all 169 tests, log SHA-256 `b2914326757cd31af885426ac26b971a9ddd066455bc0c3a0337b8dd7c96d50a`.

**R11 and R20 passed.** The released checker, matching pins and both local-to-hosted comparisons satisfy the adoption criteria. Story 2.6 is ready for review. PR #6 remains open. Story 2.7 owns managed delivery, including the separate Sonar decision. Neither pilot hook changed.

**Visibility checks.** Engineering verified both controls on 22 of 22 targets and refreshed all 21 public tips at 00:34 and 00:54 UTC on 25 December. The private comparison records have SHA-256 `7f97d672034ad3aecc2147c384746ac2631962a196fcdf8f5bba2da2ba27a44c` and `c4fa52be30cad7cca5767a2dcec7153b662687b805bb2db92fadb813bce2aa89`. The separate candidate comparison has SHA-256 `6dcd6ca4c48704bffae3a9b89a02f657187022ec4a8d042eefec4a1187dd452f`. At 02:33 UTC engineering reconciled four external branch advances and rechecked both controls on all 22 targets and all 21 public tips. The candidate and its inputs stayed fixed. The supplemental comparison has SHA-256 `c9ebf846a59c92baf15e9f88274f4a238372b93e6a062fab9ca82877ae46509a`. The private authorization record for the exact public PR candidate has SHA-256 `5f1907e11ce3b83975a81975a89c5951175a3a43e1cf17c3f1ffe19819c42783`. Later evidence commits remain local.

### Release check on 25 December 2026

**The maintainer lifted both holds. Story 2.6 remains blocked on publication.** [Builds main](https://github.com/Hexalith/Hexalith.Builds/commit/d9c91e14376677edf7483a9b085b383963930d4f) is `d9c91e14376677edf7483a9b085b383963930d4f`. At the initial check [v6.23.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.2) was seven commits behind. All 288 remote tags matched local refs and `git tag --contains d9c91e14` returned none.

**Release in progress.** [Builds release 51684768046](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046) started separately on this merge. At 00:59 CET, release identity, C# CodeQL and version calculation had passed. [Python CodeQL](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046/job/159768777367) and the [audited build](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046/job/159779871738) were queued. The local resolver selected create mode and the locked analyzer predicted `v6.23.3`. Follow this run without dispatching a second release. Require a published stable tag and verify its resolved SHA and release outcome before [Docs adoption](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#release-sequence-and-evidence). If the publisher reports `ready`, wait for CiCd to finalize the draft.

| ID | Implementation | Check | Observed result |
| --- | --- | --- | --- |
| R3, R5 | [Builds merge](https://github.com/Hexalith/Hexalith.Builds/commit/d9c91e14376677edf7483a9b085b383963930d4f) | [Main CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519) and focused local tests on that tree | Nine jobs passed and two recovery jobs skipped. Both Python jobs passed 19/19 groups. The [native sample](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758891972) printed `42` on `net11.0`. All three selector and 17 sample tests passed locally. |
| R20, NFR-7 | [Builds checker](https://github.com/Hexalith/Hexalith.Builds/blob/d9c91e14376677edf7483a9b085b383963930d4f/Github/lib/docs_check.py) | Compare standalone JSONL with [hosted prepare](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758892039) | Both exited 0 in warning mode. All 386 records matched byte for byte, with one fail-level finding, 385 reports and zero suppressions. The hosted check took 0.250 s. |
| NFR-5 | [Source audit](../../../../../scripts/registry_sources.py#L370-L398) | Check the candidate tree against the catalog and package list in Docs `2b08bd2d` | All 44 runtime files referenced only known rules from the 16-rule catalog. The two tool IDs matched. The hub preview reported one missing MIT license advisory. |
| R11, R20 | [Docs workflow](../../../../../.github/workflows/documentation.yml#L21-L49) and direct Builds gitlink | Run the story commands on the existing pins | Workflow `acefd8f5` and gitlink `94e0d13a` remain unchanged. All 176 tests passed. The source preview validated 21 entries with two inventories pending. The committed paired check and pilot both exited 0 with no findings. Released pin equality, inventory reconciliation and both hosted Docs comparisons are **NOT VERIFIED**. Story 2.7 waits for these results. |

### Isolated branch qualification on 24 December 2026

**The maintainer held release and Docs adoption during branch qualification.** The branch run below qualifies the tested source only. The maintainer release, matching Docs pins and both hosted Docs comparisons remain **NOT VERIFIED**. Keep R11 open. No release, inventory approval, rollout or change to a pilot hook occurred.

[Builds `fix/readme-samples-sdk-11`](https://github.com/Hexalith/Hexalith.Builds/commit/1c9b81e128501165f184695520777c8a1a2ac8ba) has commit `1c9b81e128501165f184695520777c8a1a2ac8ba`, tree `b993e8d7c462b1980c50d3a55109a095046c4f95` and parent `2fe3e652167a5ed5d216109890e4cd1c28614f85`. The branch contains four files. The pipeline blob is `910010b39af07ea6da8b6f6ca99a8992a04668c2`, the sample executor `6a97b7c99d0b3d6926baa8e5cddb74ba4d785735`, the checker `8d50ce77c4604ab457345de456001b36c86c4dbd` and the selector `81986f0829e7e8a31b2dddbdbd7c988331aa3613`. All five package-family tests passed on this base. The earlier conditional Works catalog failure applied to a different local revision.

Local Docs branch `fix/readme-sample-verification` has implementation commit `2b08bd2d82d50419ff69d723f32d2e415fe1b98a`, tree `6d46800c323be68dff57971968725cd141e6231d` and parent `04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d`. The [verifier](../../../../../scripts/verify_readme_samples.py#L291) blob is `8430dd9148ef234d0521598737411322cac4352d` and the [source audit](../../../../../scripts/registry_sources.py#L370) blob is `12a617da514f0a785b87b2ca173f2819866de53e`. With full history, 19 exact direct pins and BmadSkills `c0b2171aa205ba2743413a7e61732a16762d4b8b`, all 176 tests passed. `python3 scripts/validate_registry.py --check-sources` passed for 21 entries. Docs and AI.Tools inventories remain pending. The paired check and installed checker both exited 0 with no findings. The branch checker preview on Docs exited 0 with one advisory about a missing local MIT license. Confirm rights before adding one.

**Native sample.** The [hosted job](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313847) passed two unit and two Debug/source tests. The sample ran once before `after-unit-tests` and printed `42` from `README.md` line 19 on `net11.0`. It used `Hexalith.Sample/0.0.0-sample.v4b1adac1cf638f941df1338c` with archive SHA-256 `6e51c82344b84855ff32995b326814b2c4b1b134a90b12dcd558f6cf977ef4f2`. Local `--phase all` passed twice with the same output, first with the default and then with `--tfm net11.0`. Both `samples` and `all` rejected six other target spellings with exit 2. A shim that returned SDK 12 for `dotnet --version` reproduced publisher roll-forward with an SDK 11 declaration. Both verifiers now stop before packing. This simulation did not install SDK 12.

**Controlled feeds.** On SDK 11.0.101, each verifier passed six cases with disposable feeds. The default run used the installed targeting pack. The explicit target run used a private SDK copy missing that pack. NuGet metadata showed local A and B, upstream C and upstream `Microsoft.NETCore.App.Ref/11.0.1`. Both consumers printed `42`. Exact mappings included unused D. With originals upstream and cached, missing A or B raised NU1101, higher A raised NU1102 and higher B failed the assets check. All four stopped before build. The harness supplied synthetic packages and inspected the real restores. Separate CLI checks exercised real packaging, including Docs `--pack` and `--local-feed`. Matrix log SHA-256 values were `ada90063c8b4c9d4a31b5e7a8d20232e897554dd379c2d4109a3be23825f42f3` for Builds and `639741be9fbf71f2959d6462e51089d1ae1922ee19557f69f33daaad42e2563d` for Docs.

**[Hosted branch CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308) passed.** Nine jobs succeeded. Both conditional recovery jobs skipped. [Python 3.12.16](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313304) and [3.14.4](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313715) each passed 19/19 groups. [Workflow lint and public API](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313702) reported eight frozen findings, zero new findings and no removals from 3,057 entries. The [Builds .NET job](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313741) reported 3,693 passed, 16 skipped and zero failed across its three summaries. Its `readmeSamples` flag was false. The sample fixture enabled the step.

**Independent merge.** A separate `/pushall` operation merged this branch into [Builds main](https://github.com/Hexalith/Hexalith.Builds/commit/d9c91e14376677edf7483a9b085b383963930d4f) at `d9c91e14376677edf7483a9b085b383963930d4f`. The remote feature ref disappeared. The merge has the exact tested tree. Local CLI and prepare on the merge reproduced the branch JSONL. The [main sample](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758891972) ran once in 13.6 s and printed `42` at line 19 on `net11.0` using `Hexalith.Sample/0.0.0-sample.v6dcd8b87334a4c1d25968672`, archive SHA-256 `f1983e0b15c7c2b0f081d134b803f657ad2d94beeae31d4d55a2e4757339e20b`.

[Main CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519) passed on 25 December (Paris). Its [checker](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51681831519/job/159758892039) ran in 0.250 s and reproduced the local merge output byte for byte. The [.NET summaries on the parent](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51678169356/job/159746776134), branch and merge all reported 3,693 passes, 16 skips and zero failures.

**Local branch checks completed on 25 December (Paris).** On `1c9b81e128501165f184695520777c8a1a2ac8ba`, `run-with-temp uv run --no-cache --locked --script --python 3.12 Tools/ci/run_python_tests.py` exited 0 with 19/19 groups on Python 3.12.13. Log SHA-256 `3dfbe5261e9125df6cf2ba4e82fd0c1c41e41ddd60b27121c8c744a34e59a618`. A preliminary run inherited shell input in `test_pull_request_title_is_not_evaluated_as_shell_code`. With stdin isolated, all three commitlint tests and the full suite passed. Local signature verification covered 311 packages. Online workflow lint and public API checks matched the hosted results.

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R1 | [Rendering](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L370), [archives](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/readme_samples.py#L303) | `test_docs_check`, `test_readme_samples` | Matched advisory lines and rejected missing, ambiguous or stale selected README bytes, IDs and versions. |
| R2 | [Page selection](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L180), [visible text](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_markdown.py#L134) | `test_checked_page_scope_and_promotion`, `test_profiles_and_calibrated_visible_patterns` | Promoted matches blocked checked pages in fail mode. Unlinked docs remained advisory. |
| R3 | [Selector](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/release_version.py#L29) | `test_packaged_readme_scope_releases_only_modules`, `test_actual_builds_plugin_rules_exclude_exact_nonrelease_types` | Exact `docs(readme)` selected module 2.3.5 from v2.3.4. Plain docs, guides and a scope suffix selected none. Features won minor and breaking changes won major. Builds excluded docs, test and style. |
| R5 | [Pipeline](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/ci_pipeline.py#L961), [extractor](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/readme_samples.py#L112), [consumer](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/readme_samples.py#L428) | `test_ci_environment`, `test_ci_pipeline`, `test_local_check`, 17 sample tests, native and controlled runs above | Verified guard and handoff, skip and failure paths, fence and prompt handling, tool and obsolete exemptions, exact restore sources, SDK checks, stdout diff and timeout. Hosted stage 3 ran the example once. |
| R9 | [Prepare](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/ci_pipeline.py#L461), [modes](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L469) | `test_docs_check`, `test_documentation_settings_are_strict_and_optional` | README-only prepare ran. Absent and off skipped content, warn exited 0 and a fail-level defect blocked fail mode. |
| R11 | [Committed settings](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L451), [Docs caller](../../../../../.github/workflows/documentation.yml#L21-L49) | Profile tests and committed pin inspection | Module, hub and org fixtures passed. Docs retained workflow SHA `acefd8f54695ad722e0a339881a90906c9dc173d`, gitlink `94e0d13a358b8e945fd20245eb46043a36fbde36`, warn, hub and no exceptions. Released pin equality **NOT VERIFIED**. |
| R12 | [Summary](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L430), [JSONL](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L495) | `test_summary_is_byte_bounded_and_stdout_is_complete`, local CLI and prepare | All 386 records had five fields. Summaries matched at 104,691 bytes. Overflow fixture kept stdout complete and summary under 256 KiB. |
| R13 | [Resolver](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L135) | `test_rejects_bad_self_refs_escapes_missing_paths_and_bad_fragments` | Both main spellings resolved. Other refs, escapes, missing paths and broken fragments emitted `D-LINK`. |
| R14 | [Pins](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L220), [suppression](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L502) | `test_only_exact_verified_pins_in_authorized_settings_suppress`, `test_committed_own_ci_settings_and_gitlink_are_authoritative` | Only reasoned exact file and verified pin matches counted. Invalid exceptions stayed visible. |
| R20 | [Local checker](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/local_check.py#L171), [standalone CLI](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L530) | `test_local_check`, local prepare and standalone CLI, [hosted Builds check](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313741) | All three Builds outputs matched byte for byte, SHA-256 `dd4187d07ce491cc92af68ec8cff141c9e4191d4f05ee41fd81781ec2800bbd6`. Warn exited 0 with one fail-level `D-LENGTH` at README line 151, 385 reports and zero suppressed. Released Docs parity **NOT VERIFIED**. |
| NFR-5 | [Catalog audit](../../../../../scripts/registry_sources.py#L346-L398) | `test_registry_sources`, committed rule checks | Verified 16 catalog IDs against 41 pinned and 44 candidate runtime files. Rejected unknown helper IDs and excluded test fixtures. |
| NFR-7 | [Elapsed time](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/docs_check.py#L523), [hosted step](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51679834308/job/159752313741) | Compare step output and timestamps | Hosted checker 0.151 s. Sample took 13.9 s. Story 3.11 owns the EventStore comparison. |

### Restore clarification and release review on 24 December 2026

**CiCd approval.** The maintainer approved the restore clarification in `Hexalith.CiCd/docs/decisions/ad-12-readme-samples-review.md` (proposal blob `1ff2f348a6eac5d8461dbc00b8aec3dda2788e77`, accepted record `d863e3ce46b6444c4e31eb13165b688fc59247cd`). The earlier [approval](#cicd-approval-on-24-december-2026) identifies the spine before this clarification. The updated spine blob is `d1689ef96be8a18d05ebac9359957ffc3b0e9a10`. Only generated README consumers may use `local-sample-feed` without the shared trusted-signer requirement. Publisher, signed product validation and release controls stay in force.

| ID | Implementation | Check | Observed result |
| --- | --- | --- | --- |
| R1, R5 | [Unit composite](https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/ci-unit-tests/action.yml#L42-L50) | [Hosted sample](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843951) and clean tag replay | Units and hosted Debug/source passed before one sample invocation. README line 19 printed `42` on `net11.0` with `Hexalith.Sample/0.0.0-sample.v29023b4b37100d619c56aa64`. Environment setup and hooks followed. Local replay printed `42`. |
| R2, R9, R12, R13, R14, R20, NFR-7 | [Released checker](https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/docs_check.py#L469-L536) | [Hosted warning check](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843960) and standalone replay | 0.193 s hosted. All 386 JSONL records matched, one fail-level and 385 reports, zero suppressed. SHA-256 `dd4187d07ce491cc92af68ec8cff141c9e4191d4f05ee41fd81781ec2800bbd6`. |
| R3 | [Release selector](https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/release_version.py#L30-L48) | [Hosted Python suite](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843500) and two local selector tests | 19/19 hosted groups passed. Exact module `docs(readme)` selected 2.3.5 from 2.3.4. Other docs selected nothing. Feature and breaking precedence and Builds exclusions passed. |
| R11, R20, NFR-5 | [Docs workflow](../../../../../.github/workflows/documentation.yml#L21-L49) | Story verification commands on Docs `04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d` with working changes | 175 tests passed. Full history, 19 matching direct pins and BmadSkills `c0b2171aa205ba2743413a7e61732a16762d4b8b` available. Source preview passed across 16 rules and 21 repositories. Paired and gitlink pilot checks exited 0 with no findings. The extra `--check-sources --check-catalog` check exited 1 for four preview inputs and two pending inventories. |

**Local checks.** No undefined catalog IDs appeared in the 41 pinned or 44 released Builds runtime files. The v6.23.2 hub preview reported one missing MIT license advisory. Confirm rights separately. In a clean copy of local Builds `91fa61c90f435731f1dbfe4ef3d4767abc058cad`, all five package-family tests passed, including the earlier Works failure. Log SHA-256 `5d09bbb28ea13826e905ced75e13c5353b822c7a42a2d63f7252bea6ac4942ea`.

**Restore replay.** Under `run-with-temp`, both the patched Builds executor and the Docs verifier printed `42` for `net11.0` on SDK 11.0.101 with the reference pack installed and again with it removed from a private SDK copy. Per-consumer metadata showed A and B at `0.0.0-sample.v7b391c25feaca6da` from the local feed, C from the upstream and D unused. The second restore fetched `Microsoft.NETCore.App.Ref` 11.0.1 from that upstream. Positive cases log SHA-256 `ade0e9e925e92467af9f7957eeb0f5d0e9f7bd1b0b3e6e7b8d42d7345e82a218`.

**Negative restores.** With the original packages upstream and cached, both verifiers stopped before build on all four cases. Removing A or B caused NU1101. Offering only A/1.0.0 caused NU1102. Offering only B/1.0.0 with its original C dependency let restore succeed, then both verifiers rejected the transitive version in the assets file. Expected version `0.0.0-sample.va0e70700384f7b0e`. Log SHA-256 `f22620dac0c754209a8d780fcd22b3f22abed53976573efda75cc19ec0955108`.

**Review.** Independent medium review identified one ambiguity. The exception now names the README feed. [Signed product validation](https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/product_validation.py#L435-L459) keeps its separate candidate feed, trusted job author and signature checks.

**Release and hosted parity remain NOT VERIFIED for the new contract.** [v6.23.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.2) and the [release run](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51534036661) match `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`. Its executor accepted `net10.0` up to a mocked pack call. The [isolated patch](#builds-qualification-preflight-on-24-december-2026) rejected it before pack and passed 16 sample and five package-family tests. The Docs CLI rejected the same target. The [last hosted Docs run](https://github.com/Hexalith/Hexalith.Docs/actions/runs/50652986697) used the earlier pilot pins. Keep both unchanged pending the [release sequence](story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#release-sequence-and-evidence).

## Review

An independent reviewer completed both passes at medium depth over the adoption diff and its callers. The reviewer caught an off-by-one citation for the checker timing. The corrected reference points to line 524. No blocking or rejected findings. The publication verifier defaults to the historical Builds confirmation at `94e0d13a`. The current forecast withholds credit until the owner reconfirms the new pin. The HTTPS receipt passed separate verification.

A separate Git fixture verified that clean working files cannot mask a pinned unknown rule and invalid working files cannot override a clean pin. The missing entry point failed after isolating it from the unknown helper case.

The independent reviewer also checked the hosted comparison and the Story 2.7 handoff. Both passed without findings. The reviewer used the saved comparisons and local logs. Engineering checked the original hosted logs, private authorization and current PR state separately.

**25 December 2026.** An independent medium review confirmed that the new release run superseded the dispatch instruction. The handoff now tracks that run. No findings were rejected.

Two independent reviewers ran the medium review in two passes across the Builds and Docs changes, tests, configuration and callers. Both findings were accepted. SDK selection could roll past .NET 11 before packing despite a matching declaration. Red tests reproduced it and now pass for implicit and explicit targets. The [development guide](../../../../../docs/development.md) now puts the SDK prerequisite before the commands. No findings were rejected. The remaining coverage gaps are publication and hosted Docs parity.

The CiCd stage 2 description still says NuGet audit is off. [Builds enables it](https://github.com/Hexalith/Hexalith.Builds/blob/1c9b81e128501165f184695520777c8a1a2ac8ba/Github/lib/ci_pipeline.py#L96-L102) for all dependencies at level low. This branch preserves the existing audit settings.
