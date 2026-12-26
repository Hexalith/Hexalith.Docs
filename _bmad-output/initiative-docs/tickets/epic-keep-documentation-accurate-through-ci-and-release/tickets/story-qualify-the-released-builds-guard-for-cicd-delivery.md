---
id: 10
type: story
title: "Qualify the released Builds guard for CiCd delivery"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R2, R11]
invariants: [NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md]
after: [6, 13]
refined: true
hitl: true
risk: medium
---

# Qualify the released Builds guard for CiCd delivery

## Description

The Builds maintainer identifies the patched guard release above `v6.24.2` produced by Story 2.13 that enforces the planning ID ban and exact revision approvals. Independent qualification verifies that release before CiCd guard delivery (2.14) and CiCd integration (2.7) select it for managed delivery.

## Requirements

- **R11 — Release** WHEN proposing a release to CiCd, the Builds maintainer shall identify the immutable tag commit with successful CI and release evidence.
- **R2 — Commit lint** IF a subject or scope contains a planning ID, THEN the released guard shall reject the commit.
- **R2 — Protected files** IF a protected edit lacks approval for its repository and exact commit in the accepted CiCd delivery, THEN the released guard shall block the edit before product checks.
- **R2 — Restore** WHEN restore repairs an owned marker, the guard shall require approval of the resulting commit through a subsequent delivery.
- **R11 — Handoff** IF the selected release cannot read the accepted approval format, THEN the Builds maintainer shall withhold that release from the policy rollout.

## Invariants & Boundaries

- NFR-9 — Contained agent actions.
- Use released Builds artifacts and isolated delivery fixtures. CiCd verifies maintainer authority. Live managed delivery of the qualified guard stays with CiCd guard delivery (2.14) and CiCd integration (2.7). No new release or protected edit is authorized here.

## Verification

| Case | Expected result | Check |
| --- | --- | --- |
| R11 · Tagged guard and approval reader | Both use the same release. The reader accepts a valid record and rejects malformed evidence. | Resolve the tag and match hosted CI, release and local replay. |
| R2 · Story, epic, FR, NFR, UJ or SM identifiers | Both subject and scope fail. Ordinary versions pass. Existing skip prohibitions hold. | Compare local and hosted guard results on controlled histories. |
| R2 · Add, change or remove an entry point or dev container | Only a verified matching approval satisfies the approval check. Stale, foreign, self-issued and missing evidence fail. | Replay the three entry points, root container file and container directory, including changes outside markers. |
| R2 · Marker repair | Foreign bytes survive. The repair stays blocked until its own approval reaches the accepted ref. | Compare the original, repaired and second delivery fixtures at the same module SHA. |

Verify: Start with the [26 December rollout dependencies](../epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-26-december-2026) once [Story 2.13](story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md) publishes a Builds patch release above `v6.24.2`. Record which tagged paths passed and their CI links, replaying all three previously reproduced bypasses (multi-external-parent merge, restore-laundered bundled `main` violation, and case-variant protected paths) on the new tag. Confirm packaged CLI verifiers still load the embedded approval reader outside a checkout.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-11 and AD-12
- qualification — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md, Revisions and decisions
- prior run — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md, Reproduced blocking defects in v6.24.1 (and v6.24.2)

## Notes

- Medium risk. A false approval could affect every managed repository.
- Blocked on 2026-12-25: `v6.24.0`, `v6.24.1`, and `v6.24.2` are withheld due to three reproduced guard bypasses; re-qualification waits for the patched release from [Story 2.13](story-fix-reproduced-builds-guard-bypasses-and-publish-patch-release.md).
