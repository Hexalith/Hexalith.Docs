---
title: 'Establish trustworthy signals and agent rules'
type: feature
ticket: '3'
created: '2026-12-19'
status: built
baseline_revision: 'c31a2a0a20b029eb7ccaefb4fb021051cbdcf872'
route: full
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - docs/documentation-standard.md
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - _bmad-output/initiative-docs/launch-ledger.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R6, R7, R8, R15, R16, R17, R18, R19 (FR-38, FR-39, FR-40, FR-47, FR-48, FR-49, FR-50, FR-63; NFR-3, NFR-5, NFR-9; AD-8, AD-12, AD-17)

**Problem:** Offline checks miss the 5-badge limit, disallowed badge hosts, `shields.io` CI/NuGet/license traceability, Sonar metric and admitted-workflow gating, 3-way agent entry-point parity, AI.Tools 100-line doc-rule checks, quickstart prompt confinement checks, and `"business module"` / `"domain module"` terminology checks. Public docs omit the `"business module"` ↔ `"domain module"` mapping, and `templates/quickstart-prompts.md` contradicts `verify_readme_samples.py` on prompt fence labels.

**Approach:** Deliver the `Hexalith.Docs` slice: extend `scripts/docs_paired_check.py` for full `D-BADGE`, `D-IDENTITY`, and `D-PROMPT`/`D-QUICKSTART` checks; add `scripts/verify_agent_rules.py` for 3-way entry-point parity, marker handling, AD-12 quickstart exception, and pinned `Hexalith.AI.Tools` rule checks; document the `"business module"` ↔ `"domain module"` mapping and align guides/templates; and record a 21-repo baseline audit plus cross-repo handoffs in `launch-ledger.md`.

## Boundaries & Constraints

**Always:**
- Python 3.12+ stdlib only (`unittest` under `scripts/tests/`); offline Git reads via `scripts/registry_sources.py`.
- Register `scripts/verify_agent_rules.py` in `scripts/registry_sources.py` (`DOCS_CHECKERS`, `CATALOG`) for NFR-5 catalog checks against the single 16-rule table in `docs/documentation-standard.md`.
- Emit JSONL `{repository, file, line, rule, level, hint}` citing only existing `D-*` IDs; keep `D-BADGE` non-suppressible.
- Keep public docs (`docs/`, `templates/`) and commits free of `_bmad-output/` links and planning IDs; use LF endings.
- Preserve `Hexalith.Docs` `edd0fdd` inventory confirmation and honest ledger state (`0 of 21` Level 1, `0 of 103` packages, FR-40 open, Gate 7 open).

**Never:**
- Never edit `references/*` or sibling repos (`Hexalith.AI.Tools`, `Hexalith.CiCd`, `Hexalith.Builds`, `Hexalith.BmadSkills`); record cross-repo deliverables as ledger handoffs.
- Never edit `docs/module-registry.json`, `README.md`, `AGENTS.md`, `CLAUDE.md`, or `.github/*` (entry points are maintainer-owned per AD-12; `.github/` edits invalidate `edd0fdd`).
- Never close FR-40 or Gate 7, or reach into Epic 3 migrations (`3.1`–`3.21`), Epic 4 trials (`4.1`–`4.2`), or Epic 5 org/launch gates (`5.1`–`5.2`).

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R6 | Badge count > 5 or disallowed type | Root `README.md` with 6+ badges or Coverity/Codacy/Discord/stars/tag | `D-BADGE` `fail` per disallowed badge and on badge #6+ | Never suppressible |
| R7 | CI workflow badge | `badge.svg` or `img.shields.io/github/actions/workflow/status/...` | Pass if `Hexalith/<repo>`, exists in `.github/workflows/`, matches `badges.workflow` (and `ci.yml` for `CiCd`), and runs on default-branch `push` | Else `D-BADGE` `fail` |
| R7 | NuGet & license badges | `img.shields.io/nuget/v/<pkg>` (`vpre/`), license badge vs registry | Pass if stable `<pkg>` in `packages.ids` (and NuGet link matches) and `badges.licenseFile` exists for this repo | Else `D-BADGE` `fail` |
| R8 | SonarQube Cloud badge | `sonarcloud.io/api/project_badges/...` | Pass only if metric in `{alert_status, coverage}`, `badges.sonarKey` matches, AND repo workflows contain a Sonar scan step | Else `D-BADGE` `fail` (even with legacy `sonarKey`) |
| R15, R17, NFR-5 | Pinned AI.Tools doc rules | `references/Hexalith.AI.Tools` tree | Check reachable doc rules file `<= 100` lines, valid catalog `D-*` IDs, aligned terms + `"domain module"` mapping | Emit `D-ENFORCEMENT` / `D-IDENTITY` findings |
| R16, R19 | Entry-point parity & markers | `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` | Strip `<!-- hexalith-cicd:begin/end -->`; report identical `<!-- bmad:context -->` as `report`; check 3-way parity, AI.Tools baseline match, and AD-12 quickstart exception | `fail` on missing file, divergence, unclosed marker, or baseline drift |
| R18 | Public vocabulary | Checked page with `"domain module"` | Allow when paired with `"business module"` mapping; else `D-IDENTITY` `report` | Never repeat `D-*` IDs outside standard's rule table |
| R19, NFR-9 | Quickstart prompts | Prompt fence or `Run it` on checked page | `D-PROMPT`/`D-QUICKSTART` `fail` if >10 lines, missing `You are running a Hexalith quickstart.`, or `aspire run` outside `Hexalith.Platform`; `report` missing confinement/secret cues | 0 findings on `Hexalith.Docs` |

