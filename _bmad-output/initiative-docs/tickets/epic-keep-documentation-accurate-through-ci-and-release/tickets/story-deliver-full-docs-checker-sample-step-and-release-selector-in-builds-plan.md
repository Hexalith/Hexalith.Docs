---
title: "Deliver full docs checker, sample step, and release selector in Builds"
ticket: 6
status: built
baseline_revision: "ee4044af845a4cb8cfb6b44f30dc094c501bfcee"
interactive: true
review: medium
---

# Released Builds checker and Docs adoption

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

## Review

An independent reviewer completed both passes at medium depth over the adoption diff and its callers. The reviewer caught an off-by-one citation for the checker timing. The corrected reference points to line 524. No blocking or rejected findings. The publication verifier defaults to the historical Builds confirmation at `94e0d13a`. The current forecast withholds credit until the owner reconfirms the new pin. The HTTPS receipt passed separate verification.

A separate Git fixture verified that clean working files cannot mask a pinned unknown rule and invalid working files cannot override a clean pin. The missing entry point failed after isolating it from the unknown helper case.

The independent reviewer also checked the hosted comparison and the Story 2.7 handoff. Both passed without findings. The reviewer used the saved comparisons and local logs. Engineering checked the original hosted logs, private authorization and current PR state separately.
