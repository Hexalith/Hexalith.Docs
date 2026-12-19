---
type: epic
title: "Keep the documentation workspace reliable"
created: 2026-12-04
parent: initiative-docs
covers: ["R67", "R68", "R69"]
sources: ["_bmad-output/initiative-docs/initiative-docs.md", "_bmad-output/initiative-docs/sprint-change-proposal-2026-11-20/sprint-change-proposal-2026-11-20.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
status: in-progress
---

# Keep the documentation workspace reliable

## Description

Contributors can rely on the planning log, installed workflow metadata and direct repository references identified in the November 20 audit.

## Outcome

The planning-write, marketplace metadata and Conversations pin repairs each satisfy the approved change proposal.

## Requirements

- R1 (parent R67): Protect the whole log transaction and test concurrent acknowledgements.
- R2 (parent R68): Reconcile the naming contract against distribution guidance and verify both IDE copies.
- R3 (parent R69): Adopt its existing reviewed repair and validate direct declarations without initializing nested modules.

## Constraints

- Never initialize nested submodules. Verify only direct declarations and recorded revisions.
- Use the existing repair and installed workflows; retain maintainer approval for upstream/version changes.

## Done when

The planning-write, marketplace metadata and Conversations pin repairs each satisfy the approved change proposal.

## Boundaries

The approved change proposal defines this epic independently of the PRD’s functional requirements.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md

## Notes

- 2026-12-04 review evidence for Preserve acknowledged planning writes (6.1). All six legacy transaction tests passed, but the installed Method Product Owner writer lost an acknowledged append during an overlapping metadata update to the same log. The authoring tools owner needs to reconcile the installed writer before acceptance.
- 2026-12-04 review evidence for Reconcile marketplace metadata (6.2). All nine local scaffold tests passed in each installed IDE copy. The authoring tools owner still reviews the distribution contract before acceptance.
- 2026-12-04 review evidence for Repair the Conversations workspace pin (6.3). The then-current pin `276c0ffc` contains reviewed repair `58b8aa36`. Read-only checks matched the direct declarations at the recorded revisions with no nested submodules initialized. Acceptance remains with the Docs owner.
- 2026-12-19 recheck at Docs `828438f`. An overlapping metadata update again lost an acknowledged append when the disposable log was reopened. The authoring tools owner still needs to fix the writer and review the marketplace naming contract despite nine passing scaffold tests in each IDE copy. The new Conversations pin `cb6e54665b737b36cc07a91fda9cdadc1dfa135e` includes the reviewed repair. All 209 gitlinks across the 19 direct reference trees matched their declarations, with zero nested submodules initialized. The Docs owner still decides acceptance for the pin repair.
- approved change proposal — _bmad-output/initiative-docs/sprint-change-proposal-2026-11-20/sprint-change-proposal-2026-11-20.md