</frozen-after-approval>

## Code Map

- `scripts/docs_paired_check.py` -- `check_registry_rules` (L650–820), `WORKFLOW_BADGE_RE`/`SONAR_BADGE_RE` (L26–34), `validate_suppressions` (L325–365). Extend with full badge parsing/tracing, `D-IDENTITY` vocabulary check, and `D-PROMPT`/`D-QUICKSTART` checks.
- `scripts/verify_agent_rules.py` -- New offline CLI/module for 3-way entry-point parity, marker blocks, canonical AI.Tools baseline + quickstart exception, AI.Tools `<= 100`-line / catalog-ID / vocabulary checks, and optional Markdown audit output. Reuse `scripts/registry_sources.py` and `validate_registry.rule_catalog`.
- `scripts/registry_sources.py` -- Add `"scripts/verify_agent_rules.py"` to `DOCS_CHECKERS` (L13–19). Do not change `package_input()` (L96–98).
- `scripts/tests/test_docs_paired_check.py`, `scripts/tests/test_verify_agent_rules.py` -- Unit tests covering every matrix row and CLI option offline.
- `docs/overview.md` (L3), `docs/documentation-standard.md` (L13, L44), `templates/quickstart-prompts.md` (L12), `docs/development.md` -- Document `"business module"` ↔ `"domain module"` mapping, name all 3 entry points & AI.Tools doc rules, fix L12 fence prose (`text` fence matching L14 and `verify_readme_samples.py:336-341`), document new CLI.
- `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/signals-and-agents-audit-21-repos.md` and `_bmad-output/initiative-docs/launch-ledger.md` -- 21-repo baseline audit + dated Story 2.3 ledger summary and cross-repo handoffs.

## Tasks & Acceptance

**Execution:**
- [x] `scripts/docs_paired_check.py` -- Add 5-badge limit, allowed-set classification (`badge.svg`/`shields.io` workflow + default-branch `push`, stable NuGet, license, Sonar metrics + admitted workflow), `D-IDENTITY` `"domain module"` check, and `D-PROMPT`/`D-QUICKSTART` checks -- Covers R6, R7, R8, R18, R19, NFR-3, NFR-9, AD-17.
- [x] `scripts/verify_agent_rules.py` -- Implement offline 3-way entry-point parity, marker handling, canonical AI.Tools + quickstart-exception check, AI.Tools `<= 100`-line / NFR-5 / FR-50 checks, and audit-report generator -- Covers R15–R19, NFR-5, NFR-9, AD-8, AD-12.
- [x] `scripts/registry_sources.py` -- Register `scripts/verify_agent_rules.py` in `DOCS_CHECKERS` -- Enforces NFR-5 catalog parity.
- [x] `scripts/tests/test_docs_paired_check.py` and `scripts/tests/test_verify_agent_rules.py` -- Unit-test all matrix cases and CLI modes -- Proves offline edge-case behavior.
- [x] `docs/overview.md`, `docs/documentation-standard.md`, `templates/quickstart-prompts.md`, `docs/development.md` -- Document `"business module"` ↔ `"domain module"` mapping, align agent/prompt guidance, and document CLI usage -- Covers R18, R19, NFR-9.
- [x] `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/signals-and-agents-audit-21-repos.md` and `_bmad-output/initiative-docs/launch-ledger.md` -- Generate 21-repo baseline audit and append Story 2.3 ledger summary + cross-repo handoffs -- Leaves FR-40 and Gate 7 honestly open.

