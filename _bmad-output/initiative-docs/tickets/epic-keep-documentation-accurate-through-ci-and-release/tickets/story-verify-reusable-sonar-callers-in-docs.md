---
id: 12
type: story
title: "Verify reusable Sonar callers in Docs"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R6, R7, R8, R9]
invariants: [NFR-3, NFR-5]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md, _bmad-output/initiative-docs/deferred-work.md, docs/documentation-standard.md]
after: [4, 9, 11]
refined: true
hitl: false
risk: medium
---

# Verify reusable Sonar callers in Docs

## Description

Docs reviewers can trace Sonar badges through the reusable Builds workflow to the intended project on main. The paired check flags unsupported claims before the CiCd rollout review.

## Requirements

- **R8 — Caller** WHEN a module invokes the approved shared release on a default-branch push, the paired Docs check shall trace the pinned caller to that release's analysis for the module.
- **R9 — Conditions** IF the job or step cannot run on that push, THEN the paired check shall withhold analysis credit.
- **R7 — Identity** IF a badge image or destination names a different project from the registry key, THEN the paired check shall report a badge finding.
- **R6 — Metrics** IF a Sonar badge uses a metric other than `alert_status` or `coverage`, THEN the paired check shall report a badge finding.
- **R9 — Evidence** IF the release, analysis path or registry key cannot be verified, THEN the paired check shall reject the Sonar badge.

## Invariants & Boundaries

- NFR-3 — Honest claims.
- NFR-5 — One source per rule.
- Use the released contract from shared Builds analysis (2.11) with pinned offline fixtures. Preserve valid direct scans, the badge limit and the ban on badge suppressions. No duplicate scanner, real key change, enrollment or public badge here.

## Verification

| Case | Expected result | Check |
| --- | --- | --- |
| R6, R7, R8 · Released reusable caller, matching key and both metrics | Neither valid badge produces a finding. | Run paired checks against the release fixture and compare with a valid direct scan. |
| R8, R9 · Unrelated caller, unresolved pin or PR-only job or step | Badge fails even when the workflow also declares a push trigger. | Change one input at a time in the offline fixture. |
| R6, R7, R9 · Missing key, wrong project, wrong link or unsupported metric | Each produces an unsuppressible `D-BADGE` finding. | Compare warning and fail results with an attempted suppression. |

Verify: Run `run-with-temp python3 -m unittest discover -s scripts/tests -p test_docs_paired_check.py`. During CiCd integration (2.7), compare the delivered caller with the same-revision live analysis before admitting a badge. Offline fixtures alone cannot satisfy that gate.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-6 and AD-17
- verification limits — _bmad-output/initiative-docs/deferred-work.md, default-branch scan conditions
- qualification — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md, Verification & AC Proof
- catalog — docs/documentation-standard.md, D-BADGE

## Notes

- Medium risk. A false match could admit unsupported public badges.
- Story 2.11 handoff: released caller contract is Hexalith/Hexalith.Builds/.github/workflows/sonar.yml@v6.28.1 (53d21932) with required inputs organization, project-key, solution; optional sonar-region, job-timeout-minutes (45), enabled (true); caller permissions contents: read and id-token: write; no outputs/secrets; enabled: false/fork/non-main skip non-credit.
