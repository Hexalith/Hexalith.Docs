---
id: 9
type: story
title: "Wire Docs CI workflows and harden live-link, agent-rule, and calibration checks"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R2, R10, R12, R13, R16, R20]
invariants: [NFR-5, NFR-9]
context: [_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/launch-ledger.md, _bmad-output/initiative-docs/deferred-work.md, docs/documentation-standard.md, docs/development.md]
after: [4]
refined: true
hitl: false
risk: medium
---

# Wire Docs CI workflows and harden live-link, agent-rule, and calibration checks

## Description

Maintainers run config-driven Docs CI workflows, reliable live-link, agent-rule (reusing Story `2.4`'s bounded summary helper), and planning-calibration scripts, and local working-tree checks for `Hexalith.Docs` in one cohesive update that batches all `.github/` workflow edits together.

## Requirements

- **R2 — Raw Git calibration reads:** WHEN verifying file identity during planning calibration, the calibration tool shall read committed Git bytes without BOM stripping.
- **R2 — Escaped calibration tables:** WHEN writing Markdown table cells, the calibration tool shall escape pipe characters across candidate patterns and finding rows.
- **R10 — Config-driven workflow mode:** WHEN the Docs documentation workflow runs, both workflow jobs shall read enforcement mode from `.github/hexalith-docs.json`.
- **R12 — Agent-rule bounded summary:** WHEN the agent-rule verifier writes a job summary, it shall reuse the bounded summary helper from Story `2.4`.
- **R12 — Sibling CLI repository deduplication:** IF a caller passes duplicate `--repo` flags to the agent-rule or live-link checker, THEN each script shall emit findings once.
- **R13 — Pinned lychee version check:** WHEN the live-link checker invokes `lychee`, it shall verify version `v0.24.2` before reporting results.
- **R13 — Consistent URL fragment handling:** WHEN deduplicating live external links, the live-link checker shall strip `#fragment` suffixes unless `--include-fragments` is enabled.
- **R13 — Paginated issue lookup:** WHEN updating the pinned live-link issue, the live-link checker shall paginate open GitHub issues beyond page one.
- **R13 — Single-repo live-link failure exit:** IF single-repo `--repo` live-link verification finds broken links, THEN the live-link checker shall exit non-zero by default.
- **R13 — Weekly live-link non-blocking exit:** WHEN `--weekly` live-link verification finds broken external links, the live-link checker shall exit zero after reporting them.
- **R13 — Safe live-link archive extraction:** WHEN the weekly live-link workflow extracts the `lychee` archive, the shell step shall avoid `pipefail` SIGPIPE failures.
- **R16 — Structured agent-rule audit:** WHEN the agent-rule verifier writes an audit report, it shall classify findings from structured categories rather than hint text.
- **R16 — Clean CI marker stripping:** WHEN stripping CI marker blocks from agent entry points, the agent-rule verifier shall collapse duplicate blank lines at the splice site.
- **R16 — Canonical marker error reporting:** IF the canonical agent baseline contains malformed markers, THEN the agent-rule verifier shall report those errors without duplicating findings.
- **R16 — Link-safe reachability matching:** WHEN checking agent rule reachability, the agent-rule verifier shall match Markdown reference links, link titles, and GitHub URLs while ignoring inline code spans.
- **R20 — Local working-tree parity:** WHEN checking `Hexalith.Docs` locally, the paired checker and agent-rule verifier shall read working-tree regular files by default.
- **R20 — Working-tree symlink rejection:** IF a local working-tree check encounters a symlink in `Hexalith.Docs`, THEN the checker shall fail validation.
- **R20 — Committed revision opt-in:** WHEN a caller passes `--committed`, the paired checker and agent-rule verifier shall read `Hexalith.Docs` files from committed `HEAD`.
- **R20 — Pinned audit-report reads:** WHEN a caller passes `--audit-report`, the agent-rule verifier shall read `Hexalith.Docs` files from committed `HEAD` by default.
- **R20 — Working-tree documentation:** WHEN contributors read `docs/development.md`, the guide shall document working-tree default checks versus `--committed` checks for `Hexalith.Docs`.
- **R20 — Shared script CLI convention:** WHEN contributors read `docs/development.md`, the guide shall state shared CLI flags for Docs hub, module name, and checkout path.
- **R20 — Script modularization guideline:** WHEN contributors read `docs/development.md`, the guide shall state a 1,000-line modularization threshold for scripts.
- **R20 — Deferred-work cleanup:** WHEN this story lands, the commit shall remove the resolved Story `2.1` entry from the deferred-work ledger.

## Invariants & Boundaries

- Binding invariants: `NFR-5` (one source per rule), `NFR-9` (contained agent actions).
- Must not change: sibling repositories, `references/*`, built Story `2.1`–`2.3` plans, Python 3.12+ standard-library-only offline execution, existing CLI flag backwards compatibility on shipped scripts (`--repo`, `--repo-root`), or `docs/module-registry.json` confirmation/sonar fields.
- Editing `.github/workflows/documentation.yml` and `.github/workflows/live-links.yml` changes `Hexalith.Docs` package inputs; follow the ledger inventory rule in `docs/development.md` so both workflow updates land in one commit and `Hexalith.Docs` inventory confirmation resets at most once.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R2 | Docs metadata file with UTF-8 BOM during calibration; regex pattern with `|` in `## Candidate Patterns` and finding snippets | Calibration matches committed raw Git bytes without BOM drift; regenerated `calibration-21-repos.md` has valid column counts across every table | Offline `unittest` + CLI run |
| R10, R13 | `.github/hexalith-docs.json` mode toggle across both `documentation.yml` jobs; `live-links.yml` archive extraction | `registry` uses `--mode config` and `docs-check` passes `.github/hexalith-docs.json` mode to Builds `docs_check.py`; `live-links.yml` avoids `pipefail` SIGPIPE | Workflow inspection + offline `unittest` |
| R12, R13 | Fragmented external URLs with and without `--include-fragments`; mismatched `lychee --version`; mocked >100 open GitHub issues; broken link in `--repo` vs `--weekly`; duplicate `--repo` flags | Fragments deduplicate; wrong `lychee` version fails; paginated issue found on page 2+; `--repo` exits non-zero while `--weekly` exits 0; duplicate `--repo` deduplicated | Offline `unittest` + CLI dry-run |
| R12, R16, NFR-9 | Audit report fixtures with non-zero findings; mid-file CI markers preserving file line numbers; malformed canonical `AGENTS.md` markers audited against `Hexalith.AI.Tools` and sibling repos; Markdown reference links, link titles, and GitHub URLs vs inline code; `--summary` cap; CLI invocation of agent-rule verifier across `warn`, `fail`, `config`, and `--audit-report` modes | Structured categories drive audit counts without altering AD-8 JSON output; clean marker diffs keep accurate line numbers; canonical marker errors reported once without duplication; summary stays below 256 KiB; all CLI modes exit as expected | Offline `unittest` |
| R20, NFR-5 | Local working-tree edit in `Hexalith.Docs` with default vs `--committed` vs `--audit-report`; symlink in working tree; updated `docs/development.md`; `deferred-work.md`; real-disk `NFR-5` unit test | Default local checks inspect working-tree regular files and fail on working-tree symlinks; `--committed` and `--audit-report` read `HEAD`; `docs/development.md` documents working-tree vs `--committed`, CLI flags, and 1,000-line guideline; Story `2.1` deferral removed; `NFR-5` test passes | Offline `unittest` + CLI run |

Verify: Run `python3 -m unittest discover -s scripts/tests`, `python3 scripts/validate_registry.py --check-sources`, `python3 scripts/calibrate_planning.py --output _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/calibration-21-repos.md`, and `python3 scripts/live_link_check.py --repo Hexalith.Docs --dry-run`.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, Findings #2, #3, #4, #11, #13, #14, #15 and Action Items #4, #5, #7
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-6, AD-7, AD-8, AD-12
- evidence — _bmad-output/initiative-docs/launch-ledger.md
- deferred work — _bmad-output/initiative-docs/deferred-work.md
- standard — docs/documentation-standard.md, Author and review a page
- guide — docs/development.md, Build and test

## Notes

- Decision: 2026-12-19 — Split out from Story `2.4` so CI workflow edits (`.github/workflows/documentation.yml` and `.github/workflows/live-links.yml`), live-link/agent-rule/calibration hardening, local working-tree parity, `docs/development.md` updates, and `deferred-work.md` cleanup land together after Story `2.4` and in parallel with Story `2.5`, triggering at most one `Hexalith.Docs` inventory confirmation reset in `launch-ledger.md`.
- Decision: 2026-12-19 — Single-repo `live_link_check.py --repo <name>` exits non-zero (`1`) by default when broken links are found (no `--fail-on-broken` flag needed); `--weekly` continues exiting `0` on broken external links (failing only on script, tool, or API errors per AD-7).
- Decision: 2026-12-19 — Local `Hexalith.Docs` checks in `docs_paired_check.py` and `verify_agent_rules.py` default to working-tree regular files (rejecting symlinks), with `--committed` to read `HEAD` and `--audit-report` pinned to committed `HEAD` by default; `docs/development.md` is updated to document this distinction.
- Decision: 2026-12-19 — Document shared CLI conventions (`--root` for Docs hub, `--module` for registry module name, `--repo-path` for checkout path) in `docs/development.md` for new scripts without breaking existing `--repo` / `--repo-root` flags on shipped scripts.
- Covers retrospective Action Items #4 (workflow config wiring, local parity, structured finding categories on paired checker for agent-rule audit without altering AD-8 JSON output, and missing unit tests for `live_link_check.update_pinned_issue`/`main()` and `verify_agent_rules.generate_audit_report`/`main()`), #5 (live-link, agent-rule, calibration hardening, and clearing `_bmad-output/initiative-docs/deferred-work.md`), and #7 (CLI flag and 1,000-line modularization guidance in `docs/development.md`).
