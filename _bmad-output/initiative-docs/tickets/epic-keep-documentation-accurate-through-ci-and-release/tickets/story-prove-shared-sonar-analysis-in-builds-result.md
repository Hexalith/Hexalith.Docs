---
title: "Prove shared Sonar analysis in Builds"
ticket: 11
status: blocked
interactive: true
review: "medium"
baseline_revision: "dc42ce3b330d26add5066796d708c8e69dadf402"
blocked_at: "2027-01-02"
blocked_reason: "Free-plan OIDC authentication via reusable sonar.yml approved on 2027-01-02. Await live hexalith-a OIDC/binding/Automatic-Analysis verification and merged CiCd AD-7/10/12/14/20/21 amendments before Builds implementation."
---

# Builds admission on 31 December 2026

The maintainer approved the four CiCd amendments and isolated access for
Hexalith.Builds on 31 December 2026, then confirmed that provisioning or
verification remains pending. Withhold the scanner under
[R8](story-prove-shared-sonar-analysis-in-builds.md#requirements).
No release qualifies for the Docs verifier.

| Owner | Decision and scope | Evidence reviewed |
| --- | --- | --- |
| CiCd maintainer | Approved AD-7, AD-12, AD-14 and AD-21 for Builds qualification only. No managed enrollment, registry change or badge approval. | Applied the reviewed amendments locally against the [CiCd policy baseline](https://github.com/Hexalith/Hexalith.CiCd/tree/33d284fc629d55a2d4e1b0f397afad559a03a40d). The [CiCd policy commit](https://github.com/Hexalith/Hexalith.CiCd/commit/ff5c6608540294088950095d6ddd189cf745fcb6) is on `docs/builds-sonar-qualification` pending integration. |
| Organization maintainer | Authorized isolated access for Builds only. Verify a single project bound to Builds and its main branch, confirm reuse, exclude competing automatic analysis and verify the restricted access path. Record non-secret evidence. | The [historical PR check](https://github.com/Hexalith/Hexalith.Builds/runs/121141289630) points to [Hexalith_Hexalith.Builds](https://sonarcloud.io/dashboard?id=Hexalith_Hexalith.Builds) in `hexalith-a`. Public metadata cannot confirm permissions or uniqueness. |

The [original proposal](https://github.com/Hexalith/Hexalith.CiCd/blob/277ecbdf86d4dc1d642a3cd12b349645da9a8161/docs/proposals/shared-sonar-analysis.md)
and the CiCd baseline share blob `6d8f0eddbc261f0e38cbc2501a504696926a8d14`.
The separate uncommitted draft reviewed before approval had content ID
`27c79479765c1a7dd4f9299dc16fb7c43e5657c4` from `git hash-object`.
The approved architecture and stages patch has SHA-256 `c79b645b25df8bbdc04c972b8bac2d8f95b56b3c05d1ce70e32b03bee2949d63`.
The published CiCd branch contains the following files.

| File | Blob after approval |
| --- | --- |
| `architecture-cicd-2026-11-07.md` | `09ab70217f48a314d0aaf4fcb2c9d6b19d01c0b0` |
| `pipeline-stages.md` | `48e4fffa365532c6aae0c3c7ed0712f6e2246707` |
| `docs/proposals/shared-sonar-analysis.md` | `28eed579c597ac49790c7c9227066cbd50a0e13a` |

The [Builds caller](https://github.com/Hexalith/Hexalith.Builds/blob/a075c39633016a6fd249d6afef4a844c9b009f50/.github/workflows/builds-ci.yml#L25-L46)
calls shared CI twice. Qualify only the root invocation. Exclude the sample
and check that retries cannot duplicate the scan.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R8 — Admission | CiCd architecture lines 228, 340, 382 and 609, `pipeline-stages.md:52` | Verified patch digest and `git apply --reverse --check`. Checked Builds Actions metadata for repository, organization and environment scopes. | All four amendments applied locally. No identifiable provisioned Sonar path. The maintainer confirmed the remaining hold. |
| R8 — Analysis | Builds `builds-ci.yml:25` | [Push run 52967205394](https://github.com/Hexalith/Hexalith.Builds/actions/runs/52967205394) and job metadata | CI passed at v6.27.2 without a qualifying scan. Exactly once NOT VERIFIED. |
| R8 — Result | Builds `ci.yml:29` | [Latest public analysis](https://sonarcloud.io/api/project_analyses/search?project=Hexalith_Hexalith.Builds&ps=1) and `git merge-base --is-ancestor` | The 18 November revision `08dc4d27` predates the run. Matching gate and coverage NOT VERIFIED. |
| R8 — Skip | Story line 26 | No dispatch | Fork and missing-access behavior NOT VERIFIED. |
| R8 — Failure | Story line 27 | No dispatch | Authorized error and timeout behavior NOT VERIFIED. |
| R8 — Handoff | Story line 28 | Compared the [release](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.2) with the run | Caller qualification NOT VERIFIED. Withhold handoff. |
| R8 · Approved Builds project | Story line 40 | Public `GET /api/projects/search?organization=hexalith-a&q=Hexalith.Builds` | HTTP 401. Project uniqueness and operational access NOT VERIFIED. |
| R8 · Red quality gate | Story line 41 | No matching analysis | NOT VERIFIED. Record a completed red gate separately from scanner failure. |
| R8 · Fork, no access, error or timeout | Story line 42 | No scanner execution | NOT VERIFIED. No credit for skips or failures. |
| R8 · Wrong project, stale revision, duplicate scan or PR-only result | Story line 43 | Compared PR 136 and the public main revision with the release | Excluded PR-only and stale evidence. Wrong-project and duplicate rejection NOT VERIFIED. |
| NFR-3 | Docs `docs/module-registry.json:153` | Checked the Builds row | Key remains null. No metrics credited. |
| NFR-9 | Story line 34 | Reviewed scoped changes and public metadata | No credential retrieval, workflow edits or enrollment. Runtime isolation NOT VERIFIED. |

## Review

Independent medium review covered the proposal, amendments, caller,
reusable workflow and this record. Review clarified the distinction
between the tracked proposal and the local draft. No rejected findings.
The reviewer could not verify live service state from the diff. The
public observations above establish historical identity only.

The approved policy changes affect documentation only. CiCd render
parity passed. The pinned documentation checker
returned identical findings on comparable local exports before and after
the proposal change. Docs passed registry validation, the committed paired
check and all 189 tests.

## Free-plan authentication decision on 2 January 2027

Because SonarQube Cloud Scoped Organization Tokens require Team/Enterprise
plans, the maintainer confirmed [Option A — Secretless Analysis (GitHub Actions OIDC) via a dedicated reusable `sonar.yml` workflow](../decision-record-sonar-free-plan-auth/decision-record-sonar-free-plan-auth.md)
on 2 January 2027 (and documented the dedicated technical account PAT only as
a gated fallback, noting Free-plan `Members` org-wide issue/hotspot scope,
the 5-member seat cap, and 60-day PAT inactivity deletion).

- **Scope unchanged:** Builds qualification only (Story 2.11). Managed module
  enrollment, registry `sonarKey` updates, and public badges stay withheld.
- **Boundary preserved:** Keeping Sonar in a separate reusable
  `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml` workflow leaves
  `ci.yml` permissions unchanged (preserving AD-18 nightly `bump-push` and
  AD-14 hook isolation) and gives Story 2.12 a clean pinned caller contract.
- **Remaining hold before implementation:**
  1. Organization maintainer records live non-secret verification in `hexalith-a`
     (unique `Hexalith_Hexalith.Builds` `main` binding, Automatic Analysis
     disabled, *Secretless analysis for GitHub Actions* enabled, and Builds
     project ephemeral token lifetime ≥ scan budget).
  2. CiCd maintainer updates and merges the amended AD-7, AD-10, AD-12, AD-14,
     AD-20, and AD-21 text in standalone `Hexalith.CiCd` (replacing the
     organization-token wording on `docs/builds-sonar-qualification`).
  3. All live R8 verification rows above remain `NOT VERIFIED` until Builds
     implements, releases, and qualifies one trusted `main` scan.
