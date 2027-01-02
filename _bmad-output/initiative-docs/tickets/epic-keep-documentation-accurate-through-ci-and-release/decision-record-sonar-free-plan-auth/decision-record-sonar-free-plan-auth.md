---
title: "SonarQube Cloud Free plan authentication via Secretless OIDC and reusable sonar.yml"
template: decision-record
version: 1.4.0
category: decisions
status: draft
created: "2027-01-02"
updated: "2027-01-02"
sources:
  - "../tickets/story-prove-shared-sonar-analysis-in-builds.md"
  - "../tickets/story-prove-shared-sonar-analysis-in-builds-result.md"
  - "../tickets/story-verify-reusable-sonar-callers-in-docs.md"
  - "../tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md"
  - "../../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md"
  - "../../../../../references/Hexalith.CiCd/_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md"
  - "../../../../../references/Hexalith.CiCd/docs/proposals/shared-sonar-analysis.md"
  - "../../../../../references/Hexalith.CiCd/tools/render.py"
  - "../../../../../references/Hexalith.CiCd/tools/bump_push.py"
  - "../../../../../references/Hexalith.Builds/.github/workflows/ci.yml"
  - "../../../../../references/Hexalith.Builds/.github/workflows/builds-ci.yml"
  - "../../../../../references/Hexalith.Builds/.github/hexalith-ci.json"
  - "../../../../../references/Hexalith.Builds/.sonarcloud.properties"
  - "../../../../../references/Hexalith.Builds/Github/lib/ci_reports.py"
  - "../../../../../references/Hexalith.Builds/Props/Directory.Packages.props"
---

# SonarQube Cloud Free plan authentication via Secretless OIDC and reusable sonar.yml

## Status

**Accepted on 2027-01-02 (pending live `hexalith-a` verification and standalone CiCd amendment merge).** The maintainer confirmed Option A (SonarQube Cloud Secretless Analysis via GitHub Actions OIDC), a dedicated reusable `sonar.yml` workflow, and the CiCd architecture amendments below for Story 2.11 (`Hexalith.Builds` qualification only). Managed module enrollment, registry key confirmation, and public badges remain withheld under [Story 2.7][story27] and [Docs AD-17][docs-ad17].

| Gate | Owner | State |
| --- | --- | --- |
| Free-plan authentication design and workflow boundary | Maintainer / Architect | Confirmed 2027-01-02 |
| Live `hexalith-a` OIDC, binding, Automatic Analysis, and token-lifetime checks | Organization maintainer | Pending live verification |
| Updated AD-7, AD-10, AD-12, AD-14, AD-20, AD-21 amendments in standalone `Hexalith.CiCd` | CiCd maintainer | Pending integration on `docs/builds-sonar-qualification` |
| Shared `sonar.yml` implementation, Builds coverage wiring, and hosted `main` proof | Builds maintainer | Withheld until gates above clear |

## Context

[Story 2.11][story211] requires `Hexalith.Builds` to qualify one shared SonarQube Cloud analysis on a trusted push to `main` under **R8**, **NFR-3** (honest claims), and **NFR-9** (contained agent actions). On 2026-12-31, the maintainer approved initial [CiCd policy amendments][result211] on `Hexalith.CiCd` branch `docs/builds-sonar-qualification` (`ff5c6608`) that assumed an *"organization analysis token restricted to approved repositories"* per [shared-sonar-analysis.md][proposal].

Four verified platform and codebase constraints block that original token model on the SonarQube Cloud Free plan (`hexalith-a`, historical project `Hexalith_Hexalith.Builds`):

