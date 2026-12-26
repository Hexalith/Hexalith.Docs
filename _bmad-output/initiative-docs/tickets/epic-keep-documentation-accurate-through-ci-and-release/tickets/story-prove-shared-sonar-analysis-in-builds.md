---
id: 11
type: story
title: "Prove shared Sonar analysis in Builds"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R8]
invariants: [NFR-3, NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md]
after: [6, 13]
refined: true
hitl: true
risk: medium
---

# Prove shared Sonar analysis in Builds

## Description

With CiCd policy approval and organization access, the Builds maintainer qualifies one shared scan on Builds main. CiCd and Docs receive the released caller contract and a result tied to the built revision.

## Requirements

- **R8 — Admission** IF the four policy approvals or authorized project access are absent, THEN the Builds maintainer shall withhold scanner delivery.
- **R8 — Analysis** WHEN Builds receives an authorized trusted push to `main`, the shared CI path shall analyze the built revision exactly once for the verified Builds project.
- **R8 — Result** WHEN analysis completes, the maintainer shall record the CI run, analysis URL, quality gate and measured coverage against that revision.
- **R8 — Skip** IF access is unavailable or the event comes from a fork, THEN shared CI shall skip the analysis without failing the build for that reason.
- **R8 — Failure** IF the authorized scanner errors or times out, THEN shared CI shall fail the analysis step.
- **R8 — Handoff** WHEN the shared path qualifies, the Builds maintainer shall identify the released caller contract for CiCd and the Docs verifier.

## Invariants & Boundaries

- NFR-3 — Honest claims.
- NFR-9 — Contained agent actions.
- The organization maintainer controls access. Keep credentials isolated from product code, hooks, untrusted events, logs and artifacts. Require successful CI for release. Managed enrollment stays with CiCd integration (2.7).

## Verification

| Case | Expected result | Check |
| --- | --- | --- |
| R8 · Approved Builds project | One completed analysis for the trusted commit. Both metrics match the project. | Compare source SHA, CI run, analysis URL and released implementation. |
| R8 · Red quality gate | Record the result. A red gate alone does not block Level 1. | Compare the reported gate with the actual analysis and CI conclusion. |
| R8 · Fork, no access, error or timeout | Safe skip for the first two, failed step for the others. None earns analysis credit. | Check event outcomes and isolation without collecting secret values. |
| R8 · Wrong project, stale revision, duplicate scan or PR-only result | No qualification. | Compare project and commit identities across the evidence. |

Verify: Review the [proposed policy](https://github.com/Hexalith/Hexalith.CiCd/blob/277ecbdf86d4dc1d642a3cd12b349645da9a8161/docs/proposals/shared-sonar-analysis.md) against the approved amendments before implementation. Hand the tag, commit, caller and evidence to Docs. No managed pilot is needed to verify Builds in its own CI.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-17
- scope — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md, Notes
- qualification — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md, Verification & AC Proof

## Notes

- Medium risk. Unverified results could misstate quality across all enrolled repositories.
- Sequenced after [Builds guard patch release (2.13)](story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md) so the Builds Sonar release builds on top of the patched guard without colliding on Builds CI workflows; maintainer policy and access approvals proceed in parallel.
- Unknown: Have CiCd maintainers approved the Sonar amendments to AD-7, AD-12, AD-14 and AD-21 and has the organization maintainer authorized the Builds project and isolated access?
