---
type: migration
title: BMad Method v6 to v7 initiative migration
status: done
created: 2026-12-04
---

# BMad Method v6 to v7 initiative migration

## Decision and scope

The maintainer approved this plan as written on 2026-12-04.

The installed Method is 7.2.0, but its artifact store is still v6. The configured
source paths are `_bmad-output/planning-artifacts/` (43 files, including one
ignored lock file) and `_bmad-output/implementation-artifacts/` (5 files).
The v6 matcher found `epics.md`, `sprint-status.yaml`, a routed story record,
and the dated PRD, brief and architecture folders. There is no active
initiative, preview ticket layout or standalone legacy spec folder.

- **Migration and timing, confirmed in chat.** Migrate Method v6 → v7 now.
  Carry existing status labels forward, mapping `review` to `in-review`.
  These are tracker states, not fresh assertions about product delivery.
- **Source locations, proposed for approval.** Use the two configured
  folders above. No other sources were found in the configured store. Other
  Hexalith repositories are mentioned by the artifacts but are outside scope.
- **Store, proposed for approval.** Keep `_bmad-output/` on the existing
  `main` branch in Hexalith.Docs. Do not initialize a separate repository,
  relocate the checkout, switch branches, modify submodules or push.
- **Grouping and versions, proposed for approval.** Create one initiative,
  `initiative-docs`, from `core.project_name = "docs"`. Keep every run
  folder, review, addendum and validation revision. Do not discard older
  versions. No in-scope unstarted story has a build record to fold, so no
  decision to discard or archive an unstarted build record is needed.
- **Existing edits, excluded.** Leave the three agent entry-point edits
  and untracked root `.gitignore` as-is and out of migration commits.
  The migration guide calls for Git checkpoints and `git mv` for tracked
  files. Reuse the clean in-scope artifact/config baseline at `0662a47`
  and commit only migration paths after approval. Recheck status before
  executing and keep the backup out of Git.
- **Local configuration, proposed for approval.** Merge `active_initiative =
  "initiative-docs"` into `[core]` in the ignored
  `_bmad/custom/config.user.toml`, retaining its existing settings.
  Keep `core.output_folder`, the team overrides, and installed scripts
  unchanged. No customization names a moved path, no retired Product Owner
  customization keys were found, and TEA's output path is outside the moved
  folders. The startup check flagged stale shared scripts. A refresh with
  `bmad setup` is separate from this migration.

The backup `.v6-v7-migration-backup-20261204-2007/` contains the full
pre-migration copies of `_bmad/` and `_bmad-output/`. Both copies passed
`diff --no-dereference -qr`, and Git confirmed the backup is ignored.
Keep it available for recovery. The backup and this draft are the only
writes made before approval.

## Target and file inventory

Create `initiative-docs/initiative-docs.md` and
`initiative-docs/tickets/tickets.toml`. Create one envelope and one
`tickets/tickets.toml` under each of the six epic folders. Create the v7
standalone `backlog/` and `archive/` with `.gitkeep` files. They are
separate from the 25 unstarted epic stories, which stay in their epic indexes.

The file inventory below is relative to `_bmad-output/`. Renaming a main
document keeps its body, heading and existing metadata. Supply a missing
`type`, `title` or `created` from the document or dated folder where needed.
The launch ledger and exposure evidence stay live, in the initiative and
first epic respectively, with path-only edits where needed. Archived
tracking sources are moved byte-for-byte, with their original links intact.