1. **No Scoped Organization Tokens (SOTs) on the Free plan.** SonarSource documentation restricts SOTs to Team and Enterprise plans. Free-plan organizations support only **Secretless Analysis (GitHub Actions OIDC)** or **User Personal Access Tokens (PATs)**.
2. **Automatic Analysis cannot satisfy R8.** [`.sonarcloud.properties`][sonarprops] cites Automatic Analysis and the latest public analysis (`08dc4d27`, 2026-11-18) is stale. SonarSource documentation confirms Automatic Analysis does not import `.NET` code coverage, so CI-based analysis via `dotnet-sonarscanner` is mandatory.
3. **Modifying `ci.yml` permissions collides with `render.py` and AD-18 `bump-push`.** [`render.py`][render] computes `ci_permissions = permission_union(ci.yml)` for all 13 rendered modules, while [`bump_push.py`][bump-push] rejects nightly auto-bumps that change workflow permissions. [`builds-ci.yml`][builds-ci] also calls [`ci.yml`][ci-yml] twice (`dotnet` and `sample`), and managed modules run hooks inside `ci` that [CiCd AD-14][cicd-spine] forbids from accessing Sonar credentials.
4. **Builds coverage collection is not yet wired.** [`.github/hexalith-ci.json`][builds-config] does not enable `tests.reports.coverage`, although `Microsoft.Testing.Extensions.CodeCoverage` `18.12.0` is pinned in [`Props/Directory.Packages.props`][props] and [`ci_reports.py`][ci-reports] already validates Cobertura XML (imported by SonarC# via `sonar.cs.cobertura.reportsPaths`).

## Decision drivers

1. **Least-privilege isolation (CiCd AD-7, AD-14, NFR-9):** Restrict credentials to `Execute Analysis` on the exact target project and keep them out of hooks, PRs, forks, artifacts, logs, and product-owned files.
2. **Free-plan compatibility without unattended expiry traps (CiCd AD-7):** Avoid personal tokens and 60-day inactivity revocation on the SonarQube Cloud Free plan.
3. **Zero disruption to existing managed delivery (CiCd AD-10, AD-18, AD-20):** Qualify Builds in Story 2.11 without breaking nightly `bump-push` or widening `ci.yml` permissions for un-enrolled modules.
4. **Path to Story 2.12 and Story 2.7:** Provide a module-agnostic (AD-2) pinned reusable workflow contract that Docs can verify offline ([Story 2.12][story212]) and CiCd can later scale to all 17 `.NET` repositories ([Story 2.7][story27]).

## Options considered

| Option | Auth mechanism & Free-plan fit | Effective Sonar scope | Stored secrets & expiry | Scales to 17 `.NET` repos (Story 2.7) | Main cost / risk |
| --- | --- | --- | --- | --- | --- |
| **Option A: Secretless OIDC in reusable `sonar.yml`** *(Chosen)* | GitHub Actions OIDC via SHA-pinned `SonarSource/sonarqube-auth-action` (`export-env: false`). Supported on all plans including Free for `github.com`. | Strictly `Execute Analysis` on the single bound repository project (`Hexalith_Hexalith.Builds`). | **Zero** stored secrets, 0 personal tokens, 0 member seats, ephemeral 30–120 min token. | Per-repo cryptographic isolation with zero shared secrets. | Requires `id-token: write` inside the isolated `sonar` job on `main` pushes; org toggle in `hexalith-a` must be verified live. |
| **Option B: Dedicated GitHub machine user + Sonar PAT** *(Gated fallback only)* | Automation-only GitHub machine account (zero GitHub org/repo rights) + User PAT in `main`-only `hexalith-sonar` environment (`HEXALITH_SONAR_TOKEN`). | Inherits uneditable Free-plan `Members` permissions (`Administer Issues`, `Administer Security Hotspots`) across **all** `hexalith-a` projects; requires live check that non-Owner per-user `Execute Analysis` is permitted on Free plan (disqualified if `Owners` is required). | Static PAT; automatically deleted after 60 days of inactivity unless rotated. Requires AD-7 exception. | Blocked by 5-member Free-plan cap + GitHub ToS (forces 1 shared token across 17 repos). | Broader org issue/hotspot blast radius, 1 of 5 member seats consumed, static token rotation burden. |
| **Automatic Analysis** *(Rejected)* | GitHub App built-in scan. | N/A | None | Cannot report `.NET` coverage. | Fails R8 (measured coverage required). |
| **Maintainer personal PAT** *(Rejected)* | Human Owner User PAT. | Full Org Owner across `hexalith-a`. | Static personal token. | Unacceptable blast radius. | Violates CiCd AD-7. |

## Decision

**`Hexalith.Builds` will authenticate shared SonarQube Cloud analysis on the Free plan using SonarQube Cloud Secretless Analysis (GitHub Actions OIDC) inside a dedicated reusable `sonar.yml` workflow.**

```mermaid
flowchart LR
  subgraph CALLER["builds-ci.yml (Story 2.11) / opted-in module ci.yml (Story 2.7)"]
    CI["dotnet / ci job -> ci.yml (unchanged permissions, hooks, pull-only registry)"]
    SAMPLE["sample job -> ci.yml (module-root set, never calls Sonar)"]
    SONARCALL["sonar job (needs: dotnet / ci; push to refs/heads/main only)"]
  end
  subgraph REUSABLE["Hexalith.Builds/.github/workflows/sonar.yml (minor AD-20 API)"]
    GATE["1. Gate: trusted main push, empty module-root, same-SHA dedup"]
    AUTH["2. Auth: SHA-pinned sonarqube-auth-action (export-env: false) + project/org cross-check"]
    SCAN["3. begin -> assert no token in .sonarqube/conf -> scrubbed build+test (Cobertura) -> end"]
    POLL["4. Poll CE task: record URL, gate, coverage; red gate exits 0; error/timeout fails job"]
  end
  CI --> SONARCALL
  SONARCALL --> GATE --> AUTH --> SCAN --> POLL
```

### Shared workflow and isolation contract

1. **Separate reusable workflow (`Hexalith/Hexalith.Builds/.github/workflows/sonar.yml`):** Add `sonar.yml` as a minor Builds public API (AD-10, AD-20). Leave `ci.yml` permissions (`contents: write`, `actions: write`) unchanged so `render.py` and nightly `bump-push` (AD-18) do not break during Story 2.11 and un-enrolled modules never receive `id-token: write`.
2. **Caller gating (`builds-ci.yml` for Story 2.11):** Call `./.github/workflows/sonar.yml` from a dedicated `sonar` job with `needs: dotnet` and `if: !cancelled() && github.event_name == 'push' && github.ref == 'refs/heads/main'`. Never invoke `sonar.yml` from `sample`, PRs, forks, or custom hooks.
3. **Module-agnostic interface (AD-2) and identity verification (R8):** Accept validated inputs (`organization`, `project-key` matching `^Hexalith_[A-Za-z0-9._-]+$`, `solution`, optional `sonar-region`, optional `coverage-projects`). `Github/lib/ci_sonar.py` (Python 3.12+ stdlib, `python3 -I`, AD-11) cross-checks `steps.auth.outputs.organization` and `steps.auth.outputs.project-key` against the declared inputs and fails closed on mismatch.
4. **Step-level credential hygiene (AD-7, AD-11, AD-14, NFR-9):**
   - Check out with SHA-pinned `actions/checkout`, `fetch-depth: 0`, `submodules: false`, and `persist-credentials: false`.
   - Invoke SHA-pinned `SonarSource/sonarqube-auth-action` with `export-env: false` so `SONAR_TOKEN` never enters `$GITHUB_ENV`.
   - Pass `SONAR_TOKEN` solely through step-local `env:` to `dotnet-sonarscanner begin` and `end`, never via CLI `/d:sonar.token=...` arguments. Pin `dotnet-sonarscanner` to an exact version.
   - Assert `.sonarqube/conf/` contains no token string before build, scrub `SONAR_TOKEN`, `GITHUB_TOKEN`, and `ACTIONS_ID_TOKEN_REQUEST_*` from child subprocess environments for `dotnet build` and `dotnet test`, run zero module hooks, and never upload `.sonarqube/` as an artifact.
5. **Deduplication, skip, red-gate, and failure rules (Story 2.11 R8, AD-16):**
   - **Deduplication:** Check SonarQube Cloud analysis state for `revision == github.sha` before scanning so retries do not duplicate completed `main` analyses.
   - **Skip safely (no analysis credit):** Skip non-`main`, fork, or un-enabled runs without failing the build.
   - **Red gate vs. scanner failure:** Run with `sonar.qualitygate.wait=false` and poll the Compute Engine task from `.sonarqube/out/.sonar/report-task.txt` within a bounded timeout (300 seconds default). When CE status is `SUCCESS`, record the CI run URL, analysis URL, source SHA, quality gate (`OK`/`ERROR`), and measured coverage to `$GITHUB_STEP_SUMMARY` and exit `0` so a red gate alone does not block Level 1 or releases. Fail the job on scanner errors, CE `FAILED`/`CANCELED`, missing Cobertura coverage, project mismatch, or timeout, preserving AD-16's green-CI release requirement.

### Proposed CiCd architecture amendments (Builds qualification scope)

Apply these six amendments in standalone `Hexalith.CiCd` (`architecture-cicd-2026-11-07.md`, `pipeline-stages.md`, and `docs/proposals/shared-sonar-analysis.md`), replacing the earlier *"organization analysis token"* wording on `docs/builds-sonar-qualification` (`ff5c6608`):

| CiCd AD | Approved amendment rule |
| --- | --- |
| **AD-7 (Credentials)** | Replace the Free-plan-unavailable *"organization analysis token"* wording with **SonarQube Cloud Secretless Analysis (GitHub Actions OIDC)** via SHA-pinned `SonarSource/sonarqube-auth-action` (`export-env: false`) strictly inside the isolated `sonar.yml` reusable workflow on trusted `push` to `main`. Grant `id-token: write` only to the `sonar` job (never `ci`, `restore`, or hooks). Keep legacy `SONAR_TOKEN` retired and NuGet Trusted Publishing bound exclusively to `release.yml` / `builds-release.yml` + `hexalith-release`. |
| **AD-10 (Builds API)** | Add `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml` (`workflow_call` inputs, outputs, and caller permissions) as a minor additive Builds public API. Leave `ci.yml` caller permissions unchanged. |
| **AD-12 (CI job shape)** | Keep the `ci` job unchanged; add an isolated post-CI `sonar` job (`needs: dotnet` in `builds-ci.yml`; opt-in `needs: ci` in managed `ci.yml` deferred to Story 2.7) gated strictly to trusted `push` to `refs/heads/main`. Run pinned `dotnet-sonarscanner` with Cobertura coverage, zero hooks, same-SHA deduplication, exit-0 red-gate reporting, and fail-closed scanner/CE/timeout behavior. |
| **AD-14 (Custom-action contract)** | Forbid passing `id-token: write` or Sonar credentials to any custom action or hook, and forbid custom actions from invoking Sonar scanners or calling `sonar.yml`. |
| **AD-20 (End state)** | Extend the Builds end-state `.github/workflows/` list to include `sonar.yml`. |
| **AD-21 (Onboarding)** | Retain `SONAR_TOKEN` retirement. Before Builds qualification, require organization-maintainer non-secret verification of: (1) unique project `Hexalith_Hexalith.Builds` in `hexalith-a` bound to `Hexalith/Hexalith.Builds` `main`, (2) Automatic Analysis disabled and stale `.sonarcloud.properties` comment updated, (3) *Secretless analysis for GitHub Actions* enabled in `hexalith-a`, (4) Builds project ephemeral token lifetime set ≥ scan budget (60–90 minutes), and (5) legacy pilot projects (`Hexalith.Commons`, `Hexalith.PolymorphicSerializations`) held pending owner disposition. |

## Consequences

- **Easier:** Zero long-lived Sonar secrets to store, scope, or rotate; zero AD-7 personal-token exceptions; zero Free-plan member seat consumption; clean per-repository scaling when Story 2.7 enrolls up to 17 `.NET` targets; explicit pinned `sonar.yml` caller for Story 2.12 offline verification; zero disruption to nightly `bump-push`.
- **Harder / accepted residual risks:**
  1. `ACTIONS_ID_TOKEN_REQUEST_URL` and `ACTIONS_ID_TOKEN_REQUEST_TOKEN` exist in the `sonar` job's runner context while `dotnet build` and `dotnet test` run (mitigated by `main`-only trusted execution after `ci` passes, subprocess env scrubbing, zero hooks, and NuGet Trusted Publishing's separate `release.yml` + `hexalith-release` trust boundary).
  2. Enabling secretless analysis in `hexalith-a` is an organization-level setting covering bound repositories (bounded because CiCd owns managed workflows under AD-4/AD-8 and module agents lack Workflows write under AD-7; `chatgpt-codex-connector` remains within its existing AD-7 accepted module residual).
  3. Builds must add Cobertura coverage collection for its unit test projects and increase `Hexalith_Hexalith.Builds`'s ephemeral token lifetime above the 30-minute default if scan duration exceeds 30 minutes (Builds CI timeout is 60 minutes).
