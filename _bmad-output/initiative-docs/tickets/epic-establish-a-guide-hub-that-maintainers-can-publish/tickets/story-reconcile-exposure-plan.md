---
ticket: 1
title: 'Story 1.1 — Reconcile exposure'
type: 'chore'
created: '2026-11-22'
status: done
baseline_revision: 'ffeade53bf39e1a65408029cb216e7902940ead4'
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Give the security maintainer a revision-bound inventory of already-public planning material and of the Docs candidate before publication. Reconcile BmadSkills originals and backups at the specified revision, count both planning folders in each of the 21 repositories and account for intervening changes. Verify secret scanning and push protection separately on all 21 and the organization community repository.

Record aggregate scope, observed control states, role and review status in the exposure record and launch ledger. The security maintainer owns the private content review, dispositions and credential-owner follow-up. The Docs maintainer can change visibility after the security disposition covers the exact publication revision.

</frozen-after-approval>

## Protection verification on 18 December 2026

- [x] Resolve the outstanding target under the owner’s authorization. Verify each protection independently on 22 targets, refresh all 21 public revisions and reconcile the [frozen inventory](../../../launch-ledger.md#protection-verification-at-1838-utc). Both protections were enabled on all 22 targets.
- [x] Record the security maintainer’s dated private disposition outside the candidate. The [final check](../../../launch-ledger.md#security-disposition-and-final-check) verified all 22 repository identities, both protections, all 21 public revisions and the exact candidate against the approved inventory. The approval excludes these notes.

## Candidate recheck on 18 December 2026

- [x] Recheck both controls across 22 targets and reconcile all 21 public tips since 14:38 UTC. The [16:37 UTC ledger entry](../../../launch-ledger.md#candidate-recheck-at-1637-utc) records the results. The [exposure review](../exposure-review.md#candidate-recheck-at-1637-utc) distinguishes changes since the cutoff from changes beyond the pins.
- [x] Verify the frozen commit, its parent, three planning changes, 19 pins and the external state-file pairs. Retain the exact revision and every parent comparison in the private handoff. These follow-up notes are outside the candidate.
- [x] Resolve the outstanding verification and refresh the inventory. The [18:38 UTC check](#protection-verification-on-18-december-2026) records the result and the remaining decision.

## Follow-up on 18 December 2026

- [x] Engineering applied the owner-authorized settings changes on two targets after checking the private record and live states. Independent authenticated GitHub reads from 14:33:05 to 14:33:16 UTC covered all 22 targets. For each control, 21 enabled, zero disabled, one unverified. Keep all target details private.
- [x] Compare public tips read from 14:33:18 to 14:33:26 UTC with the earlier December inventory. Ten revisions advanced. Across 54 commits and 65 parent comparisons, 26 paths were added, 24 changed, none removed and none changed only in history. The two folders contain 689 and 128,940 entries respectively (129,629 total). The private compressed follow-up record has SHA-256 `9211073901efb87ac99fe4664c8b27a4d271ce1af2e688fb82824d6937a71a16`.
- [x] Reconcile the [14:38 UTC cutoff](../../../launch-ledger.md#public-inventory-cutoff-at-1438-utc), including the 23 additional history-only paths.
- [x] Update the [launch ledger](../../../launch-ledger.md#exposure-reconciliation-on-18-december-2026) and [exposure review](../exposure-review.md#reconciliation-on-18-december-2026) with aggregate results and the open decision.
- [x] Prepare the local Docs candidate with three changed planning records and 19 unchanged gitlinks. Its exact SHA and final planning comparison belong in the private record outside this commit.
- [x] Verify both controls on the outstanding target. The [18:38 UTC check](#protection-verification-on-18-december-2026) covers the full set and lists the remaining human review.

## 18 December 2026 reconciliation

- [x] Check both controls independently on all 22 targets. Record the UTC observations and aggregate counts in the [launch ledger](../../../launch-ledger.md#exposure-reconciliation-on-18-december-2026). Keep repository-level evidence private.
- [x] Reconcile both planning trees since the last owner approval, including intermediate versions, changes beyond the pins and the external state-file pairs. Retain the [review evidence](../exposure-review.md#reconciliation-on-18-december-2026) outside the checkout.

## 17 December 2026 control reconciliation

This run covers live verification of both GitHub protections on the 22 launch-ledger targets, including `Hexalith/.github`. The engineering reviewer checked authenticated repository settings from 18:41:49 to 18:42:53 UTC. For **each** control, 19 targets were verified enabled, two were verified disabled, and one was unverified. The item-level evidence is recorded in the owner-only local security review record outside the public checkout. The exposure gate remains open.

- [x] Record the dated engineering verification, aggregate counts and open gate in the [launch ledger](../../../launch-ledger.md#github-protection-verification-on-17-december-2026). Preserve the revision inventory and previous dispositions.
- [x] Record the private evidence requirements and the rule for closing the gate in the [exposure review](../exposure-review.md#recheck-and-close).

## Verification

- Run `git diff --check`.

## Implementation Notes

- Reconciled both planning folders at Docs `6e184b5ef360dfebb242ecb66e4fd36d62897261`, its 19 gitlinks and external BmadSkills. The exposure review records the 123,683 pinned entries and changes since baseline. The launch ledger records the 123,709 entries on the 21 fetched public branches and the changes since the signed-off revision. Recounted 53 BmadSkills originals, each paired with one backup at the FR-32 revision.
- The project owner signed off as security maintainer on published Docs `98f268b5dc331766a39ac25e8c980c45a858a23a`. The owner subsequently approved continued public visibility for the 106 BmadSkills files and the planning changes inventoried in Docs `6bf073afae5fb321414922a435bc5d57c852d303`.
- On 22 November both settings remained unverified across all 22 targets after unsuccessful enablement requests. The December checks supersede that observation. The gate remains open.

## Review Triage Log

- Low, corrected. The 17 December table showed one unknown per control. The text now distinguishes 22 targets checked from 21 verified per control.
- Medium, corrected. Changed paths alone omit unchanged revisions. The private record requires a content review status and remediation outcome for every reviewed repository revision.

- Medium. The December time window and Docs pins alone cannot identify the public revisions beyond the pins. The ledger binds its totals to the private inventory by SHA-256 so the security maintainer can recover the exact revisions and folder counts without publishing repository-level results.
- Medium, corrected. The December ledger now records aggregate results and keeps the request diagnostics in the private evidence record.
- Medium, corrected. The exposure gate now explicitly requires reconciliation of planning changes made after the last recorded disposition.
- Medium, corrected. FR-65 requires both settings enabled on all 22 targets. A verified disabled setting keeps the gate open.
- Medium, corrected. The private closure procedure now covers removal or relocation of sensitive material and credential-owner revocation where applicable.
- Medium, corrected. The ledger records a live check across all 20 public repositories and separately reconciles the branches that advanced beyond their Docs pins.
- Medium, corrected. The private review retains each commit, parent and affected blob identity so a path changed several times receives version-level review.
- Medium, corrected. The security maintainer binds the disposition to the final SHA outside the candidate commit. The Docs maintainer compares that SHA immediately before changing visibility.
- Low, corrected. The ledger identifies the automated engineering inventory and its date separately from the security maintainer’s pending disposition.

- Medium, corrected. The history-only calculation now removes endpoint paths after deduplicating paths across commits and merge parents.
- Low, corrected. The ledger restores the preceding Docs SHA so maintainers can reproduce the two additions and two modifications.
- Medium, corrected. The review and ledger identify immediate review of public content and intermediate versions as outstanding maintainer work.
- Medium, corrected. The closure procedure now resolves all 19 gitlinks from the final Docs commit and reconciles any changed pins against the inventory.

- Medium, corrected. The ledger identifies the separate private disposition still required for the external BmadSkills inventory (FR-32).
- Low, corrected. The public-tip check and the GitHub settings check each have a UTC time.
- Low, corrected. The latest public changes show both planning-folder counts for each advancing repository.
- Medium, corrected. The exposure procedure explains how to bind the post-publication disposition to a commit and record the result.
- Medium, corrected. The ledger identifies its own pending changes as outside the inventory until committed and reconciled.

## Acceptance criteria from the v6 backlog

- Start with already-public planning content. At BmadSkills revision `c0b2171aa205`, reconcile the 53 original state files and 53 backups. Review `_bmad/` and `_bmad-output/` across the 21 repositories, recording the revision and count for each. Account for files added or changed before closing the review.
- Verify secret scanning and push protection for the 21 repositories and `Hexalith/.github`. Keep item-level findings, remediation and credential-owner follow-up private. Record reviewed revisions, counts, reviewer role, controls and status in the ledger. Docs visibility requires the security maintainer’s disposition for the revision proposed for publication.

## Migration notes

The original build record reported route `oneshot`. No trustworthy build baseline was recorded.
