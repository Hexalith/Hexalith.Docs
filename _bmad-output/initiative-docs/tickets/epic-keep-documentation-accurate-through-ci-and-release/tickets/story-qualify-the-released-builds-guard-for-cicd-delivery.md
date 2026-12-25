---
id: 10
type: story
title: "Qualify the released Builds guard for CiCd delivery"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R2, R11]
invariants: [NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md]
after: [6]
refined: true
hitl: true
risk: medium
---

# Qualify the released Builds guard for CiCd delivery

## Description

The Builds maintainer identifies a released guard that enforces the planning ID ban and exact revision approvals. CiCd can verify that release before selecting it for managed delivery.

## Requirements

- **R11 — Release** WHEN proposing a release to CiCd, the Builds maintainer shall identify the immutable tag commit with successful CI and release evidence.
- **R2 — Commit lint** IF a subject or scope contains a planning ID, THEN the released guard shall reject the commit.
- **R2 — Protected files** IF a protected edit lacks approval for its repository and exact commit in the accepted CiCd delivery, THEN the released guard shall block the edit before product checks.
- **R2 — Restore** WHEN restore repairs an owned marker, the guard shall require approval of the resulting commit through a subsequent delivery.
- **R11 — Handoff** IF the selected release cannot read the accepted approval format, THEN the Builds maintainer shall withhold that release from the policy rollout.

## Invariants & Boundaries

- NFR-9 — Contained agent actions.
- Use released Builds artifacts and isolated delivery fixtures. CiCd verifies maintainer authority. Live managed delivery and approvals stay with CiCd integration (2.7). No new release or protected edit is authorized here.

## Verification

| Case | Expected result | Check |
| --- | --- | --- |
| R11 · Tagged guard and approval reader | Both use the same release. The reader accepts a valid record and rejects malformed evidence. | Resolve the tag and match hosted CI, release and local replay. |
| R2 · Story, epic, FR, NFR, UJ or SM identifiers | Both subject and scope fail. Ordinary versions pass. Existing skip prohibitions hold. | Compare local and hosted guard results on controlled histories. |
| R2 · Add, change or remove an entry point or dev container | Only a verified matching approval satisfies the approval check. Stale, foreign, self-issued and missing evidence fail. | Replay the three entry points, root container file and container directory, including changes outside markers. |
| R2 · Marker repair | Foreign bytes survive. The repair stays blocked until its own approval reaches the accepted ref. | Compare the original, repaired and second delivery fixtures at the same module SHA. |

Verify: Start with the [released guard](../epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-25-december-2026). Record which tagged paths passed and their CI links. If using the packaged CLI verifier, check that it loads its approval reader outside the checkout. The [packaging correction](https://github.com/Hexalith/Hexalith.Builds/commit/c47e40fbe2c0e639aa8ff61b6cebbcb6183a36d2) postdates v6.24.0.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-11 and AD-12
- qualification — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de-result.md, Revisions and decisions

## Notes

- Medium risk. A false approval could affect every managed repository.