| Source | Destination |
| --- | --- |
| `.gitignore` | `.gitignore` (stays) |
| `implementation-artifacts/epic-1-context.md` | `initiative-docs/archive-v6/epic-1-context.md` |
| `implementation-artifacts/exposure-review.md` | `initiative-docs/tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/exposure-review.md` |
| `implementation-artifacts/launch-ledger.md` | `initiative-docs/launch-ledger.md` |
| `implementation-artifacts/spec-1-1-reconcile-exposure.md` | `initiative-docs/tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/tickets/story-reconcile-exposure-plan.md` |
| `implementation-artifacts/sprint-status.yaml` | `initiative-docs/archive-v6/sprint-status.yaml` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/.memlog.md` | `initiative-docs/architecture-docs-2026-11-11/.memlog.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/.memlog.md.lock` | `initiative-docs/architecture-docs-2026-11-11/.memlog.md.lock` (move with the run folder as an ignored file after confirming the writer is idle) |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/ARCHITECTURE-SPINE.md` | `initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/reconcile-parent-spines.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/reconcile-parent-spines.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/reconcile-prd.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/reconcile-prd.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/review-adversarial.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/review-adversarial.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/review-rubric.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/review-rubric.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/review-update-adversarial.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/review-update-adversarial.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/review-update-rubric.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/review-update-rubric.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/review-update-verification.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/review-update-verification.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/reviews/review-verification.md` | `initiative-docs/architecture-docs-2026-11-11/reviews/review-verification.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/validation-bbdfc01/reviews/review-adversarial.md` | `initiative-docs/architecture-docs-2026-11-11/validation-bbdfc01/reviews/review-adversarial.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/validation-bbdfc01/reviews/review-reality.md` | `initiative-docs/architecture-docs-2026-11-11/validation-bbdfc01/reviews/review-reality.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/validation-bbdfc01/reviews/review-rubric.md` | `initiative-docs/architecture-docs-2026-11-11/validation-bbdfc01/reviews/review-rubric.md` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/validation-bbdfc01/validation-report.html` | `initiative-docs/architecture-docs-2026-11-11/validation-bbdfc01/validation-report.html` |
| `planning-artifacts/architecture/architecture-docs-2026-11-11/validation-bbdfc01/validation-report.md` | `initiative-docs/architecture-docs-2026-11-11/validation-bbdfc01/validation-report.md` |
| `planning-artifacts/briefs/brief-docs-2026-11-09/.memlog.md` | `initiative-docs/brief-docs-2026-11-09/.memlog.md` |
| `planning-artifacts/briefs/brief-docs-2026-11-09/addendum.md` | `initiative-docs/brief-docs-2026-11-09/addendum.md` |
| `planning-artifacts/briefs/brief-docs-2026-11-09/brief.md` | `initiative-docs/brief-docs-2026-11-09/brief-docs-2026-11-09.md` |
| `planning-artifacts/briefs/brief-docs-2026-11-09/inputs/initial-brief.md` | `initiative-docs/brief-docs-2026-11-09/inputs/initial-brief.md` |
| `planning-artifacts/epics.md` | `initiative-docs/archive-v6/epics.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/.memlog.md` | `initiative-docs/prd-docs-2026-11-09/.memlog.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/addendum.md` | `initiative-docs/prd-docs-2026-11-09/addendum.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/extract-brief-inputs.md` | `initiative-docs/prd-docs-2026-11-09/extract-brief-inputs.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/prd.md` | `initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/reconcile-brief-addendum.md` | `initiative-docs/prd-docs-2026-11-09/reconcile-brief-addendum.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/reconcile-brief-memlog.md` | `initiative-docs/prd-docs-2026-11-09/reconcile-brief-memlog.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/reconcile-brief.md` | `initiative-docs/prd-docs-2026-11-09/reconcile-brief.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/reconcile-main-2026-11-20.md` | `initiative-docs/prd-docs-2026-11-09/reconcile-main-2026-11-20.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/reconcile-validation-2026-11-20.md` | `initiative-docs/prd-docs-2026-11-09/reconcile-validation-2026-11-20.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/research-landscape.md` | `initiative-docs/prd-docs-2026-11-09/research-landscape.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-adversarial-general.md` | `initiative-docs/prd-docs-2026-11-09/review-adversarial-general.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-epics-readiness.md` | `initiative-docs/prd-docs-2026-11-09/review-epics-readiness.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-revalidation-rubric.md` | `initiative-docs/prd-docs-2026-11-09/review-revalidation-rubric.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-revalidation-source-alignment.md` | `initiative-docs/prd-docs-2026-11-09/review-revalidation-source-alignment.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-rubric-2026-11-20.md` | `initiative-docs/prd-docs-2026-11-09/review-rubric-2026-11-20.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-rubric.md` | `initiative-docs/prd-docs-2026-11-09/review-rubric.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-validation-followup-2026-11-20.md` | `initiative-docs/prd-docs-2026-11-09/review-validation-followup-2026-11-20.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-validation-rubric.md` | `initiative-docs/prd-docs-2026-11-09/review-validation-rubric.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/review-validation-source-alignment.md` | `initiative-docs/prd-docs-2026-11-09/review-validation-source-alignment.md` |
| `planning-artifacts/prds/prd-docs-2026-11-09/validation-report.html` | `initiative-docs/prd-docs-2026-11-09/validation-report.html` |
| `planning-artifacts/prds/prd-docs-2026-11-09/validation-report.md` | `initiative-docs/prd-docs-2026-11-09/validation-report.md` |
| `planning-artifacts/sprint-change-proposal-2026-11-20.md` | `initiative-docs/sprint-change-proposal-2026-11-20/sprint-change-proposal-2026-11-20.md` |

The old grouping folders are removed only when empty. Nothing is deleted
or published. The output folder's `.gitignore` stays in place. TEA output,
other repositories, public docs, installer-managed config and all
unrelated local changes remain untouched.

## Ticket mapping

Use the Product Owner ticket template. Seed the initiative from the final PRD,
its addendum, the approved change proposal and architecture. Preserve the PRD
requirement IDs in the initiative requirements and translate the coverage
table into epic and story `covers` IDs. Apply the documented common Level 1
coverage to all 21 Epic 3 entries. Derive Epic 6 requirements from the change
proposal, without assigning them fictitious PRD requirements. Preserve NFRs,
owner roles, explicit prerequisites and approval conditions without assuming
that ticket order creates dependencies. Where an external or conditional
dependency cannot be encoded as a local `after`, retain it in the affected
entry's criteria or notes. Do not retroactively label any story completed.

### Epic envelopes and proposed completion checks

| ID | Folder under `initiative-docs/tickets/` | Epic status | Done when |
| --- | --- | --- | --- |
| 1 | `epic-establish-a-guide-hub-that-maintainers-can-publish/` | in-progress | The exposure disposition gates public linking. The standard, registry, templates and clean authoring environment pass their documented checks. |
| 2 | `epic-keep-documentation-accurate-through-ci-and-release/` | in-progress | The same rules run locally and in CI. Package examples and publishing are verified, and badge and agent guidance are traceable. |
| 3 | `epic-migrate-the-two-package-pilots-then-the-remaining-repositories/` | in-progress | Both pilots and each remaining repository have an evidenced Level 1 disposition against the common criteria. |
| 4 | `epic-prove-that-a-newcomer-can-use-hexalith/` | in-progress | The clean-host timing baseline and eligible qualifying trials are documented. The chat upgrade retains its separate qualification. |
| 5 | `epic-publish-the-organization-entry-point/` | backlog (no status field) | The organization front door is published only on the stated evidence and the launch maintainer records a disposition for each gate. |
| 6 | `epic-keep-the-documentation-workspace-reliable/` | in-progress | The planning-write, marketplace metadata and Conversations pin repairs each satisfy the approved change proposal. |

No retrospective file or open action-item section was found. All six
retrospective markers are optional and remain in the archived tracker.
Story 1.1 has the only existing build record. Migrate its full approved
intent, implementation history and review notes with type `chore`.
The historical revisions mentioned in its notes do not establish a
`baseline_revision` for the build. Leave it unset and report it alongside
missing baselines for the ten minimal plans. Those plans preserve recorded
status and state that no v6 build record was found. The table shows paths
relative to each epic's `tickets/` folder. All entries preserve their full
original criteria, legacy keys and source order. No epic leaf story files
are generated during the migration.

### Entries and plans

| Epic.entry | v6 key | v7 status | v7 plan |
| --- | --- | --- | --- |
| 1.1 | `1-1-reconcile-exposure` | in-progress | `story-reconcile-exposure-plan.md` (from v6 record) |
| 1.2 | `1-2-publish-the-standard-and-inventory` | in-progress | `story-publish-the-standard-and-inventory-plan.md` (minimal) |
| 1.3 | `1-3-supply-authoring-materials` | in-review | `story-supply-authoring-materials-plan.md` (minimal) |
| 1.4 | `1-4-define-the-clean-environment` | backlog | Entry only |
| 2.1 | `2-1-run-the-same-rules-locally-and-in-ci` | in-progress | `story-run-the-same-rules-locally-and-in-ci-plan.md` (minimal) |
| 2.2 | `2-2-verify-package-examples-and-republishing` | in-progress | `story-verify-package-examples-and-republishing-plan.md` (minimal) |
| 2.3 | `2-3-establish-trustworthy-signals-and-agent-rules` | backlog | Entry only |
| 3.1 | `3-1-pilot-commons` | in-progress | `story-pilot-commons-plan.md` (minimal) |
| 3.2 | `3-2-pilot-polymorphicserializations` | in-progress | `story-pilot-polymorphicserializations-plan.md` (minimal) |
| 3.3 | `3-3-migrate-docs` | backlog | Entry only |
| 3.4 | `3-4-migrate-ai-tools` | backlog | Entry only |
| 3.5 | `3-5-migrate-builds` | backlog | Entry only |
| 3.6 | `3-6-migrate-cicd` | backlog | Entry only |
| 3.7 | `3-7-migrate-bmadskills` | backlog | Entry only |
| 3.8 | `3-8-migrate-agents` | backlog | Entry only |
| 3.9 | `3-9-migrate-chatbot` | backlog | Entry only |
| 3.10 | `3-10-migrate-conversations` | backlog | Entry only |
| 3.11 | `3-11-migrate-eventstore` | backlog | Entry only |
| 3.12 | `3-12-migrate-folders` | backlog | Entry only |
| 3.13 | `3-13-migrate-frontcomposer` | backlog | Entry only |
| 3.14 | `3-14-migrate-mcpcli` | backlog | Entry only |
| 3.15 | `3-15-migrate-memories` | backlog | Entry only |
| 3.16 | `3-16-migrate-parties` | backlog | Entry only |
| 3.17 | `3-17-migrate-platform` | backlog | Entry only |
| 3.18 | `3-18-migrate-projects` | backlog | Entry only |
| 3.19 | `3-19-migrate-tenants` | backlog | Entry only |
| 3.20 | `3-20-migrate-timesheets` | backlog | Entry only |
| 3.21 | `3-21-migrate-works` | backlog | Entry only |
| 4.1 | `4-1-measure-the-first-run` | in-progress | `story-measure-the-first-run-plan.md` (minimal) |
| 4.2 | `4-2-verify-first-success` | backlog | Entry only |
| 4.3 | `4-3-qualify-chat-after-launch` | backlog | Entry only |
| 5.1 | `5-1-publish-community-and-organization-pages` | backlog | Entry only |
| 5.2 | `5-2-decide-launch` | backlog | Entry only |
| 6.1 | `6-1-preserve-acknowledged-planning-writes` | in-review | `story-preserve-acknowledged-planning-writes-plan.md` (minimal) |
| 6.2 | `6-2-reconcile-marketplace-metadata` | in-review | `story-reconcile-marketplace-metadata-plan.md` (minimal) |
| 6.3 | `6-3-repair-the-conversations-workspace-pin` | in-review | `story-repair-the-conversations-workspace-pin-plan.md` (minimal) |

## References

Rewrite live, local references to moved paths in the store, including
relative Markdown or HTML links and frontmatter inputs. Keep versioned URLs
and literal historical path evidence as historical, including frozen
archived sources. Compare links before and after the migration and record
existing dead destinations separately from regressions.

These references outside the store are not edited by this migration. The
agent entry point lines are repository-owned navigation pointers. The
skill lines are installer-owned and will be classified as examples or
runtime references without editing the installed skills here.

- `.agents/skills/bmad-loop-resolve/SKILL.md` — line 36.
- `.agents/skills/bmad-workflow-builder/assets/sample-customize-product-brief.toml` — line 27.
- `.claude/skills/bmad-workflow-builder/assets/sample-customize-product-brief.toml` — line 27.
- `.github/copilot-instructions.md` — lines 86, 96.
- `AGENTS.md` — lines 86, 96.
- `CLAUDE.md` — lines 86, 96.

## Verification

Record the result of each guide checklist item here before marking the
migration done. The backup was verified at preparation time. The remaining
checks are pending approval and execution.

1. Account for all 49 existing store files using the inventory. Verify whole
   folder membership, main-file naming, preserved dated versions and the
   required root folders.
2. Run `uv run _bmad/method/scripts/tickets.py --project-root "$PWD" status
   _bmad-output/initiative-docs` and verify six epics and 36 entries,
   with 25 backlog, seven in progress and four in review. Verify the separate
   standalone backlog remains empty.
3. Run ticket `find` for every expected plan. Verify one plan per started
   story, no leaf story files, mapped statuses, build types, baseline
   handling and no invented retrospective.
4. Verify requirement IDs and coverage, explicit dependencies and absence
   of outstanding v6 prerelease spec folders.
5. Check every moved live path against its old target. Verify archived
   sources by bytes and report pre-existing dead links separately.
6. Verify active initiative resolution, configured output root and unchanged
   paths for other modules. Confirm all tracked content has one owning
   repository and the backup was not staged or committed.
7. Record question answers, decisions, exceptions, backup location and the
   checklist results here. Run `git diff --check` on the migration.

## Link migration audit

The before/after scan checked 114 local target occurrences, 5 in-page anchors and 0 same-repository live GitHub references. It rewrote 88 paths or layout references in 20 files. No formerly resolvable local target or anchor was lost. Version-pinned links and frozen excerpts were retained.

## Verification results

| Guide checklist | Result |
| --- | --- |
| Account for the v6 sources | Passed. All 49 original store files match the inventory. The output folder ignore file stays in place. |
| Keep complete document folders and main documents | Passed. The brief, PRD, architecture and course correction retain their run names and required metadata. Both empty v7 root folders have `.gitkeep`. |
| Preserve dated and numbered versions | Passed. Every run, review, addendum and validation revision in the source inventory was retained. |
| Run ticket status and reconcile counts | Passed. Both explicit and default `tickets.py status` select `initiative-docs`. Six epics contain 36 entries, with 25 planned, seven in progress and four in review. There is no standalone backlog entry. |
| Join records and verify entries | Passed. All 36 `tickets.py find` lookups resolve. The 25 unstarted entries have no plan and the 11 started entries have one each. No story leaf was created. Original acceptance criteria are present for all 36 entries. |
| Preserve status, types, history and baselines | Passed. All plans have valid build types, four `review` states became `in-review`, and none became done. Story 1.1 retains its original intent and history. Ten minimal plans disclose missing v6 build records. All 11 lack a trustworthy baseline and leave it unset. No retrospective verdict was invented. |
| Trace requirements | Passed. All 66 PRD requirements and the three approved workspace requirements trace through the initiative and epic to at least one entry. BMad resolved declared dependencies with no ticket problems. |
| Fold any prerelease specs | Not applicable. No qualifying spec folder existed. The two retained `CAP-10` mentions come from a different module's capability, in an unchanged historical review. |
| Verify local references | Passed. The before/after scan found no broken local target or anchor introduced by the migration. A separate final scan resolved 215 local Markdown, HTML, frontmatter and ticket references in the live initiative. Version-pinned links and the byte-identical archive were excluded from live-path rewrites. |
| Resolve the active initiative and output folder | Passed. The ignored personal override selects `initiative-docs`, and the default ticket command resolves it under the unchanged `_bmad-output/`. |
| Preserve unrelated module paths | Passed. No approved override pointed into the moved folders. The read-only cleanup report found no retired Product Owner customization keys. Separately managed installer files and stale keys were left to `bmad setup`. |
| Keep the store under the selected Git repository | Passed. The store remains solely in Hexalith.Docs. All 47 tracked moves retained pre-migration history through `git log --follow`. No v7 preview migration matches the resulting layout. |
| Verify and exclude the backup | Passed. The original copies of `_bmad/` and `_bmad-output/` are complete and the backup was not staged or committed. It is the maintainer's to remove when satisfied. |
| Record decisions and checks | Passed. The approved defaults, source and destination inventory, outside references, local config change and validation results are recorded here. `git diff --check` passed. |

The registry validator accepted all 21 entries, and all 12 offline unittest
tests passed. The old paths in the three agent entry points remain follow-up
reference updates outside the approved migration. The installed skill matches
listed above are examples, not current Docs artifact pointers. No public
documentation, module references, unrelated local edits or remote branches
were changed.