**Acceptance Criteria:**
- R6, R7, R8, NFR-3: WHEN `docs_paired_check.py` scans any pinned root `README.md`, it shall enforce the 5-badge limit, allowed set, live-source/default-branch/admitted-Sonar traceability, and `D-BADGE` non-suppressibility.
- R15–R17, R19, NFR-5, NFR-9: WHEN `verify_agent_rules.py` audits pinned repos and `Hexalith.AI.Tools`, it shall verify 3-way entry-point parity (permitting `hexalith-cicd`, reporting identical `bmad:context`), canonical + quickstart-exception alignment, and AI.Tools `<= 100`-line catalog-valid rules.
- R18: WHEN a reader opens `docs/overview.md` or `docs/documentation-standard.md`, public docs shall use `"business module"` / `"technical module"` and explicitly document how `"business module"` maps to `"domain module"`.
- NFR-5, R8, R16: WHEN offline checks run on `Hexalith.Docs` and the 21 pins, `validate_registry.py --check-sources`, `docs_paired_check.py --repo Hexalith.Docs --mode warn`, `verify_agent_rules.py --repo Hexalith.Docs --mode warn`, and `unittest` shall exit 0, and `launch-ledger.md` shall record exact 21-repo baseline counts with FR-40 and Gate 7 open.

## Implementation Notes

- Delivered the `Hexalith.Docs` verification, documentation, and 21-repository baseline audit slice (`scripts/docs_paired_check.py`, `scripts/verify_agent_rules.py`, `scripts/registry_sources.py`, unit tests, public docs/templates, `signals-and-agents-audit-21-repos.md`, and `launch-ledger.md`).
- Applied all 12 `quick` review patches (prompt fence state reset, negated chat-secret check, zero-offset/flow YAML push parsing, HTML badge unescaping, CI/Sonar destination link validation, reference-style badge extraction, plural `quickstarts?`, deduplicated AI.Tools canonical findings, original file line numbers on entry-point diffs, visible-line/fragment doc-rules reachability, dynamic audit report labels, and `docs/development.md` CI wording).
- Preserved `Hexalith.Docs` `edd0fdd` inventory confirmation (zero edits to `.github/`, `references/`, `README.md`, `AGENTS.md`, `CLAUDE.md`, or `docs/module-registry.json`) and kept FR-40 and Gate 7 honestly open with explicit cross-repository handoffs.

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick`) — Verdicts: 1 high, 10 medium, 1 low, 0 false, 0 maybe-false

| # | Location | Verdict | Route | Evidence & Action |
|---|---|---|---|---|
| 1 | `scripts/docs_paired_check.py:1345-1356, 1419-1431` | `high` | `patch` | Verified: `last_prose_line` is never cleared on fence open/close, so prose mentioning `prompt` before a `csharp`/`sh` fence bleeds into the adjacent AD-9 output `text` block and falsely flags it under `D-PROMPT`. Patched by resetting `last_prose_line = ""` when a fence opens. |
| 2 | `scripts/docs_paired_check.py:90-97, 1403-1413` | `medium` | `patch` | Verified: `SECRET_UNSAFE_CHAT_RE` matches negated safe instructions (`"Do not paste secrets into chat."`), causing false `D-PROMPT` reports. Patched to ignore negated verbs (`never`, `do not`, `don't`, `without`, `not`). |
| 3 | `scripts/docs_paired_check.py:826-845, 868-880` | `medium` | `patch` | Verified: `_parse_yaml_list_field` and top-level `on:` stop on zero-offset YAML block sequences (`branches:\n- main`), and inline flow `on: { push: { branches: [develop] } }` returns `True` without checking filters. Patched both YAML paths. |
| 4 | `scripts/docs_paired_check.py:766-788` | `medium` | `patch` | Verified: HTML `src`/`href`/`alt` attributes are not passed through `html.unescape()`, breaking `&amp;metric=` and `&amp;branch=` query parsing. Patched with `html.unescape()`. |
| 5 | `scripts/docs_paired_check.py:1049-1099, 1182-1237` | `medium` | `patch` | Verified: `badge.link_url` is unchecked for CI badges and only checked on `sonarcloud.io` with `id=` for Sonar badges, missing `D-BADGE` destination verification. Patched to validate CI and Sonar link destinations when present. |
| 6 | `scripts/docs_paired_check.py:731-790` | `medium` | `patch` | Verified: `extract_badges` ignores Markdown reference-style image links (`[![alt][ref]][link]`), bypassing the 5-badge limit and `D-BADGE` checks. Patched to resolve `REF_DEF_RE` definitions in `extract_badges`. |
| 7 | `scripts/verify_agent_rules.py:41, 153-159` | `medium` | `patch` | Verified: `QUICKSTART_WORD_RE` omits `s?`, falsely failing plural `"quickstarts"` even on its own docstring text. Patched to `\bquickstarts?\b`. |
| 8 | `scripts/verify_agent_rules.py:187-218, 412-429, 629-646` | `medium` | `patch` | Verified: `load_canonical_baseline` and `check_repo_entry_points` both emit missing-`AGENTS.md` and marker errors on `Hexalith.AI.Tools`, duplicating findings and counts. Patched so `load_canonical_baseline` emits only the canonical-specific `bmad:context` prohibition. |
| 9 | `scripts/verify_agent_rules.py:140-150, 424-427, 454-466, 535-549` | `medium` | `patch` | Verified: `check_repo_entry_points` discards `_kept_lines` and reports stripped-text line numbers instead of actual file line numbers on parity/canonical diffs. Patched to map diff indices through original line numbers. |
| 10 | `scripts/verify_agent_rules.py:302` | `medium` | `patch` | Verified: reachability check scans raw text (matching HTML-commented links) and rejects valid `#fragment` links. Patched to scan `visible_lines` and accept optional `#fragment`. |
| 11 | `scripts/verify_agent_rules.py:739, 755, 764, 766, 773, 783` | `low` | `patch` | Verified: `generate_audit_report` hardcodes `21-Repository`, `(21 Repositories)`, `16-rule catalog`, and open-gate labels instead of deriving them from audited inputs/results. Patched to render dynamic counts and status. |
| 12 | `docs/development.md:20-27` | `medium` | `patch` | Verified: line 20 says CI runs the 4-command block including `verify_agent_rules.py`, contradicting `.github/workflows/documentation.yml` (which runs `validate_registry.py`, `docs_paired_check.py`, and `unittest`). Patched wording to separate CI-run commands from the local `verify_agent_rules.py` check. |

