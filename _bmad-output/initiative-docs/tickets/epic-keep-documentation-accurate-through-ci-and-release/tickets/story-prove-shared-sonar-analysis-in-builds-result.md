---
title: "Prove shared Sonar analysis in Builds"
ticket: 11
status: built
interactive: true
review: "medium"
baseline_revision: "dc42ce3b330d26add5066796d708c8e69dadf402"
---

# Builds Sonar qualification on 2 January 2027

`Hexalith.Builds` [`v6.28.1`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.28.1)
([`53d21932f6253cf6ce6c85e779bed23add91091d`](https://github.com/Hexalith/Hexalith.Builds/commit/53d21932f6253cf6ce6c85e779bed23add91091d))
qualifies shared secretless SonarQube Cloud analysis on trusted `main` pushes
under [R8](story-prove-shared-sonar-analysis-in-builds.md#requirements),
NFR-3, and NFR-9. Scope stays strictly `Hexalith.Builds` qualification:
managed module enrollment ([Story 2.7](story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md)),
`docs/module-registry.json` `sonarKey` confirmation, and public Sonar badges
remain withheld pending [Story 2.12](story-verify-reusable-sonar-callers-in-docs.md)
and Story 2.7.

## Admission and AD-21 preconditions

| Owner | Scope and verification | Recorded evidence |
| --- | --- | --- |
| CiCd maintainer | Merged the six Secretless OIDC amendments (AD-7, AD-10, AD-12, AD-14, AD-20, AD-21) for Builds qualification only, superseding `ff5c6608`. Managed enrollment, `setup/`, `rendered/`, and `sonar.yml` delivery stayed untouched. | Merged commit [`25d77a05a892fe0776863536dadb6c022cafc573`](https://github.com/Hexalith/Hexalith.CiCd/commit/25d77a05a892fe0776863536dadb6c022cafc573) on `Hexalith.CiCd` `main` (ancestor of `6d3930ce`). Blobs: `architecture-cicd-2026-11-07.md` (`d2782d12c6ab678bbac823a3ce12b8aba13dd9ab`), `pipeline-stages.md` (`83809f15a05d849f2608d89abf1641a62e7a064d`), `docs/proposals/shared-sonar-analysis.md` (`0b0250b4c2ef72d99fb0c9c9934c8ae377452c35`). Push workflows passed on `25d77a05`: [Delivery 53269670006](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/53269670006) (`validate` ran `tools/validate.py` and `test_app_inventory.py`), [Evidence 53269669990](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/53269669990), and [Documentation 53269670038](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/53269670038). |
| Organization maintainer | Confirmed all five non-secret AD-21 preconditions in `hexalith-a` on 2 January 2027. | (a) Unique project [`Hexalith_Hexalith.Builds`](https://sonarcloud.io/dashboard?id=Hexalith_Hexalith.Builds&branch=main) bound to `Hexalith/Hexalith.Builds` `main` (maintainer-confirmed in admin UI; public project-search API returns HTTP 401). (b) Automatic Analysis disabled in SonarQube Cloud UI (maintainer-confirmed) and `.sonarcloud.properties` comment updated in `v6.28.1`. (c) *Secretless analysis for GitHub Actions* enabled in `hexalith-a` (verified live: `v6.28.0` attempt 1 job [164977780572](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53270770434/job/164977780572) failed closed with `Access denied` before enablement; attempt 2 [164987593890](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53270770434/job/164987593890) and `v6.28.1` [165018055241](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040/job/165018055241) succeeded). (d) Ephemeral OIDC token lifetime set to 60–90 minutes (maintainer-confirmed; exceeds the 45-minute default `job-timeout-minutes` and 26m 27s live scan). (e) Legacy pilot projects (`Hexalith.Commons`, `Hexalith.PolymorphicSerializations`) held intact pending owner disposition (maintainer-confirmed). Legacy org secret `SONAR_TOKEN` uses `visibility: selected` on 7 legacy non-Builds repos; `Hexalith.Builds` has 0 repo secrets and 0 Sonar secrets in `hexalith-release`. |

## Qualified Builds v6.28.1 run and Sonar result

- **Release:** [`v6.28.1`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.28.1) at commit [`53d21932f6253cf6ce6c85e779bed23add91091d`](https://github.com/Hexalith/Hexalith.Builds/commit/53d21932f6253cf6ce6c85e779bed23add91091d), published `2027-01-02T11:48:20Z` by [Release run 53290850490](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53290850490) (`success`).
- **Trusted `main` CI run:** [CI run 53283741040](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040) (`event: push`, `head_branch: main`, `run_attempt: 1`, `conclusion: success`, `0` uploaded artifacts). `dotnet` ([165012166989](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040/job/165012166989)) and `sample` ([165012166974](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040/job/165012166974)) ran without `id-token: write` and never called Sonar.
- **Sonar job:** [Job 165018055241](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040/job/165018055241) (`10:36:40Z`–`11:03:07Z`, 26m 27s, `conclusion: success`). Authenticated via SHA-pinned `SonarSource/sonarqube-auth-action@b372e2c2930aadfcc4f4399446da1e12772709ad` (`v1.2.0`, `export-env: false`), ran pinned `dotnet-sonarscanner` `12.2.0`, verified token-free `.sonarqube/conf/`, imported Cobertura XML for `Hexalith.Builds.Evidence.Tests` and `Hexalith.Builds.Module.Tests`, and polled Compute Engine task `AaLWERZ5La0N1d3QjAlU`.
- **Completed analysis:** Analysis ID `efde630e-4909-48ce-91b0-196fc759f0a2` (`2027-01-02T10:59:58+0000`), sole analysis matching `revision: 53d21932f6253cf6ce6c85e779bed23add91091d` in `api/project_analyses/search`.
- **Analysis URL:** `https://sonarcloud.io/dashboard?id=Hexalith_Hexalith.Builds&branch=main`
- **Measured metrics:** Quality Gate `ERROR` (red gate — exited `0` without blocking CI or release), Coverage `25.0%` (`line_coverage: 15.8%`, `branch_coverage: 78.3%`). Public badge endpoints (`alert_status`, `coverage`) returned HTTP 200 (`failed`, `25%`).

## Released caller contract for CiCd and Docs (Story 2.12)

- **Reusable workflow:** `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml@v6.28.1` (commit `53d21932f6253cf6ce6c85e779bed23add91091d`).
- **Public API parity:** `Tools/ci/check_public_api.py` confirmed 3,068 compatible entries, 0 removals, and 9 additive Sonar entries since `v6.27.3` (`sonar.yml:workflow_call`, 6 public inputs, `Github/ci-sonar/action.yml` + `phase` input). `.github/workflows/ci.yml` had 0 diffs, preserving `ci.yml` caller permissions and AD-18 nightly `bump-push`.

| Surface | Contract in `v6.28.1` |
| --- | --- |
| Required `workflow_call` inputs | `organization` (`string`), `project-key` (`string`, `^Hexalith_[A-Za-z0-9._-]+$`), `solution` (`string`, repo-relative `.slnx`). |
| Optional `workflow_call` inputs | `sonar-region` (`string`, default `''`; allowed `''`, `eu`, `us`, `au`), `job-timeout-minutes` (`number`, default `45`, `(0, 360]`), `enabled` (`boolean`, default `true`). Test-only `module-root` (`string`, default `''`) is excluded from public API and fails closed outside `Hexalith/Hexalith.Builds`. |
| `workflow_call` outputs / secrets | None (`outputs`: none; `secrets`: none — Secretless OIDC). Structured JSON and Markdown summary write to step stdout and `$GITHUB_STEP_SUMMARY`. |
| Required caller permissions | `contents: read` and `id-token: write` strictly on the isolated `sonar` job (never `ci`, `dotnet`, `sample`, `restore`, or hooks). |
| Caller gating (`builds-ci.yml:38-52`) | `needs: <ci-job>`, `if: !cancelled() && needs.<ci-job>.result == 'success' && needs.<ci-job>.outputs.source-sha == github.sha && github.event_name == 'push' && github.ref == 'refs/heads/main'`. |

**Ruling:** Under the accepted Secretless OIDC policy (CiCd AD-12), `enabled: false`, fork repositories, non-`main` refs, non-`push` events, and Builds `module-root` fixtures skip safely before checkout/OIDC with exit `0` and a non-credit summary, whereas an `enabled: true` trusted `main` push when org-level OIDC is disabled fails closed at `sonarqube-auth-action` (verified live on `v6.28.0` attempt 1 `164977780572`). Un-enrolled repositories must omit the caller or pass `enabled: false` rather than relying on silent auth fallback — cost if wrong: an enrolled repo whose org OIDC toggle is accidentally turned off turns `main` CI red immediately instead of silently skipping.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R8 — Admission | CiCd `architecture-cicd-2026-11-07.md:228,277,341,383,575,610`, `pipeline-stages.md:9,58,145`, `docs/proposals/shared-sonar-analysis.md:1` | Inspected merged CiCd `25d77a05`, push runs `53269670006`/`53269669990`/`53269670038`, GitHub Actions secret metadata, and organization-maintainer AD-21 admin confirmation. | All six CiCd amendments merged and validated on `main`; all five AD-21 non-secret preconditions confirmed; managed enrollment untouched. |
| R8 — Analysis | Builds `.github/workflows/builds-ci.yml:38`, `.github/workflows/sonar.yml:43`, `Github/lib/ci_sonar.py:693` | Inspected [CI run 53283741040](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040), job `165018055241`, and `api/project_analyses/search?project=Hexalith_Hexalith.Builds&ps=10`. | Trusted `push` to `main` on `53d21932` ran `sonar` once (`run_attempt: 1`), `sample` never invoked Sonar, and SonarCloud holds exactly 1 analysis (`efde630e-4909-48ce-91b0-196fc759f0a2`) for `53d21932`. |
| R8 — Result | Builds `Github/lib/ci_sonar.py:1237` | Compared job `165018055241` JSON output against SonarCloud `project_analyses/search`, `qualitygates/project_status?analysisId=efde630e-4909-48ce-91b0-196fc759f0a2`, `measures/component`, and badge endpoints. | Exact match on revision `53d21932`, CI run `53283741040`, URL `https://sonarcloud.io/dashboard?id=Hexalith_Hexalith.Builds&branch=main`, Quality Gate `ERROR`, Coverage `25.0%` (badges HTTP 200: `failed`, `25%`). |
| R8 — Skip | Builds `.github/workflows/sonar.yml:65`, `Github/lib/ci_sonar.py:359` | `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s Github/lib/tests -p test_ci_sonar.py -v` (`SonarGateTests`, `test_isolated_cli_entrypoint_executes_with_python_I`). | Passed (`15/15` in `0.432s`): fork, `enabled=false`, PR, `workflow_dispatch`, non-`main`, and Builds `module-root` emit `run=false`, exit `0`, and record non-credit skip before checkout/OIDC. Live fork GitHub Actions dispatch NOT VERIFIED (covered by unit + `-I` CLI tests). |
| R8 — Failure | Builds `Github/lib/ci_sonar.py:621,1190,1237` | `test_ci_sonar.py` (`test_scanner_error_ce_failure_canceled_timeout_and_project_mismatch_fail_closed`, `test_missing_cobertura_coverage_fails_in_build_and_end`) + live `v6.28.0` job `164977780572`. | Scanner exit errors (token redacted), CE `FAILED`/`CANCELED`, CE timeout, missing Cobertura, and live OIDC auth denial (`164977780572`) all fail closed with non-zero exit. |
| R8 — Handoff | Builds `.github/workflows/sonar.yml:3`, `Github/ci-sonar/action.yml:1`, `Tools/ci/check_public_api.py:79` | Verified GitHub tag/release `v6.28.1` (`53290850490`), `git diff v6.27.3..v6.28.1 -- .github/workflows/ci.yml`, and `check_public_api.py --ref v6.28.1`. | Immutable `v6.28.1` (`53d21932`) published with 9 additive Sonar API entries, 0 removals, unchanged `ci.yml`, and caller contract documented above for CiCd and Story 2.12. |
| R8 · Approved Builds project | Builds `.github/workflows/builds-ci.yml:38-52`, `Github/lib/ci_sonar.py:621,1123` | Cross-checked `53d21932`, CI `53283741040`, Release `53290850490`, Sonar `efde630e-4909-48ce-91b0-196fc759f0a2`, badge endpoints, and AD-21 maintainer confirmation. | One completed analysis for trusted `53d21932` on unique bound project `Hexalith_Hexalith.Builds`; both metrics (`ERROR`, `25.0%`) match SonarCloud and live badges. |
| R8 · Red quality gate | Builds `Github/lib/ci_sonar.py:1237`, `Github/lib/tests/test_ci_sonar.py:507` | Live CI run `53283741040` (`165018055241`) + Release `53290850490` + `test_completed_red_quality_gate_exits_zero_and_records_error_status`. | Real red quality gate (`ERROR`) recorded with exit `0`; CI and `v6.28.1` release succeeded without blocking Level 1. |
| R8 · Fork, no access, error or timeout | Builds `Github/lib/ci_sonar.py:359,1190,1237` | `test_ci_sonar.py` (`15/15` passed locally; hosted shards `[1/3]`–`[3/3]` passed in `165012166834`) + live `164977780572`. | Fork and `enabled=false` safely skip with non-credit summary; scanner error, CE failure/canceled, CE timeout, and unauthorized OIDC fail closed; none earns analysis credit. Live fork event dispatch NOT VERIFIED. |
| R8 · Wrong project, stale revision, duplicate scan or PR-only result | Builds `.github/workflows/builds-ci.yml:41-44`, `Github/lib/ci_sonar.py:485,621,693,1123` | `test_ci_sonar.py` (`test_project_or_organization_or_region_mismatch_fails_closed`, `test_retry_same_sha_deduplicates_without_rescanning`, `report-task.txt` and CE `componentKey` mismatch cases) + live `project_analyses/search` + static code review of `ci_sonar.py:494-502` and `builds-ci.yml:41-44`. | Mismatched org/project/region, `report-task.txt` / CE `componentKey` mismatch, same-SHA retry deduplication, and PR-only non-credit skip passed in `test_ci_sonar.py`; live `53d21932` holds 1 analysis (`run_attempt: 1`). `HEAD != github.sha` (`ci_sonar.py:494-502`) and `needs.dotnet.outputs.source-sha == github.sha` (`builds-ci.yml:41-44`) are verified by code inspection only (`prepare_workspace` mismatch and live same-SHA retry NOT VERIFIED by executed test). |
| NFR-3 | Docs `docs/module-registry.json:153`, Builds `README.md` | Checked `docs/module-registry.json`, `Hexalith.Builds/README.md`, `validate_registry.py`, and `unittest` (`198/198`). | `Hexalith.Builds` `sonarKey` remains `null`; Builds README has 0 Sonar badges; managed modules earn no Sonar credit; unit vs. live proof explicitly distinguished. |
| NFR-9 | Builds `.github/workflows/sonar.yml:47-148`, `Github/lib/ci_sonar.py:171,777` | Inspected job `165018055241` permissions/logs, CI artifacts (`0`), org/repo/env secret metadata, and `test_ci_sonar.py` (`test_child_env_scrubbing_*`, `test_begin_uses_env_only_token_*`, `test_token_in_sonarqube_conf_guard_*`). | Zero static Sonar tokens (`SONAR_TOKEN` org secret excludes Builds); `export-env: false`; token-free `.sonarqube/conf/` verified; child env scrubbed; `0` artifacts; `sonar` job holds only `contents: read` + `id-token: write`; zero hooks/custom actions; `ci.yml` unchanged. |

## Historical provenance

- **31 December 2026 admission hold:** Initial CiCd approval on `docs/builds-sonar-qualification` ([`ff5c6608`](https://github.com/Hexalith/Hexalith.CiCd/commit/ff5c6608540294088950095d6ddd189cf745fcb6)) assumed a Scoped Organization Token and remained withheld pending org provisioning.
- **2 January 2027 Free-plan OIDC decision:** Maintainer accepted [Option A — Secretless OIDC via reusable `sonar.yml`](../decision-record-sonar-free-plan-auth/decision-record-sonar-free-plan-auth.md), subsequently merged in CiCd `25d77a05` and qualified in Builds `v6.28.1` above.

## Review

- **Level:** `medium` (independent two-pass review via fresh host subagent on the session model; no separate `review_model` override configured).
- **Verdict:** Clean after fixing both confirmed findings in one pass.
- **Confirmed findings fixed (2):**
  1. `R8 · Wrong project, stale revision, duplicate scan or PR-only result` row overstated executed test coverage for `prepare_workspace` (`HEAD != github.sha`, `ci_sonar.py:494-502`) and `builds-ci.yml:41-44` (`source-sha == github.sha`); updated to distinguish executed `test_ci_sonar.py` proof from static code inspection and mark `prepare_workspace` mismatch and live same-SHA retry `NOT VERIFIED` by executed test.
  2. `R8 — Handoff` row cited `Tools/ci/check_public_api.py:76` instead of `surface()` at `:79`; corrected to `:79`.
- **Rejected findings:** None.
- **Coverage gaps:** None across assigned files, Docs registry/scripts/standards, Builds `v6.28.1` (`53d21932`), or CiCd `25d77a05`. Live GitHub Actions runs/artifacts, SonarCloud API/badges, secret-scope metadata, and AD-21 admin UI settings were outside the local diff and verified separately via authenticated GitHub API reads, public `sonarcloud.io` queries, and interactive organization-maintainer attestation.
