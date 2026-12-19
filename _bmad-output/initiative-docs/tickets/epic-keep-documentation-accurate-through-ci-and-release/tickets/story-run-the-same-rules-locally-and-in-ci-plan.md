---
title: 'Run the same rules locally and in CI'
type: feature
ticket: 1
created: '2026-12-19'
status: built
baseline_revision: '488028505716b781a54847386af98da9f1e30060'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran:
  - quick
review_loop_iteration: 0
context:
  - docs/documentation-standard.md
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - _bmad-output/initiative-docs/launch-ledger.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R2, R9, R10, R11, R12, R13, R14, R20 (FR-13, FR-41, FR-42, FR-43, FR-44, FR-45, FR-46, FR-64, NFR-5, NFR-7, AD-2, AD-6, AD-7, AD-8, AD-15)

**Problem:** Documentation enforcement today has only a 3-rule pilot checker in `Hexalith.Builds` (`D-README`, `D-LENGTH`, `D-BADGE` local workflow) and registry/inventory validation in `Hexalith.Docs`—missing `D-PLANNING`, the `{level}`/suppression contract, paired offline cross-repo link/fragment checks, scheduled live-link reporting, and 21-source warning calibration.

**Approach:** Deliver the `Hexalith.Docs`-owned slice of Story 2.1: add `D-PLANNING` to the rule table, build paired Docs registry + offline cross-repo link/fragment + suppression checks over Story 1.2's immutable `GitTree` pins, add deduplicated `lychee` v0.24.2 live-link checking with a weekly Docs issue workflow, run and record the 21-source planning-pattern warning calibration, wire Docs CI to pinned `Hexalith.Builds` `v6.18.1` (`warn` mode) with `.github/hexalith-docs.json`, and document exact handoff gaps for `Builds`, `CiCd`, callers, and hosted runs.

## Decisions

1. **Repository boundary:** Implement `Hexalith.Docs`-owned work only; record exact handoff specs/open gates for `Builds`, `CiCd`, `BmadSkills`, `Hexalith/.github`, and hosted CI runs (including EventStore timing).
2. **Planning rule ID:** Split `D-PLANNING` out of `D-LOCATION` into its own row in `docs/documentation-standard.md` (16 rules).
3. **`Hexalith/.github` pin:** Accept optional explicit `--org-repo-sha` and `--org-repo-path`; emit blocking `D-LINK` if any checked page links to `Hexalith/.github` without a resolvable pin/tree, and pass cleanly when unused.
4. **Docs caller workflow:** Wire `.github/workflows/documentation.yml` to pinned `Hexalith.Builds` `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`) in `warn` mode and commit `.github/hexalith-docs.json` now; bump the pin after Builds releases its Story 2.1 checker.

## Boundaries & Constraints

**Always:**
- NFR-5: Every `D-*` ID in Docs scripts, pinned `Builds` `docs_check.py`, and pinned `AI.Tools` instructions resolves against the single rule table in `docs/documentation-standard.md`.
- NFR-7: Preserve the ≤ 2-minute EventStore CI budget; record its hosted timing as pending `Builds`/`CiCd` delivery.
- Python ≥ 3.12 stdlib only under `scripts/` (`unittest` in `scripts/tests/`); per-commit checks strictly offline (`GIT_NO_LAZY_FETCH=1`, `GIT_ALLOW_PROTOCOL=""`).
- Paired-check JSONL: `{repository, file, line, rule, level, hint}` (`file` repo-relative POSIX, `line` ≥ 1, `level` in `report|fail`, `hint` one imperative sentence), plus summary finding and suppression counts.
- Suppressions (`{file, rule, match, reason}`): valid only as reasoned exact 40-char hex SHA matches on `D-PLANNING` (pinned action or submodule); `D-BADGE` is never suppressible.
- Preserve PRD owner's outstanding FR-41, FR-45 (every-run org internal links), and FR-46 reconciliations as open.
- Never link `_bmad-output/` or expose planning IDs/private findings in public docs (`README.md`, `docs/`) or commits; never edit `references/*`; never set `descriptionStatus`/`categoryStatus` to `confirmed` or set `sonarKey` in `docs/module-registry.json`.