- **Follow-up work created:**
  1. **Organization maintainer:** Run the live `hexalith-a` verification checklist below and record non-secret observations.
  2. **CiCd maintainer:** Update `docs/builds-sonar-qualification` (`ff5c6608`) in standalone `Hexalith.CiCd` with the six amendments above and merge after review.
  3. **Builds maintainer (Story 2.11):** Implement `sonar.yml`, `Github/lib/ci_sonar.py`, `builds-ci.yml` `sonar` job, and Builds unit coverage; publish a qualifying Builds release; record live `main` evidence.
  4. **Docs maintainer (Story 2.12):** Extend `scripts/docs_paired_check.py` to trace pinned `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml@<tag>` callers on default-branch pushes.

## Assumptions

- **[ASSUMPTION-1 — Live `hexalith-a` OIDC availability]:** `hexalith-a` on the SonarQube Cloud Free plan exposes and accepts *Enable secretless analysis for GitHub Actions* for `Hexalith_Hexalith.Builds`, and allows configuring ephemeral token lifetime ≥ Builds' scan duration. Public API calls returned HTTP 401, so the organization maintainer must verify this live before Builds implementation. If live verification disproves this assumption, revisit this record and evaluate Option B only after live-verifying non-Owner per-user `Execute Analysis` on `Hexalith_Hexalith.Builds`.
- **[ASSUMPTION-2 — Single-job OIDC isolation suffices under AD-7]:** The AD-7 careless-agent threat model accepts a single isolated `main`-only `sonar` job (with `export-env: false`, zero hooks, and scrubbed child env) rather than splitting `begin` / `build+test` / `end` across three separate GitHub Actions jobs. Revisit only if a future security review elevates the threat model to hostile committed `main` builds.

