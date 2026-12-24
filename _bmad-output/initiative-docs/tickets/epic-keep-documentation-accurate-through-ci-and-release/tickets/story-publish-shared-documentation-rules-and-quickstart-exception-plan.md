---
title: 'Publish shared documentation rules and quickstart exception in AI.Tools'
type: feature
ticket: 8
created: '2026-12-20'
status: in-progress
baseline_revision: 'ee4044af845a4cb8cfb6b44f30dc094c501bfcee'
route: full
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - _bmad-output/initiative-docs/launch-ledger.md
  - docs/documentation-standard.md
  - scripts/adr-report-identical-bmad-context-blocks.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R15, R16, R17, R18, R19, NFR-5, NFR-9

**Problem:** An agent cannot reach the rules at the current pin. A fresh clone can stop a newcomer before the first result.

**Approach:** Prepare one shared baseline in AI.Tools and verify its adoption in Docs against the [five findings and acceptance cases](story-publish-shared-documentation-rules-and-quickstart-exception.md#verification).

## Boundaries & Constraints

**Always:** R15, R16, R17, R18, R19 apply in both repositories. Preserve NFR-5 catalog authority and NFR-9 maintainer control. Use separate owner checkouts and preserve managed blocks byte for byte.

**Never:** Edit dependency content, change registry approvals, roll out to other modules or close Gate 7. Leave the Builds release (2.6) open and CiCd delivery (2.7) blocked.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- | --- |
| R15, NFR-5 | Standard | 16 rows | AI.Tools shall restate each shared rule under its catalog ID | Reject unknown IDs |
| R16 | Six entry points | Direct pins available | Each shall reach the same topical file through the baseline | Detect a broken chain even with matching entry points |
| R17 | Entire file | 100 lines | Docs shall accept the file | Fail line 101 including a final blank |
| R18 | Categories | Architecture term | AI.Tools shall map domain module to business module | Require technical module too |
| R19, NFR-9 | Fresh clone | README prompt | The agent shall follow contained steps to the first result | Stop on missing baseline for contributor work |
| R16, NFR-9 | Adoption | Authorized merged revision | Docs shall match the canonical text outside managed blocks | Fail drift and damaged markers. Retain one identical context report |

</frozen-after-approval>

## Code Map

- `../aitools/` owns shared text. [AI.Tools PR #6](https://github.com/Hexalith/Hexalith.AI.Tools/pull/6) published the shared instructions. Preserve CRLF before the CiCd block and the block's original bytes.
- `scripts/verify_agent_rules.py` compares stripped entry points and follows visible topical links. Count physical lines before normalization. `scripts/registry_sources.py` resolves direct gitlinks from Docs HEAD.

## Tasks & Acceptance

- [x] `../aitools/hexalith-docs-instructions.md` and `../aitools/hexalith-llm-instructions.md` — restate the catalog concisely, link locally and explain both vocabularies.
- [x] `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` in AI.Tools and Docs — prepare synchronized maintainer changes. Preserve contributor safeguards, exact prompt opener, Docs CRLF and context.
- [x] `scripts/verify_agent_rules.py`, `scripts/tests/test_verify_agent_rules.py` — cover the line boundary and shared baseline reachability. Reuse existing link and marker checks.
- [x] `references/Hexalith.AI.Tools` and `_bmad-output/initiative-docs/launch-ledger.md` — rehearse adoption in disposable copies with inventory reset and run the story matrix.
- [x] AI.Tools merged the shared files into `main` on 20 December 2026.
- [x] Docs adopts the authorized merge and reconciles the inventory and forecast in the same change.
- [ ] Record the two actual commit identities and clean committed results in subsequent evidence.

**Acceptance Criteria:**
- R16 — If publication, approval or committed proof is missing, the story shall remain open.

## Implementation Notes

On 24 December 2026 the Docs maintainer authorized adoption of AI.Tools `37d6c3dcd2ee7a4fdb60f5e6fc214cd920c8c361`, inventory reconciliation, local commit and verification. The merged object matches the standalone AI.Tools checkout’s recorded `origin/main`. Both AI.Tools and Docs await inventory review.

AI.Tools merged PR #6 at 21:33:54 UTC on 20 December 2026. The published revision [`37d6c3dcd2ee7a4fdb60f5e6fc214cd920c8c361`](https://github.com/Hexalith/Hexalith.AI.Tools/commit/37d6c3dcd2ee7a4fdb60f5e6fc214cd920c8c361) has the same tree as the tested PR head. It replaces the previous Docs pin `7a3614d04561da0da044d9b26eff6011333880e7`.

The AI.Tools working copy started at `1bd8f7455bb651b8e0ce0de42f44548340189822`. Its instruction files matched the upstream rehearsal base. The 87-line file covers all 16 catalog IDs. A fresh Docs clone without submodules reached the README’s system overview and followed a command through EventStore to a projection. Contributor edits still require the missing baseline. This is a local walkthrough only.

All 171 Docs tests and 7 AI.Tools tests passed locally. The source audit validated 21 repositories with Docs pending. The [committed agent check](story-publish-shared-documentation-rules-and-quickstart-exception.md#verification) against the original pin still exits 1 with six failures and two reports across both repositories. The working Docs check against that pin now reports three canonical differences and one context advisory.

### Local checks after review

All **172 Docs tests** and **7 AI.Tools tests** passed. The paired checks found no issues in the working tree or at Docs HEAD. The unchanged committed pin reproduced all eight original findings byte for byte.

### Rehearsal with the merged AI.Tools revision

Before authorization, only a disposable Docs checkout adopted the merged revision. Both story commands exited 0. AI.Tools had no findings. Docs retained one advisory for identical context blocks. All six paths reached the same rules, and the CiCd and Docs context blocks matched their pre-change bytes. The paired check passed. The source audit validated 21 repositories with AI.Tools and Docs pending in the disposable ledger. All 171 isolated tests passed. The working checkout includes one additional test from the open Builds work. Gate 7 stays open.

Before closing the implementation, verify the exact gitlink and run the [two checks](story-publish-shared-documentation-rules-and-quickstart-exception.md#verification) on a clean Docs commit. Compare all three entry points in each repository and check managed blocks separately. Record both actual SHAs, authorization and results in a subsequent record.

## Plan Change Log

## Review Triage Log

Quick review identified three medium issues and one false finding.

| Finding | Verdict | Action and evidence |
| --- | --- | --- |
| Root baseline in Docs | Medium, patch | A root copy without a link bypassed the pinned instructions. Flag the shadowing file. |
| Unused reference | Medium, patch | A reference title containing the required filename passed with the wrong visible path. Ignore definitions. |
| Context whitespace | Medium, defer | The existing checker normalized a one-file trailing space away. [Track the reader and comparison fix](../../../deferred-work.md) separately. Compare the original bytes during adoption. |
| Writing guidance | False, reject | PRD §6 NFR-1 specifies second person, sentence case and numbered steps. §4.8 explicitly requires writing style. These guidelines introduce no new catalog ID or failing check. |

## Verification

- AI.Tools — `run-with-temp python3 -B -m unittest discover -s tests` and compare every managed block.
- Docs — `run-with-temp python3 -B -m unittest discover -s scripts/tests`, then both [committed checks](story-publish-shared-documentation-rules-and-quickstart-exception.md#verification). Compare all 16 IDs and verify only the identical context report survives across the two selected repositories.
- Exercise the README path without submodules and the six instruction paths with direct pins. Keep candidate evidence separate from acceptance.
