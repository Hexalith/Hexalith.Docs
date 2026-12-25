---
title: "Deliver docs knobs, suppressions, commit-lint ban, and Sonar decision in CiCd"
ticket: 7
status: blocked
interactive: true
review: "medium"
baseline_revision: "a6f19b4ea0bc662238c139cae8005cc7696858be"
blocked_at: "2026-12-25"
blocked_reason: "Await a Builds release with the guard, full CiCd validation and delivery, pilot checks, approved Sonar access and results, and authorized Docs adoption."
---

# Local qualification on 25 December 2026

Keep [story 2.7](story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md) open. CiCd regenerates 13 configurations. The Builds guard awaits release. Neither change has reached a managed module. No product hook, entry point, container, registry key, badge, release, ledger row or Docs gitlink changed.

## Revisions and decisions

- [Builds guard](https://github.com/Hexalith/Hexalith.Builds/commit/c17b74ca9ad2b9f1ec5ad82e18a6197098855e3b) reached `main` and triggered [CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51789940910). The [CiCd candidate](https://github.com/Hexalith/Hexalith.CiCd/commit/277ecbdf86d4dc1d642a3cd12b349645da9a8161) on `feat/documentation-policy` matches the tested tree below. Keep it off `main` until ready for delivery.
- Docs started at `a6f19b4ea0bc662238c139cae8005cc7696858be`. The user pushed `3f23f5b10c5fba1acc18380a9778dd533135a3b1` during the work. Its direct CiCd and Builds pins remain `3dbeee98c2fa4b846906f6ad9d54a60446a03431` and `e7028e6846c3a0f240668f56c4c0e32b390cea41`. The Docs workflow uses [v6.23.3](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51684768046) at `d9c91e14376677edf7483a9b085b383963930d4f`.
- The owner selected standalone CiCd `75a9718f2e20c3e0e1dfe24b10fd5720c5606fdf` and [v6.23.4](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.4) at `82ffd84987ea2acc46319bb44edcc413bae9404c` for local work. [CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51755962210) and [release](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51758623318) succeeded. Keep `warn`, disabled native samples, no suppressions and both pilot hooks.
- Standalone Builds started at `456508ed108cca32a0ddbae7db6504897e6b1447`. Its candidate requires a new release. The owner selected the accepted CiCd `delivered/<Repo>` revision as the sole approval authority. A maintainer verifies the reviewer and exact module revision before accepting the record. The guard checks the published attestation. It does not query membership.
- **Ruling** — Use one optional `policies/maintainer-approvals/<Repo>.json` per repository and the same Builds reader in both repositories. This keeps approvals outside product-controlled files and the generated perimeter. A bot marker repair needs a second policy delivery after the module commit exists. A bad record blocks advancement for that module. No approvals were issued.

## Verification & AC Proof

Paths below start in standalone CiCd (C), standalone Builds (B) or Docs (D). The checker, samples and selector use the tagged runtime. The approval and lint tests use the unreleased Builds tree.

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R10 — Settings | C `tools/render.py:724` | `test_render.py:924` | Repeated renders preserved all three modes, enabled samples and reasoned exceptions byte for byte. |
| R10 — Defaults | C `tools/render.py:729` | `tools/render.py --check`, minimal and legacy fixtures | Zero drift. All 13 renders have `warn`, `false`, `[]`. Legacy omission still means off, disabled and empty. Older schemas receive no unsupported fields. |
| R10 — Invalid input | C `tools/render.py:724` | `test_render.py:974` | Rejected unknown keys, invalid modes, nulls, strings or integers for booleans, samples without a solution, duplicate and malformed exceptions. Previous render unchanged. |
| R9 — Prepare | B `.github/workflows/ci.yml:101`, `Github/lib/ci_pipeline.py:1230` | `docs_check.py` and `ci_pipeline.py --phase prepare` | Identical findings and summaries in six committed cases with `none` and `Fixture.slnx`. Off skipped. Warn exited 0 with one `D-BADGE` and eight reports. Hosted synthetic cases NOT VERIFIED. |
| R9 — Blocking | B `Github/lib/ci_pipeline.py:461` | Same cases and `test_docs_check` | Fail exited 1 before restore in both cases. Advisory findings alone passed. |
| R14 — Scope | B `Github/lib/docs_check.py:505` | C `test_render.py:938`, B `test_docs_check` | Exact action and gitlink matches worked. Wrong file, unpinned or stale SHA kept findings and emitted `D-ENFORCEMENT`. Invalid rule, short hash and blank reason failed. |
| R14 — Visibility | B `Github/lib/docs_check.py:523`, D `scripts/live_link_check.py:299` | Summary assertions and `test_live_link_check` | One exact match counted once. Wrong matches counted zero. Weekly report tests passed. Fresh hosted weekly run NOT VERIFIED. |
| R1 — Examples | B `Github/ci-unit-tests/action.yml:47`, `Github/lib/ci_pipeline.py:1242` | `test_readme_samples` and `test_local_check` | Unit and Debug/source prerequisites precede the conditional .NET 11 sample step. Both pilots retain their existing hook. Hosted native parity, example coverage and removal of duplicate work NOT VERIFIED. |
| R1 — Failure | B `Github/lib/readme_samples.py:469` | `test_readme_samples.py:361,478,491` | Stage-state, stale archive and output mismatch cases passed. Live failure before stage 4 on both pilots NOT VERIFIED. |
| R2 — Commit lint | B `Github/guard/commitlint_bridge.mjs:21`, `Github/lib/commit_policy.py:8` | `test_guard_tools.py:194`, `test_guard_commitlint` | Both configs rejected story, epic, FR, NFR, UJ and SM in scope and subject. Ordinary versions passed. Raw skip bans retained. New hosted guard NOT VERIFIED. |
| R2 — Protected files | B `Github/lib/guard.py:29`, `Github/lib/expected_state.py:295`, `Github/lib/maintainer_approvals.py:14`, C `tools/validate.py:110` | `test_guard.py:186`, `test_restore.py:157`, `test_validate.py:200`, reader replay | All five path classes require approval for add, edit and delete. Missing, stale, self-issued and wrong-repository evidence failed. Valid approval and product edits passed. Marker repair preserved foreign CRLF bytes and required separate approval. Hosted flow NOT VERIFIED. |
| R3 — Release policy | C architecture AD-10 line 297, B `Github/lib/release_version.py:45` | `test_release_version.py:84,97,106` | Only exact `docs(readme)` selected module 2.3.5 from 2.3.4. Feature and breaking precedence passed. Builds excluded docs, test and style. No publication. |
| R8 — Admission | C `docs/proposals/shared-sonar-analysis.md:3` | Compared AD-7, AD-12, AD-14 and AD-21 with the diff | Amendments await approval. Scanner withheld. |
| R8 — Identity | C proposal line 13, D `docs/module-registry.json:3` | Reviewed the 21 pinned inventories | 17 .NET candidates. No verified enrollment. Both pilot projects await owner disposition. Identity NOT VERIFIED. |
| R8 — Analysis | C proposal line 11 | Inspected the released shared path | No authorized scanner. One trusted main analysis per repository NOT VERIFIED. |
| R8 — Results | C proposal line 17 | Reviewed acceptance evidence | No matching analysis URLs, quality gates or coverage. NOT VERIFIED. |
| R8 — No access | C proposal lines 10–12 | No scanner dispatch | Tokenless and fork behavior NOT VERIFIED. |
| R8 — Scanner errors | C proposal line 22 | No authorized scan | Red gate, error and timeout outcomes NOT VERIFIED. Preserve successful CI as a release prerequisite. |
| R8 — Evidence | D `scripts/docs_paired_check.py:1111` | `run_paired_check` on all 13 delivered callers with synthetic badge inputs | All 65 negative cases passed. Both metrics lacked admitted analysis. Missing key, wrong project and unsupported metric failed. Withheld acceptance. Positive reusable scan and badge verification require Docs owner follow-up. NOT VERIFIED. |
| R11 — Own CI | C `.github/workflows/documentation.yml:11`, `.github/hexalith-docs.json:1` | Committed candidate replay below | 364 reports, 0 fail, 0 suppressed, 0.248 s. All five IDs in the catalog. Hosted candidate NOT VERIFIED. |
| R11 — Delivery | C `tools/validate.py:129`, `tools/deliver.py:267` | Render check, validation, delivery tests and baseline comparison below | 13 module checks passed. Global validation blocked. Four targets lack registration. Candidate delivery NOT VERIFIED. |
| R11 — Adoption | D `.github/workflows/documentation.yml:44`, `scripts/inventory.py:52` | `git ls-tree HEAD`, `validate_registry.py --check-sources` | No merged candidate or adoption approval. CiCd needs `Pending (0 proposed)` and pending progress without renewed owner evidence. Adoption NOT VERIFIED. |
| R11 — Incomplete proof | This record | `tickets.py mark 2.7 blocked` | Blocked. No promotion or release authorization. |
| NFR-3 | C proposal line 17 | Compared run and project evidence | Distinguished historical runs, local tests and missing hosted proof. Zero Sonar results credited. |
| NFR-5 | C `tools/render.py:724`, `tools/validate.py:119` | Tagged reader, checker and catalog comparison | Reused Builds rules. No caller reads Docs. No independent approval parser in CiCd. |
| NFR-7 | B `Github/lib/docs_check.py:523` | Observed elapsed time per job below | Checker times only. EventStore incremental CI budget NOT VERIFIED. Measure in 3.11. |
| NFR-9 | B `Github/lib/tests/test_restore.py:157`, C `tools/tests/test_validate.py:200` | Scratch Git histories, scoped file review and `git diff --check` | No live writes, approval issuance, scanner credentials, hook removal, dependency updates or entry-point edits. |

## Hosted warning baseline

The [accepted CiCd delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51764829519) succeeded at `9c83133d8d4f6bec1876c7965251518ff514e713`. All 13 `delivered/<Repo>` refs pointed there. The run links below identify completed main pushes sampled on 25 December. They used v6.23.4, `warn` and omitted the two new fields. All reported zero suppressions. The final column gives the entire CI run conclusion. Fail-level findings do not block warning mode.

| Hexalith repository and job | Module commit | Findings | Fail level | Checker seconds | CI |
| --- | --- | ---: | ---: | ---: | --- |
| [AI.Tools](https://github.com/Hexalith/Hexalith.AI.Tools/actions/runs/51766743762/job/160034401511) | `ec121ae9d1755df64cffbf924e2a7ce65ee78936` | 22 | 0 | 0.012 | success |
| [Agents](https://github.com/Hexalith/Hexalith.Agents/actions/runs/51766793625/job/160034566431) | `354803fa366b397f08ca8a81543f7e5d770acf3c` | 19 | 0 | 0.033 | success |
| [Commons](https://github.com/Hexalith/Hexalith.Commons/actions/runs/51766822750/job/160034665000) | `497242b048c2de0bdb46540b5e524f04878d5501` | 40 | 6 | 0.023 | success |
| [Conversations](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/51766922755/job/160034997057) | `b54c59de1fa42759ab9ee77b3031e5de0b544be2` | 2566 | 1 | 0.554 | failure |
| [EventStore](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/51782920181/job/160086295575) | `c5ff8cf3716492902290dd5b26324189b022799f` | 799 | 1 | 0.816 | failure |
| [Folders](https://github.com/Hexalith/Hexalith.Folders/actions/runs/51767168000/job/160035750817) | `ac776ef607259ac0ca175895e1325a9f1fdab2ef` | 927 | 0 | 0.500 | failure |
| [FrontComposer](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/51767208485/job/160035878925) | `20873a5c111ed60becfecff0f0994ee12e56f7e1` | 239 | 0 | 0.411 | failure |
| [McpCli](https://github.com/Hexalith/Hexalith.McpCli/actions/runs/51767266591/job/160036067979) | `7c719a2e360b20b41d241e078b06b6ac1a80d9ed` | 236 | 1 | 0.106 | failure |
| [Memories](https://github.com/Hexalith/Hexalith.Memories/actions/runs/51767310572/job/160036209474) | `a3b4d0fa16edf13292f9f2ce026106aac5bad698` | 641 | 1 | 0.349 | success |
| [Parties](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51767367055/job/160036391514) | `eaf40cd915c66b7a350e5fa38a787d48d1a50f90` | 516 | 1 | 0.302 | failure |
| [PolymorphicSerializations](https://github.com/Hexalith/Hexalith.PolymorphicSerializations/actions/runs/51767399018/job/160036496500) | `6f4aa19b6440584e11e4524de5edb8e1a1e2498e` | 24 | 1 | 0.009 | success |
| [Tenants](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51767448118/job/160036655064) | `1754888afbd18955e43929aa104b068b46a846f4` | 1058 | 1 | 0.331 | failure |
| [Works](https://github.com/Hexalith/Hexalith.Works/actions/runs/51767498221/job/160036818001) | `85ab423ac42fe6019531604e2186550f3417adb6` | 413 | 0 | 0.107 | failure |

For each listed commit I compared its tree with the accepted CiCd perimeter using the tagged Builds `perimeter.compare` and ran `python3 -I builds/Github/lib/docs_check.py --root <module> --repository Hexalith/<Repo>`. All 13 comparisons had zero drift. All 7,500 JSON findings matched the corresponding hosted job logs in order, including 13 fail-level findings. Each local checker exited 0. Five overall CI runs succeeded and eight failed. This evidence covers only the earlier delivery.

I also loaded each new configuration with the v6.23.4 `ci_config.load_config` and supplied it to `docs_check.check` against the same module tree. All 13 local outputs matched the previous JSON byte for byte. The candidate itself has no hosted run.

- Keep ChatBot, Platform, Projects and Timesheets with their module and CiCd owners. All four lack setup and candidate delivery evidence. Retain Platform’s `tuple-ci.yml` pending delivery of `ci.yml`. Recheck all 17 targets at rollout. Some main branches advanced after the sampled runs.
- The 21-row Sonar review identified the 12 registered .NET modules, the four missing targets and Builds in its own CI as candidates. AI.Tools, CiCd and Docs have no product .NET project at the reviewed pins. BmadSkills has only evaluation fixtures. Reconfirm eligibility before enrollment. Keep Commons and PolymorphicSerializations keys and projects unchanged pending a maintainer decision.
- Check every previously covered example before removing only duplicate pilot sample work. Retain Commons package, symbol and full-family consumer checks. Require calibration and maintainer review before promotion.

## Verification commands and limits

Run these commands from each named repository. The tests used disposable workspaces.

- CiCd `run-with-temp uv run --locked --script --python 3.12 tools/render.py --check` exited 0. The same runner executed `tools/tests/test_render.py` (64), `test_render_legacy.py` (16), `test_validate.py` (81) and `test_deliver.py` (20). `run-with-temp python3 -B tools/tests/test_repository_inputs.py` passed 41. The real candidate approval reader in an isolated tag fixture admitted the valid record. A different repository or a short SHA blocked only the affected module.
- A separate controller replay used disposable Git remotes and the local Builds reader. A short approval SHA left the accepted ref unchanged and the protected-file check failed. A valid approval for the generated marker commit advanced the CiCd ref. The product commit stayed identical and the guard accepted the record.
- The committed CiCd replay used disposable tree `1da26efc681fdfa3007f4c4280e01984991c307c`. `python3 -I builds/Github/lib/docs_check.py --root repo --repository Hexalith/Hexalith.CiCd` exited 0. JSON output SHA-256 was `a313391c6ecede249e8b5b76aee867a81ceb7957c601efae3872d0c961d3ba4b`. `actionlint -shellcheck= -pyflakes= -config-file tools/actionlint.yaml .github/workflows/documentation.yml`, `tools/check_evidence.py` and `tools/check_app_inventory.py` passed. The inventory covered seven workflows and eleven jobs. Hosted settings remain unverified.
- `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/validate.py --scope module` exited 1. Committed inputs, rendered bytes, reproducibility, schemas, callers, coverage-gap records and module checks passed. Immutable bootstrap and release checks returned `GitHub API verification requires a read-only GITHUB_TOKEN or GH_TOKEN`. Workflow lints returned `Online audits require a read-only GitHub token`. The interactive profile requires both variables absent. Full `tools/validate.py` on a merge candidate is NOT VERIFIED. Require green hosted validation before delivery.
- Builds `npm ci --ignore-scripts` and `npm audit signatures` in a disposable checkout verified 296 signatures and 60 attestations. This used the lockfile after a pre-existing local tool version mismatch affected the action tests. From `Github/lib/tests`, `uv run --python 3.12 --with PyYAML==6.0.3 --with jsonschema==4.26.0 python -B -m unittest test_commit_policy test_guard_commitlint test_guard_tools test_guard test_guard_adapter test_guard_actions test_expected_state test_local_check test_perimeter test_restore test_docs_check test_readme_samples test_release_version test_ci_config` passed all 291 tests after review fixes. Separate tagged checker, sample and release-selector runs passed 36 tests per tag on v6.23.3 and v6.23.4. Two additional v6.23.4 `test_ci_pipeline.SubprocessPipelineTests` passed for failed units and stale sample handoff.
- At the listed AI.Tools revision, `run-with-temp python3 references/Hexalith.Builds/check.py` passed with the adopted v6.23.4 gitlink. The guard passed. The warning check took 0.010 s and returned 22 reports and no suppressions.
- Docs `run-with-temp python3 scripts/validate_registry.py` and `run-with-temp python3 scripts/validate_registry.py --check-sources` exited 1 with `Hexalith.Agents: ledger inventory must be 'Pending (6 proposed)'`. Checked 19 direct pins and external BmadSkills `c0b2171aa205ba2743413a7e61732a16762d4b8b`. A row-by-row `inventory.outstanding_work` check found 17 confirmations tied to older revisions. Agents evidence names `423076ab60bd143cff32272e155f016274e75b1c` but Docs pins `8ebfe96ba6c187c879f2495c4153de878a6fab3c`. Reconcile inventory and totals with the Docs owner separately.
- Docs `run-with-temp python3 -m unittest discover -s scripts/tests` passed 175/176. Only `test_validate_registry.RegistryTests.test_workspace_inventory_validates_offline` failed. `run-with-temp python3 -B scripts/docs_paired_check.py --repo Hexalith.Docs --committed --mode config` passed with zero findings. At `3f23f5b1` the [registry job](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51785386139/job/160094217082) failed on the same Agents row and the [pinned checker](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51785386139/job/160094216621) passed. Repeat both after authorized adoption and pin reconciliation.

## Review

Medium. Two independent reviewers covered standalone Builds and CiCd, their callers and the approval handoff. No rejected findings. Reproduced and fixed a merge that removed a protected second-parent file and an approval record accepted without a capable reader. Added a marker-repair regression and a second-delivery procedure. Split the workflow commands to follow AD-11. The local fixes do not qualify the hosted paths. Keep the story blocked until the remaining evidence above is available.