## Confirmation

Story 2.11 clears admission and qualifies only when **all** checks below have recorded non-secret evidence:

1. **Live `hexalith-a` precondition receipt (before implementation):** Unique binding for `Hexalith_Hexalith.Builds` (`main`), Automatic Analysis disabled, *Secretless analysis for GitHub Actions* enabled, and ephemeral token lifetime ≥ scan window recorded by the organization maintainer.
2. **Merged CiCd policy receipt (before release):** Updated AD-7, AD-10, AD-12, AD-14, AD-20, and AD-21 amendments merged on `Hexalith.CiCd` `main` (passing `tools/validate.py` and `tools/check_app_inventory.py`).
3. **Builds qualification receipt (Story 2.11 closure):** Immutable Builds release tag containing `sonar.yml`, passing `builds-ci.yml` on trusted `main` with exactly one completed analysis matching `github.sha`, verified CI run URL, Sonar analysis URL, quality gate, and measured coverage, plus negative/edge proof for fork skip, un-enabled skip, project mismatch, red gate (exit 0), scanner error/timeout (failed job), retry deduplication, and zero credential exposure in logs/artifacts/hooks.

## Links

- [Story 2.11 specification][story211]
- [Story 2.11 admission record (2026-12-31)][result211]
- [Story 2.12 Docs verifier specification][story212]
- [Story 2.7 CiCd rollout specification][story27]
- [Hexalith.Docs architecture spine (AD-17)][docs-ad17]
- [Hexalith.CiCd architecture spine (AD-7, AD-10, AD-12, AD-14, AD-16, AD-18, AD-20, AD-21)][cicd-spine]
- [Original CiCd Sonar proposal (superseded token model)][proposal]