## Design Notes

- **Badges:** Extract badge images from visible `README.md` lines (Markdown linked/standalone badge images and HTML `<img>` badge tags; ignore non-badge diagram images). Detect default-branch `push` in workflow YAML (absent `branches:` exclusion of `main`) and admitted Sonar scans (`sonarsource/` or `sonarscanner`/`sonar-scanner` in `.github/workflows/*.yml|*.yaml`).
- **Standalone agent checker:** Keep `scripts/verify_agent_rules.py` separate from the 1,196-line `scripts/docs_paired_check.py`, mirroring `verify_readme_samples.py`. Normalize CRLF→LF, strip BOM/trailing spaces, strip `<!-- hexalith-cicd:begin/end -->`, report identical `<!-- bmad:context -->` as `report` (`fail` if divergent/unclosed).
- **Rule table invariant:** `validate_registry.rule_catalog()` requires every `D-*` token in `docs/documentation-standard.md` to appear once, inside the single rule table; do not repeat `D-*` IDs in prose.

## Verification

**Commands:**
- `python3 scripts/validate_registry.py --check-sources` -- expected: `Validated 21 module registry entries, 0 inventories pending` (exit 0)
- `python3 -m unittest discover -s scripts/tests` -- expected: all tests pass (exit 0)
- `python3 scripts/docs_paired_check.py --repo Hexalith.Docs --mode warn` -- expected: 0 findings (exit 0)
- `python3 scripts/docs_paired_check.py --mode warn` -- expected: structured JSONL across all 21 pins (exit 0)
- `python3 scripts/verify_agent_rules.py --repo Hexalith.Docs --mode warn` -- expected: offline single-repo check passes (exit 0)
- `python3 scripts/verify_agent_rules.py --mode warn` -- expected: 21-repo entry-point & AI.Tools check completes (exit 0)

**Manual checks (if no CLI):**
- Confirm `docs/overview.md`, `docs/documentation-standard.md`, `templates/quickstart-prompts.md`, and `docs/development.md` have clear `"business module"` ↔ `"domain module"` mapping and zero `_bmad-output/` links or planning IDs.
- Confirm `git diff --name-only` touches zero files under `.github/`, `references/`, `README.md`, `AGENTS.md`, `CLAUDE.md`, or `docs/module-registry.json`.