**Never:**
- Never edit sibling repos (`../builds`, `../cicd`, `../bmadskills`) or `references/*`.
- Never touch Epic 2 sibling scopes: **2.2** (package archive/nuspec/gallery verification, temp-feed C# sample compilation, `docs(readme)` release selector) or **2.3** (5-badge live-source tracing, SonarQube/FR-40, `AGENTS.md`/`CLAUDE.md` sync & AI.Tools ≤ 100-line rules, fresh-clone quickstart exemption, vocabulary rewrite).
- Never let external network failures break per-commit CI or fabricate hosted CI/timing results.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| R12 | Finding JSONL & modes | Fixture with `fail`-level and `report`-level findings | Emits JSONL `{repository, file, line, rule, level, hint}` + summary finding/suppression counts; `warn` exits 0, `fail` exits 1 only on unsuppressed `fail`-level findings on checked pages | `report`-level findings never exit non-zero |
| R14 | Suppression rules | `.github/hexalith-docs.json` with valid 40-char SHA `D-PLANNING`, non-SHA `D-PLANNING`, and `D-BADGE` entries | Valid exact-SHA suppresses matching `D-PLANNING` finding and increments count; invalid and `D-BADGE` entries rejected with findings kept visible | Emit `D-ENFORCEMENT` finding for invalid suppression |
| R13 | Offline cross-repo links & fragments | Links to `github.com/Hexalith/<repo>/{blob,tree,raw}/main/<path>#<slug>` or `raw.githubusercontent.com/Hexalith/<repo>/main/<path>` | Resolves target path and GitHub heading slug offline against Story 1.2 `GitTree` pins (and optional `Hexalith/.github` pin) | Missing pin, missing file, non-`main` ref, or missing slug emits `D-LINK` (`fail`) |
| R13 | Live-link deduplication | Multiple repos reference identical external URL; one URL fails HTTP | Deduplicates URLs before `lychee` v0.24.2; outputs Markdown report of bad destinations, source repos, and default-branch pin drift | Network errors go to Docs issue/summary, never break per-commit CI |
| R2 | 21-source calibration | Calibration over all 21 Story 1.2 immutable `GitTree` pins with candidate `D-PLANNING` patterns | Report records checker/rule revisions, all 21 source SHAs, checked-page coverage, and findings with dispositions (`true-positive` / `false-positive` / `pinned-sha`) | Missing local Git object fails explicitly |
| R9 | Rule-table parity (NFR-5) | Docs script, pinned `Builds` checker, or pinned `AI.Tools` instruction cites unknown `D-*` | `validate_registry.py --check-sources` fails naming file and undefined IDs | Non-zero exit |

</frozen-after-approval>

## Code Map

- `docs/documentation-standard.md` (L9–25) -- Single rule table (15 `D-*` rules); split planning content from `D-LOCATION` (L17) to `D-PLANNING` (16 rules).
- `scripts/validate_registry.py` (L25–79, L189–232) -- Enforces each `D-*` appears once in the rule table; reuse `visible_lines`, `navigation`, `rule_catalog`.
- `scripts/registry_sources.py` (L13–19 `CATALOG`/`RULE`, L45–60 `source_pins`, L146–164 `GitTree`, L269–293 `check_source`) -- Immutable offline reader for all 21 Story 1.2 pins; extend `CATALOG` and `check_source` (`name == DOCS`) for NFR-5 parity across Docs scripts.
- `scripts/inventory.py` (L30–130) -- Ledger parser; preserve existing table format and 54 `scripts/tests/` tests.
- `.github/workflows/documentation.yml` (L1–24) -- Add `docs_paired_check.py --repo Hexalith.Docs --mode warn` to `registry` job and add isolated `docs-check` job pinned to Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`).
- `docs/development.md` (L1–93) & `_bmad-output/initiative-docs/launch-ledger.md` (L1–329) -- Update maintainer commands and launch/handoff evidence.
- `references/Hexalith.Builds/Github/lib/docs_check.py` (read-only @ `94e0d13a`, identical to `v6.18.1`) -- Reference only.

## Tasks & Acceptance

**Execution:**
- [x] `docs/documentation-standard.md` -- Split planning-content rule from `D-LOCATION` into `D-PLANNING` (16 rules) -- Aligns single rule table with AC 2 and NFR-5.
- [x] `scripts/registry_sources.py` -- Add new Docs checker scripts to `CATALOG` and check their `D-*` tokens in `check_source` (`name == DOCS`) -- Enforces NFR-5 across Docs, Builds, and AI.Tools.
- [x] `scripts/docs_paired_check.py` -- Implement paired Docs registry, offline cross-repo link/fragment, and suppression checks over Story 1.2 `GitTree` pins (all 21 repos or `--repo`, plus optional `--org-repo-sha`/`--org-repo-path`), emitting JSONL + summary (`--mode warn|fail`, `--summary`) -- Satisfies AD-6, AD-7, AD-8.
- [x] `scripts/calibrate_planning.py` -- Implement 21-source warning calibration scanning all 21 immutable `GitTree` pins for `_bmad-output`, `\bEpic\s+\d+`, `\bStory\s+\d+(\.\d+)*`, `\b(N?FR|UJ|SM)-\d+\b`, `actions/runs/\d+`, and 40-char hex SHAs in prose, emitting a Markdown report with revisions, SHAs, coverage, and dispositions -- Satisfies AC 4.
- [x] `scripts/live_link_check.py` -- Implement deduplicated external URL extraction and `lychee` v0.24.2 execution for single-repo (`--repo`), weekly 21-repo + pin-drift (`--weekly`), `--dry-run`, and pinned-issue Markdown formatting -- Satisfies AC 3/AD-7.
- [x] `.github/hexalith-docs.json`, `.github/workflows/documentation.yml`, `.github/workflows/live-links.yml` -- Commit Docs caller config (`mode: warn`, `profile: hub`, `suppressions: []`), wire `documentation.yml` (`registry` + `docs-check` at Builds `v6.18.1`), and add Mondays 06:00 UTC `live-links.yml` (`lychee` v0.24.2, `issues: write`) -- Satisfies AC 1 and AC 3.
- [x] `scripts/tests/test_docs_paired_check.py`, `test_calibrate_planning.py`, `test_live_link_check.py`, `test_registry_sources.py` -- Unit-test every I/O & Edge-Case Matrix row offline -- Proves deterministic compliance.
- [x] `docs/development.md`, `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/calibration-21-repos.md`, `_bmad-output/initiative-docs/launch-ledger.md` -- Document commands, generate/commit 21-source calibration baseline, and record calibration summary, Builds/CiCd/caller/EventStore-timing handoffs, and preserved FR-41/45/46 reconciliations -- Completes traceable evidence.

**Acceptance Criteria:**
- R9, R12, R20: WHEN `scripts/docs_paired_check.py` runs locally or in Docs CI, it shall emit JSONL `{repository, file, line, rule, level, hint}` and summary finding/suppression counts, blocking in `fail` mode only on unsuppressed `fail`-level findings on checked pages.
- R14: WHEN suppressions are evaluated, only reasoned exact 40-char SHA matches on `D-PLANNING` shall suppress findings, and `D-BADGE` shall never be suppressed.
- R13: WHEN offline cross-repo links run, target paths and GitHub heading slugs shall resolve against pinned `GitTree` revisions (and optional `Hexalith/.github` pin), emitting `D-LINK` on missing targets or non-`main` refs.
- R13: WHEN `scripts/live_link_check.py` runs, URLs shall be deduplicated before `lychee` v0.24.2, bad destinations and pin drift formatted for the pinned Docs issue, and network failures isolated from per-commit CI.
- R2: WHEN `scripts/calibrate_planning.py` runs on all 21 Story 1.2 pins, the saved report shall record checker/rule revisions, all 21 source SHAs, checked-page coverage, and finding dispositions.
- R9 (NFR-5): WHEN `scripts/validate_registry.py --check-sources` runs, every `D-*` ID across Docs scripts, pinned Builds, and pinned AI.Tools shall resolve against the 16-row rule table.

## Implementation Notes

- Implemented the `Hexalith.Docs`-owned slice: 16-rule catalog with `D-PLANNING`, NFR-5 rule-reference checks in `scripts/registry_sources.py`, offline paired checker (`scripts/docs_paired_check.py`), 21-source calibration runner and baseline report (`scripts/calibrate_planning.py`), deduplicated `lychee` v0.24.2 live-link runner and weekly workflow (`scripts/live_link_check.py`, `.github/workflows/live-links.yml`), Docs caller config/workflow (`.github/hexalith-docs.json`, `.github/workflows/documentation.yml`), offline tests (72 total passing), `docs/development.md`, and `launch-ledger.md`.
- Applied all 7 `quick` review patches: linked-badge nested image extraction, angle-bracket link deduplication, `CiCd` `.github/hexalith-docs.json` rejection and `.github/hexalith-ci.json` validation, bounded `D-PACKAGE` regexes, direct-child `.github/workflows/` scanning, URL canonicalization for `lychee`, and strict immutable `--check-catalog` rule-reference verification.
- Updated `Hexalith.Docs` in `launch-ledger.md` to `Pending (0 proposed)` / `Pending` for the commit landing `.github/` changes per `docs/development.md` (owner re-confirmation required on the new commit).

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick`) — Verdicts: 3 high, 4 medium, 1 low, 0 false, 0 maybe-false

