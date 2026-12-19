---
title: 'Align Docs CI, local checks and scheduled reports'
type: bugfix
ticket: 9
created: '2026-12-19'
status: built
baseline_revision: '1ead0fb2419c6b98399c792302c2112738fdec20'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - _bmad-output/initiative-docs/launch-ledger.md
  - _bmad-output/initiative-docs/deferred-work.md
  - docs/documentation-standard.md
  - docs/development.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R2, R10, R12, R13, R16, R20, NFR-5, NFR-9

**Problem:** CI ignores mode changes, local checks miss edits and reports can misattribute or duplicate failures.

**Approach:** Align source selection, reporting and exit codes.

## Boundaries & Constraints

**Always:** Preserve NFR-5 single rule catalog, NFR-9 contained actions, offline Python 3.12+ standard library checks, existing flags and AD-8 JSONL. Bundle both workflow edits for one inventory reset.

**Never:** Change references, siblings, registry approvals, Sonar keys, entry points or prior plans. Leave 2.5 sample restore and 2.6–2.8 upstream deliveries untouched.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R10 | CI | When hub mode changes | Both jobs shall honor the configured mode | Exercise warn and fail |
| R20 | Local preview | When Docs files change | Both CLIs shall check working files by default | Reject symlinks in checked paths |
| R20 | Revision | When given --committed or agent --audit-report | Checks shall use Docs HEAD including default registry and standard | Keep other pins fixed |
| R12 | Repetition | When --repo repeats | Live and agent checks shall count each repo once | Preserve distinct findings |
| R12 | Agent summary | When output exceeds budget | Preview shall stay below 256 KiB | Retain full stdout |
| R13 | Version | When invoking lychee | Checker shall verify v0.24.2 | Fail on mismatch |
| R13 | URLs | When collecting or matching failures | Fragments shall be stripped unless --include-fragments is set | Keep source attribution |
| R13 | Issue | When page one is full | Lookup shall continue until found or exhausted | Exclude pull requests |
| R13 | Broken link | When reported | --repo shall exit 1 and --weekly shall exit 0 | Tool and issue errors fail |
| R13 | Install | When archive listing is long | Extraction shall finish under pipefail | Fail for absent binary |
| R16 | Audit | When hints change | Counts shall follow structured categories | Preserve JSON keys |
| R16 | Markers | When removing CI blocks | Duplicate splice blanks shall collapse | Preserve source lines |
| R16 | Canonical errors | When markers are malformed | Each error shall appear once even across siblings | Avoid duplicate totals |
| R16, NFR-9 | Reachability | When rules use references, titles or GitHub links | Visible links to the rules shall count | Ignore inline code |
| R2 | Identity | When a blob includes a BOM | Calibration shall compare raw bytes | Detect real changes |
| R2 | Tables | When patterns or findings include pipes | Every table shall retain its column count | Escape cells once |

</frozen-after-approval>

## Code Map

- `scripts/registry_sources.py` supplies GitTree and source_pins. Reuse TreeResolver tree injection.
- `scripts/docs_paired_check.py` owns Finding.to_record, extract_links and parse_hexalith_file_url. Keep categories internal.

## Tasks & Acceptance

**Execution:**
- [x] `scripts/registry_sources.py`, `scripts/docs_paired_check.py`, `scripts/verify_agent_rules.py` — share input selection, preserve explicit registry overrides and guard file and parent paths.
- [x] `scripts/verify_agent_rules.py` and paired checker — fix categories, numbered markers, reachability and deduplication. Reuse `scripts/check_output.py` append_summary.
- [x] `scripts/live_link_check.py` — align collection, lychee arguments, result mapping, pagination and exits.
- [x] `.github/workflows/documentation.yml` and `.github/workflows/live-links.yml` — use paired --mode config, pass the JSON mode to pinned Builds and consume the full archive listing.
- [x] `scripts/calibrate_planning.py` — use git_bytes and shared cell escaping. Regenerate the report below.
- [x] `scripts/tests/test_{docs_paired_check,verify_agent_rules,live_link_check,calibrate_planning}.py` — cover matrix, nonzero audit and CLI modes offline. Mock network calls.
- [x] `docs/development.md` — explain preview, committed and audit behavior, live checks and script conventions.
- [x] `_bmad-output/initiative-docs/{deferred-work,launch-ledger}.md` — retire only the resolved 2.1 item and mark Docs inventory and summary pending with workflow changes.

**Acceptance Criteria:**
- R20 — When adding scripts, contributors shall find --root for hub, --module for name, --repo-path for checkout and a 1,000-line modularization guideline.
- NFR-5 — When tested on disk, all checker IDs shall resolve against the standard.

## Implementation Notes

Implemented all eight tasks. A pending launch ledger initially failed the workspace inventory test because the previous Docs commit still qualified for approval. Extended the local preview in scripts/registry_sources.py and scripts/validate_registry.py to recognize tracked workflow changes alongside the pending row. Added a regression to scripts/tests/test_registry_sources.py that checks for a real input change and withholds catalog credit.

All 156 tests passed locally and in disposable full-history and shallow candidates. Source validation checked 21 repositories with Docs pending. Both workflows passed actionlint. The actual CI shell commands returned 0 for warn and 1 for fail on invalid input. Archive selection passed long and missing-member cases. The installed lychee 0.24.2 identified missing pages and anchors on loopback. Dry run found 10 URLs. Calibration preserved 812 findings with 889 rows across 19 valid tables. The agent audit retained 127 failures and nine reports across 21 pins. Hosted CI and external writes were outside local verification.

After review, 158 tests passed locally and in full and shallow candidates. Both CI commands honored warn and fail with a UTF-8 BOM. The regenerated report records the pinned catalog and updated script identity.

## Plan Change Log

## Review Triage Log

Quick review found five medium issues. All five are direct corrections.

| Finding | Verdict | Route | Evidence and correction |
|---|---|---|---|
| Calibration metadata | medium | patch | The CLI counted the pinned catalog but identified the local file. Use the same Git blob for both. |
| Duplicate reference labels | medium | patch | A later definition targeting the rules could override an earlier destination in the check. Honor the first definition. |
| URL punctuation | medium | patch | Removing a fragment exposed a trailing period that a second normalization discarded, losing source attribution. Preserve URL punctuation. |
| Audit test stability | medium | patch | The CLI fixture required an exception to be absent in real entry points. Remove dependence on current compliance. |
| Workflow mode input | medium | patch | Text-mode JSON parsing rejected the BOM accepted by the paired check. Parse the config bytes. |

## Design Notes

Share the Docs view across all inputs. Keep live links and calibration pinned. Verify the ledger on a disposable candidate because inventory reads HEAD.

## Verification

- `run-with-temp python3 -m unittest discover -s scripts/tests` — all pass.
- `run-with-temp python3 scripts/validate_registry.py --check-sources` — 21 sources before ledger reset and one pending inventory on the candidate.
- `run-with-temp python3 scripts/calibrate_planning.py --output _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/calibration-21-repos.md` — verify all table widths.
- `run-with-temp python3 scripts/live_link_check.py --repo Hexalith.Docs --dry-run` — offline URL inventory.
- Inspect workflows and exercise both modes and archive selection locally. Check agent warn, fail, config and audit exits.
