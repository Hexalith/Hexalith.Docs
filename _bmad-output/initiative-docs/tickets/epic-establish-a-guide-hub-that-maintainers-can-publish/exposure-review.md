# Publication exposure review

**20 December 2026.** The [Docs authorization and security disposition](../../launch-ledger.md#continued-visibility-on-20-december-2026) close continued visibility review for Docs `ee4044af845a4cb8cfb6b44f30dc094c501bfcee` only. The private review covers the [19 December interval](../../launch-ledger.md#continued-visibility-review-on-19-december-2026) and intervening versions through the 18:32 UTC inventory. Verify each private record against the ledger digest before use. Reconcile any subsequent candidate separately.

**18 December 2026.** The security maintainer approved the exact Docs candidate and reviewed inventory in a dated private record. The [final verification](../../launch-ledger.md#security-disposition-and-final-check) matched all 21 public revisions and both controls on all 22 targets. This closes the exposure review for that candidate. The earlier open results below describe the checks before approval.

**22 November 2026.** The project owner, acting as security maintainer, signed off on published Docs commit `98f268b5dc331766a39ac25e8c980c45a858a23a`. Docs was private during the original inventory of 20 public repositories and Docs. Each disposition, remediation decision and credential-owner follow-up belongs in the private review record. The launch ledger identifies the inventoried revisions, aggregate results for both GitHub protections and the publication decision. [Launch ledger](../../launch-ledger.md#exposure-review-on-22-november-2026)

## BmadSkills state files

At `c0b2171aa205ba2743413a7e61732a16762d4b8b`, the complete Git tree under `skills/reports/` contains **53 originals and 53 backups**. Each of the 53 original-file directories also contains one backup in its subtree. The public `main` ref still pointed to that revision on 22 November. On that date the project owner approved all 106 inventoried files to remain public. The private FR-32 record binds that decision to each inventoried path and blob.

In the approved private review workspace, enumerate the tree with `git ls-tree -rz --full-tree REVISION -- skills/reports`. Select blobs whose basename is exactly `.claude.json` or starts with `.claude.json.backup`. Match each path and blob identifier to its private disposition and reviewer role. If the branch advances, account for intervening versions, additions and removals before closing FR-32. The security maintainer decides remediation and any history action, and confirms credential-owner follow-up privately.

## Planning folders

The table compares the 20 November baseline with Docs `6e184b5ef360dfebb242ecb66e4fd36d62897261`, its 19 recorded gitlinks and the FR-32 BmadSkills revision. The two folder columns count tracked leaf entries at those revisions. A zero means the folder was enumerated and contained no entries. The launch ledger gives the full revision and the separate public `main` count for each repository. [Revision inventory](../../launch-ledger.md#exposure-review-on-22-november-2026)

“Added”, “changed” and “removed” compare paths and Git object IDs or modes at the two endpoints. A rename counts as a removal and an addition. “History only” counts distinct additional paths touched between those revisions that appear identical or absent at both endpoints. A path can have several intermediate versions. The security maintainer must review intermediate versions even when the path also appears in an endpoint column. The ledger also reconciles the 17 public branches ahead of these pins. [Post-publication reconciliation](../../launch-ledger.md#post-publication-reconciliation)

| Repository | Baseline revision | Baseline entries | `_bmad/` | `_bmad-output/` | Added | Changed | Removed | History only |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hexalith.AI.Tools | `2a1784bec7d249d815cbd166e01b29fd9ad1f451` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hexalith.Agents | `887ae0f4e85415b9e4bb2db4dc23bd80797b84df` | 11288 | 28 | 11292 | 32 | 16 | 0 | 0 |
| Hexalith.BmadSkills | `c0b2171aa205ba2743413a7e61732a16762d4b8b` | 28 | 24 | 4 | 0 | 0 | 0 | 0 |
| Hexalith.Builds | `6b6eb4eec1b9c718e4d3581fdcbe77f8b09907f1` | 574 | 0 | 574 | 0 | 0 | 0 | 0 |
| Hexalith.ChatBot | `ddd385ec6b37a7bb6362cdc66cb3a1a0def935d3` | 609 | 37 | 573 | 2 | 16 | 1 | 0 |
| Hexalith.CiCd | `d868b8270003db4bd443da59b0d8a260508c6182` | 4656 | 28 | 4729 | 118 | 22 | 17 | 0 |
| Hexalith.Commons | `cb53158b77707794560d4589844fd18189d5b8b4` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hexalith.Conversations | `58b8aa365efef02deb53b941f901a6f4c83cb1ed` | 935 | 252 | 692 | 9 | 10 | 0 | 0 |
| Hexalith.EventStore | `c426b454a44a0167d400693997b7cda36028dfbb` | 818 | 43 | 804 | 29 | 13 | 0 | 0 |
| Hexalith.Folders | `97e04cafb4c2e11bbe4cfbd6d50856b940cd7376` | 11439 | 40 | 11410 | 11 | 11 | 0 | 0 |
| Hexalith.FrontComposer | `93171f26494a69b57572e76cbd866cdd5ef51447` | 693 | 41 | 689 | 37 | 28 | 0 | 0 |
| Hexalith.McpCli | `ac34ea908d2817738a174d4b47c6fbdcac898efa` | 17930 | 27 | 17928 | 25 | 11 | 0 | 0 |
| Hexalith.Memories | `4aa7f59bea22281672a916c6043e10e61eaa69f2` | 1059 | 52 | 1032 | 25 | 8 | 0 | 0 |
| Hexalith.Parties | `39ecdc0fafe3797503333a3657284aeabedd0821` | 10004 | 44 | 9984 | 24 | 12 | 0 | 0 |
| Hexalith.Platform | `b0159ad4cd9635b000379e83526f0910225e2a26` | 23102 | 26 | 23139 | 63 | 20 | 0 | 2606 |
| Hexalith.PolymorphicSerializations | `df1a0e5c21ac97d3519fd5acd3059aa3f63f656a` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hexalith.Projects | `b22f615eed36ccc1a1d8414bc335ae7f99d5ba27` | 21528 | 42 | 21494 | 8 | 16 | 0 | 0 |
| Hexalith.Tenants | `929bac5a9881213b05ddeefc0e2ebd5b0327d819` | 3797 | 44 | 3787 | 34 | 8 | 0 | 0 |
| Hexalith.Timesheets | `91bac81ca05fbb328f6d8a5563152f1377e468ca` | 5293 | 31 | 5272 | 10 | 8 | 0 | 0 |
| Hexalith.Works | `e4511b19482e0be618b0a41fc0a3aa1f1b67ba4a` | 9436 | 28 | 9416 | 8 | 13 | 0 | 0 |
| Hexalith.Docs | `820c821e2d67ea84c7b18f820100b068722662e6` | 45 | 29 | 48 | 32 | 6 | 0 | 0 |
| **Total** | | **123234** | **816** | **122867** | **467** | **218** | **18** | **2606** |

## Reconciliation on 18 December 2026

**Gate open.** Engineering used local Git history and the [observations in the launch ledger](../../launch-ledger.md#exposure-reconciliation-on-18-december-2026). The November approvals retain their original scope. The external check confirmed 53 originals, each with a distinct backup, at the approved revision.

### Initial check at 12:45 UTC

Both comparisons start Docs at the November follow-up commit approved by the owner. For the other repositories, engineering used that commit’s 19 gitlinks and the external revision for the pinned comparison, and the public revisions in its ledger for the public comparison. Across the 21 repositories, the two planning trees grew from 123,683 to 129,556 entries at the committed baseline and from 123,709 to 129,603 at the observed public tips.

Engineering verified ancestry and compared every commit with each parent. For two observed tips, supplied GitHub metadata verified identical scoped trees against the sole parent. The pinned comparison found 457 history-only paths and the public comparison found 448. Comparing the committed baseline directly with observed tips found 62 additions, 57 changes, 15 removals and 1,713 history-only paths. Each range excludes its own endpoint changes from the history-only count, so these counts cannot be added.

For each control across 22 targets, engineering verified 19 enabled and two disabled. One result remained unverified.

### Follow-up at 14:33 UTC

After owner-authorized changes on two targets, engineering checked secret scanning and push protection independently across all 22 targets using authenticated GitHub reads from 14:33:05 to 14:33:16 UTC. Each control had 21 verified enabled, zero verified disabled and one unverified.

Ten of the 21 public tips observed from 14:33:18 to 14:33:26 UTC advanced since the 12:45 UTC inventory. The 54 commits and 65 parent comparisons yielded 26 added paths, 24 changed, zero removed and zero history-only paths. The total rose from 129,603 to 129,629 entries (689 in `_bmad/` and 128,940 in `_bmad-output/`).

At the [14:38 UTC cutoff](../../launch-ledger.md#public-inventory-cutoff-at-1438-utc), five more public tips had advanced since the follow-up. The folder totals were unchanged. Include the 10 changed paths and 23 history-only paths from this interval in the private review.

The owner-only evidence outside the checkout retains both folder counts per revision and each affected version for private review. The security maintainer must review already-public content and intervening versions immediately, including versions later replaced or removed, and handle dispositions and credential-owner follow-up privately. Final sign-off remains pending.

### Candidate recheck at 16:37 UTC

Engineering verified the three December archive digests and the frozen Docs commit against the private candidate record. Public Docs remained at its parent. The candidate changed three planning records, retained 37 entries in `_bmad/` and 76 in `_bmad-output/`, and preserved all 19 gitlinks. Engineering reverified the 53 original and backup pairs at the unchanged external revision.

The [16:37 UTC ledger entry](../../launch-ledger.md#candidate-recheck-at-1637-utc) covers the public changes since 14:38 UTC. Separately, comparing the candidate’s 19 gitlinks to the corresponding public tips yielded 111 additions, 75 modifications, 15 removals and 1,712 history-only paths across 489 commits and 582 parent comparisons. These ranges overlap the cutoff comparison. Review every version privately, including intermediate versions of paths that also changed at the endpoints.

**Gate open.** One result for each control remains unverified. The private handoff identifies the owner action and the exact candidate. The security maintainer’s review and dated disposition are pending. This follow-up is outside that candidate.

### Protection verification at 18:38 UTC

Engineering [verified both controls on all 22 targets](../../launch-ledger.md#protection-verification-at-1838-utc) and checked all 21 public tips. The frozen Docs candidate still changes three planning records, with 37 entries in `_bmad/` and 76 in `_bmad-output/`. All 19 gitlinks and the 53 original and backup pairs matched the earlier inventory.

Comparing the 19 pins with their public tips yielded 112 additions, 79 modifications, 15 removals and 1,712 history-only paths across 515 commits and 609 parent comparisons. This range overlaps the ledger’s interval. The private handoff links the earlier inventories and includes a consolidated register of revisions, parent comparisons and affected versions.

**Gate open.** The security maintainer still owns the content review, remediation decisions and dated disposition. Refresh all controls and tips immediately before closure and reconcile any changes.

### Recheck and close

Before decompressing each private record, verify its SHA-256 against the corresponding ledger digest for the [initial inventory](../../launch-ledger.md#initial-check-at-1245-utc), the [follow-up](../../launch-ledger.md#follow-up-at-1433-utc), the [cutoff](../../launch-ledger.md#public-inventory-cutoff-at-1438-utc), the [candidate recheck](../../launch-ledger.md#candidate-recheck-at-1637-utc), the [18:27 check](../../launch-ledger.md#sign-off-check-at-1827-utc) or the [18:38 check](../../launch-ledger.md#protection-verification-at-1838-utc). Resolve the revisions for all 21 repositories from these records and check the counts for both planning folders at each endpoint.

The security maintainer must privately record the review status and remediation outcome for every reviewed repository revision, including unchanged revisions and those with no planning changes.

1. In each owning repository, resolve the ledger and baseline SHAs. Use `git ls-tree -rz --full-tree REVISION -- _bmad _bmad-output` at each endpoint. Compare the two trees with `git diff --no-renames --name-status -z BASELINE CANDIDATE -- _bmad _bmad-output`.
2. In the private workspace, enumerate `git rev-list BASELINE..CANDIDATE` and feed it to `git diff-tree --stdin --root -m -r --no-commit-id --name-only --no-renames -z -- _bmad _bmad-output`. Deduplicate the NUL-delimited paths across all commits and parents. Subtract the set of added, changed and removed endpoint paths from step 1. The number of remaining distinct paths is “History only.” For private dispositions, retain the commit and each parent from `git rev-list --parents BASELINE..CANDIDATE` and compare each parent to its commit with `git diff-tree -r --raw --no-abbrev --no-renames -z PARENT COMMIT -- _bmad _bmad-output`. For a root commit, compare against the empty tree with `git diff-tree --root`. Retain each affected path, old/new blob IDs and disposition privately, including versions later removed. Verify that the baseline is an ancestor. If history diverges, review both histories from the common ancestor. Recheck every public tip and the proposed Docs revision at closure.
3. For each of the 22 targets, verify **secret scanning** and **push protection** independently in admin-visible GitHub repository settings. In the private review record, record the check date, reviewer role, evidence source and status of each control. An explicit effective setting verifies the control as enabled or disabled. An omitted field, denied request or inaccessible repository leaves the control unverified. Record the check date, reviewer role and aggregate counts in the launch ledger. Keep the gate open while either control is disabled or unverified on any target.
4. Resolve the frozen local Docs candidate’s 19 gitlinks with `git ls-tree -r --full-tree CANDIDATE -- references`. Using steps 1 and 2, reconcile each changed pin and all pending edits once committed, including this review, the ledger and the plan. Record the candidate SHA, gitlinks and final comparison privately outside the candidate. The security maintainer confirms privately that sensitive planning material has moved to a private repository, any confirmed sensitive state data has been removed, and credential owners have revoked any exposed credentials, as applicable. All 22 repositories must have both protections confirmed enabled.
5. Record the security maintainer’s dated disposition and exact Docs SHA in the private review record outside the candidate commit. Immediately before changing visibility, the Docs maintainer compares the proposed commit to that signed-off SHA. A different SHA requires a new reconciliation and disposition. The ledger can reference the accepted revision afterward.

On 22 November the project owner approved continued public visibility for the planning changes inventoried in Docs `6bf073afae5fb321414922a435bc5d57c852d303`, including the 21 public revisions in its ledger. This Docs commit updated three planning records, retained the 19 gitlinks and contained 77 planning entries. The GitHub protection gate remained open throughout the December checks. [Owner decision](../../launch-ledger.md#exposure-review-on-22-november-2026) · [17 December GitHub settings check](../../launch-ledger.md#github-protection-verification-on-17-december-2026) · [18 December reconciliation](../../launch-ledger.md#exposure-reconciliation-on-18-december-2026)