| # | Location | Verdict | Route | Evidence |
|---|----------|---------|-------|----------|
| 1 | `scripts/docs_paired_check.py:19,131-134` & `scripts/live_link_check.py:98-103` | `high` | `patch` | Verified: `MARKDOWN_LINK_RE` consumes nested `![alt](image_url)` inside `[![alt](image_url)](link_url)` (used by real Hexalith badges in `references/Hexalith.Commons/README.md:5-8`), causing `live_link_check.py` and `docs_paired_check.py` to skip badge image URLs. |
| 2 | `_bmad-output/initiative-docs/launch-ledger.md:3,17` & `.github/*` | `medium` | `defer` | Verified: Story 1.2's pre-existing `package_input()` (`scripts/registry_sources.py:96-98`) classifies `.github/` as a package input evaluated against `HEAD`; flipping `launch-ledger.md:17` pre-commit breaks `validate_registry.py` on current `HEAD`, so `launch-ledger.md` lines 3 & 17 must be flipped to `Pending (0 proposed)` / `Pending` in the commit that lands `.github/` (or re-confirmed by owner right after). |
| 3 | `scripts/docs_paired_check.py:388-462,951` | `high` | `patch` | Verified: `load_repo_config()` ignores `ciOwnerTarget`, letting a `CiCd`-managed repo override `.github/hexalith-ci.json` via `.github/hexalith-docs.json` (violating AD-8/R14), and silently swallows malformed `.github/hexalith-ci.json` without emitting `D-ENFORCEMENT`. |
| 4 | `scripts/registry_sources.py:270-284,309` | `medium` | `patch` | Verified: unconditional `fallback_root=root` in `check_rule_references()` lets a local file satisfy missing `HEAD` evidence even under `--check-catalog`, misses parent-dir symlinks, and skips checking local edits once `DOCS_CHECKERS` are committed. |
| 5 | `scripts/docs_paired_check.py:590-601` | `medium` | `patch` | Verified: `pkg not in visible_readme` matches prefixes like `Hexalith.Commons` inside `Hexalith.Commons.Aspire` or `Hexalith.EventStore.Testing` inside `Hexalith.EventStore.Testing.Integration` without identifier boundaries. |
| 6 | `scripts/live_link_check.py:58-70,151-153` | `high` | `patch` | Verified: `clean_external_url()` omits lowercase scheme/host and bare-origin trailing `/` normalization, breaking URL deduplication and causing `lychee` JSON output lookups in `url_map` to fall back to `unknown`. |
| 7 | `scripts/docs_paired_check.py:131-136` | `medium` | `patch` | Verified: `MARKDOWN_LINK_RE` and `AUTOLINK_RE` both match CommonMark angle-bracket destinations `[text](<https://...>)`, emitting duplicate findings and double-counting URL references. |
| 8 | `scripts/docs_paired_check.py:617-621` | `low` | `patch` | Verified: `p.startswith(".github/workflows/")` accepts nested subdirectories whereas GitHub Actions and Builds' `docs_check.py:39-40` only recognize direct files under `.github/workflows/`. |