[story211]: ../tickets/story-prove-shared-sonar-analysis-in-builds.md
[result211]: ../tickets/story-prove-shared-sonar-analysis-in-builds-result.md
[story212]: ../tickets/story-verify-reusable-sonar-callers-in-docs.md
[story27]: ../tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md
[docs-ad17]: ../../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md#ad-17--sonarqube-cloud-appears-only-where-cicd-delivers-it
[cicd-spine]: ../../../../../references/Hexalith.CiCd/_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md
[proposal]: ../../../../../references/Hexalith.CiCd/docs/proposals/shared-sonar-analysis.md
[render]: ../../../../../references/Hexalith.CiCd/tools/render.py
[bump-push]: ../../../../../references/Hexalith.CiCd/tools/bump_push.py
[ci-yml]: ../../../../../references/Hexalith.Builds/.github/workflows/ci.yml
[builds-ci]: ../../../../../references/Hexalith.Builds/.github/workflows/builds-ci.yml
[builds-config]: ../../../../../references/Hexalith.Builds/.github/hexalith-ci.json
[sonarprops]: ../../../../../references/Hexalith.Builds/.sonarcloud.properties
[ci-reports]: ../../../../../references/Hexalith.Builds/Github/lib/ci_reports.py
[props]: ../../../../../references/Hexalith.Builds/Props/Directory.Packages.props