## Design Notes

- Reuse `scripts/registry_sources.py` (`source_pins`, `GitTree`, `RULE`, `git`) and `scripts/validate_registry.py` (`visible_lines`, `navigation`, `rule_catalog`) instead of duplicating Git reading or Markdown stripping.
- Checked pages per repo follow AD-6: root `README.md`, each `README.md` beside a `.csproj` under `src/`, and repo-local `docs/` Markdown files directly linked from root `README.md` (`Hexalith.Docs` `hub` profile covers `README.md` and `docs/*.md` linked from root/overview).
- GitHub heading slugs: strip inline Markdown/HTML, lowercase, retain Unicode word chars/spaces/hyphens, convert spaces to `-`, append `-1`, `-2` for duplicates.
- In `documentation.yml`, isolate `docs-check` in its own job checking out `Hexalith.Docs` to `repo/` and `Hexalith/Hexalith.Builds` (`acefd8f54695ad722e0a339881a90906c9dc173d`) to `builds/` so `docs_check.py` sees a clean Docs tree.

## Verification

**Commands:**
- `python3 scripts/validate_registry.py` -- expected: exit 0, 21 entries validated, 0 inventories pending
- `python3 scripts/validate_registry.py --check-sources` -- expected: exit 0, all 21 pins and `D-*` IDs verified
- `python3 -m unittest discover -s scripts/tests` -- expected: exit 0, all 54 existing + new tests pass
- `python3 scripts/docs_paired_check.py --mode warn` -- expected: exit 0, JSONL findings + summary across all 21 pins
- `python3 scripts/docs_paired_check.py --repo Hexalith.Docs --mode warn` -- expected: exit 0, `submodules: false` parity
- `python3 references/Hexalith.Builds/Github/lib/docs_check.py --root . --mode warn --repository Hexalith/Hexalith.Docs` -- expected: exit 0, matches hosted `v6.18.1` job
- `python3 scripts/calibrate_planning.py --output _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/calibration-21-repos.md` -- expected: exit 0, writes 21-repo calibration report
- `python3 scripts/live_link_check.py --repo Hexalith.Docs --dry-run` -- expected: exit 0, prints deduplicated URLs offline
