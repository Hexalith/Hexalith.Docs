---
title: 'Verify package examples and republishing'
type: feature
ticket: 2
created: '2026-12-19'
status: built
baseline_revision: 'edd0fddf5a1535a7597afad07a22e647dcd7d100'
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
  - docs/module-registry.json
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - _bmad-output/initiative-docs/launch-ledger.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R1, R3, R4, R5 (FR-12, FR-15, FR-16, FR-19, NFR-2, AD-3, AD-9, AD-11, AD-16, AD-18)

**Problem:** `scripts/verify_published_readmes.py` is hardcoded to two pilot repositories, reads mutable working-tree files rather than pinned/release-tag Git revisions, lacks per-ID evidence and offline `.nupkg` checks across the 16-publisher / 103-package inventory, and `Hexalith.Docs` lacks an AD-9 same-source README sample verifier.

**Approach:** Deliver the `Hexalith.Docs`-owned slice of Story 2.2: generalize `scripts/verify_published_readmes.py` to all 16 confirmed publishers (103 package IDs) with immutable Git revision/tag comparison, offline local-feed `.nupkg` verification, per-ID structured evidence/receipts, and Builds/McpCli route notes; add `scripts/verify_readme_samples.py` implementing AD-9 sample-fence validation, nuspec README checks, and isolated temporary-feed consumer execution; wire NFR-5/catalog registration; add offline unit tests; and update `docs/development.md` and `launch-ledger.md` with cross-repo handoffs.

## Decisions

1. **Repository boundary:** Implement `Hexalith.Docs`-owned scripts, tests, guide updates, and ledger handoffs only; track Builds' stage-3 CI step and `docs(readme)` selector, CiCd's `readmeSamples` knob/commit-lint delivery, pilot hook cleanup, owner release approval, and live NuGet gallery reviews as handoffs.
2. **Script split:** Keep NuGet/local-feed README verification in `scripts/verify_published_readmes.py` (preserving `STABLE` for `scripts/inventory.py`) and put AD-9 same-source sample verification in `scripts/verify_readme_samples.py`, sharing `.nupkg`/mapping helpers and registering both in `registry_sources.py` (`DOCS_CHECKERS`, `CATALOG`).
3. **Immutable sources:** Default `verify_published_readmes.py` to reading mapped READMEs from each publisher's `ownerConfirmation.sourceRevision` via offline Git (`GitTree`), with `--revision <tag-or-sha>` for release tags and `--working-tree` only when explicitly requested.
4. **Honest credit:** Keep `launch-ledger.md` at `0 of 103 verified` (`0 of 21` Level 1); emit candidate ledger receipts with an explicit NFR-2 reminder to inspect rendered GitHub and NuGet pages/links before recording credit.

## Boundaries & Constraints

**Always:**
- Python ≥ 3.12 stdlib only under `scripts/` (`unittest` in `scripts/tests/`); all unit tests run offline with no network or fixed `.NET` SDK dependency.
- Preserve `STABLE` and existing helper compatibility in `scripts/verify_published_readmes.py`; never leak URLs, response bodies, or credentials in `VerificationError`.
- Require `packages.ownerConfirmation.status == "confirmed"` and exact ID/count match across all 16 publishers (103 IDs); missing packages or version mismatches fail and withhold receipt.
- Register new checker scripts in `scripts/registry_sources.py` (`DOCS_CHECKERS` and `CATALOG`) for NFR-5 16-rule catalog parity.
- Preserve route annotations for `Hexalith.Builds` (Story 3.5) and `Hexalith.McpCli` (Story 3.14 hold).
- Never link `_bmad-output/` or expose planning IDs in public docs (`README.md`, `docs/`) or commits; never edit `references/*`, sibling repos, or registry confirmation/category/sonar fields.

**Never:**
- Never edit sibling repos (`../builds`, `../cicd`, `../bmadskills`) or `references/*`.
- Never add live `api.nuget.org` calls to `.github/workflows/documentation.yml`.
- Never touch Story `2.3` (`Establish trustworthy signals and agent rules`: 5-badge tracing, SonarQube/FR-40, `AGENTS.md`/`CLAUDE.md`/`.github/copilot-instructions.md` sync, fresh-clone exemptions, vocabulary rewrite) or Stories `3.5`/`3.14` module migrations.
- Never fabricate live NuGet gallery reviews, nightly runs, or republish credit.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| R3, R4 | Confirmed 16-publisher / 103-ID selection | Registry with 16 confirmed publishers (103 IDs, 19 `projectReadmes`) and 5 non-publishers | Default selects all 16 publishers; `--module <pub>` selects one; each ID maps to `projectReadmes` or root `README.md` | Pending inventory, unknown module, or non-publisher `--module` exits 1 with `VerificationError` |
| R1, R3, R4 | Release-tag & NuGet comparison | Publisher + `--revision <tag-or-sha>` + `--version <ver>` + mocked NuGet responses | Resolves revision offline via Git, compares normalized nuspec README bytes to mapped source, emits per-ID evidence (`packageId`, `version`, `mappedSource`, `nuspecReadme`, `nugetPageUrl`, route) and candidate receipt | Missing package (404/prerelease-only), version mismatch, bad nuspec `<readme>`, or byte diff marks ID `FAIL`, exits 1, withholds receipt |
| R1, R4 | Offline local-feed `.nupkg` check | `--module <pub> --local-feed <dir>` with `.nupkg` files | Validates `<id>`, `<version>`, `<readme>` target, and README bytes offline for every expected ID | Missing `.nupkg`, bad `<readme>`, or byte diff exits 1 |
| R5 | AD-9 sample fence extraction | Root `"Use the package"` and package `## Usage` with optional `sh` install + `csharp+` -> `text` (+ optional prompt after `text`) | Extracts ordered `csharp` blocks (type files + `Program.cs`) and one expected-output `text` block; allows prose between fences | Prompt (`You are running a Hexalith quickstart.`) directly after `csharp`, wrong fence between `csharp` and `text`, or missing `text` fails (`D-QUICKSTART`/`D-PROMPT`) |
| R5 | Isolated temp-feed consumer run | Same-source feed at unique local version + `global.json` SDK major + compiled sample | Writes `<clear/>`-only `NuGet.Config` + private cache, targets `net<major>.0`, compiles earlier `csharp` blocks as type files and last as `Program.cs`, compares stdout line by line | Compile error, wrong nuspec README, or stdout mismatch fails even when library tests pass |
| R1, R3 | Special routes & NFR-5 parity | `Hexalith.Builds` / `Hexalith.McpCli` selected; `validate_registry.py --check-sources` | Reports Story 3.5 / 3.14 route notes; all `D-*` tokens in scripts resolve against the 16-rule catalog | Unknown `D-*` token fails `validate_registry.py --check-sources` |

</frozen-after-approval>

## Code Map

- `scripts/verify_published_readmes.py` (L1–174) -- Replace `PILOTS` hardcode with registry-confirmed publishers; add Git revision loading, `--local-feed`, `--revision`, `--working-tree`, `--json`, candidate receipts, and Story 3.5/3.14 route notes. Keep `STABLE` intact for `scripts/inventory.py:6`.
- `scripts/verify_readme_samples.py` (new) -- AD-9 sample-fence validator, local-feed nuspec README check (reusing `verify_published_readmes` helpers), and isolated temp-feed `dotnet` pack/restore/build/run verifier using `registry_sources` (`GitTree`, `package_projects`).
- `scripts/registry_sources.py` (L13–20 `DOCS_CHECKERS`, `CATALOG`; L291–312 `check_source`) -- Add `scripts/verify_readme_samples.py` and `scripts/verify_published_readmes.py` to `DOCS_CHECKERS` and `CATALOG`.
- `scripts/inventory.py` (L6, L16–28) -- Keep `STABLE` import and ledger parser unchanged; reuse `inventory_confirmed` contract.
- `scripts/tests/test_verify_published_readmes.py` (L1–89), `scripts/tests/test_verify_readme_samples.py` (new), `scripts/tests/test_registry_sources.py` (L455–480) -- Offline `unittest` coverage for every matrix row and expanded `DOCS_CHECKERS`.
- `docs/development.md` (L66, L95–107) & `_bmad-output/initiative-docs/launch-ledger.md` (L302–324, L342) -- Maintainer docs and Story 2.2 handoff summary/table.

## Tasks & Acceptance

**Execution:**
- [x] `scripts/verify_published_readmes.py` -- Generalize from 2 pilots to all 16 confirmed publishers (103 IDs), add immutable Git source reading (`--revision`, default `ownerConfirmation.sourceRevision`, optional `--working-tree`), `--local-feed`, `--json` per-ID evidence + candidate receipt, and Builds/McpCli route annotations -- Satisfies R1, R3, R4, AD-3, AD-11, AD-16, NFR-2.
- [x] `scripts/verify_readme_samples.py` -- Implement AD-9 sample extraction/validation (`"Use the package"`, `## Usage`, `--section`), shared nuspec README check, and isolated temp-feed `dotnet` pack/restore/build/run with `<clear/>` `NuGet.Config`, SDK-major TFM from `global.json`, and line-by-line stdout comparison -- Satisfies R1, R4, R5, AD-3, AD-9.
- [x] `scripts/registry_sources.py` -- Add `scripts/verify_readme_samples.py` and `scripts/verify_published_readmes.py` to `DOCS_CHECKERS` and `CATALOG` -- Satisfies NFR-5 and `--check-catalog`.
- [x] `scripts/tests/test_verify_published_readmes.py`, `scripts/tests/test_verify_readme_samples.py`, `scripts/tests/test_registry_sources.py` -- Unit-test every I/O & Edge-Case Matrix row offline -- Proves deterministic compliance.
- [x] `docs/development.md`, `_bmad-output/initiative-docs/launch-ledger.md` -- Update public maintainer guide (no `_bmad-output/` or planning IDs) and record Story 2.2 Docs slice + Builds/CiCd/pilot/Builds-3.5/McpCli-3.14/NFR-2 handoffs in `launch-ledger.md` at `0 of 103 verified` -- Completes documentation and handoff traceability.

**Acceptance Criteria:**
- R1, R3, R4: WHEN `scripts/verify_published_readmes.py` runs without `--module`, it shall target all 16 confirmed publishers (103 IDs), verify nuspec-selected README bytes against mapped source at each confirmed/specified Git revision, and report per-ID version, verified/expected count, NuGet page URL, and route notes.
- R1, R4: WHEN `scripts/verify_published_readmes.py --module <name> --local-feed <dir>` runs offline, it shall verify every expected ID's `.nupkg` `<id>`, `<version>`, `<readme>` target, and README bytes without accessing `api.nuget.org`.
- R5: WHEN `scripts/verify_readme_samples.py` inspects or executes README samples, it shall enforce AD-9 (`csharp+` followed directly by one non-prompt `text` block), pack a unique non-public version into an isolated temp feed, compile/run in a `<clear/>`-only consumer targeting the SDK major, and fail on broken samples, output mismatch, or bad nuspec README selection.
- R1, R3: WHEN `python3 scripts/validate_registry.py --check-sources` and `python3 -m unittest discover -s scripts/tests` run, all tests and NFR-5 rule-table checks shall pass and `launch-ledger.md` shall stay valid at `0 of 103 verified` with all cross-repo handoffs documented.

## Implementation Notes

- Implemented the `Hexalith.Docs`-owned slice: generalized `scripts/verify_published_readmes.py` across all 16 confirmed publishers (103 package IDs, 19 `projectReadmes`) with offline Git revision/tag loading, `--local-feed`, `--working-tree`, structured `--json` evidence + candidate receipts, and advisory `Hexalith.Builds`/`Hexalith.McpCli` route notes; added `scripts/verify_readme_samples.py` for AD-9 sample-fence validation, nuspec README verification, and isolated temp-feed `.NET` pack/restore/build/run; registered both scripts in `scripts/registry_sources.py` (`DOCS_CHECKERS`, `CATALOG`); added/expanded offline tests (94 total passing); and updated `docs/development.md` and `_bmad-output/initiative-docs/launch-ledger.md` (preserving `0 of 103 verified` with all cross-repo handoffs).
- Addressed all 6 verified Quick-review findings (1 high, 5 medium) via targeted patches and re-ran full offline verification plus the 3-case synthetic `.NET` 11.0.100 SDK smoke test.

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick`) — verdicts: 1 high, 5 medium, 0 low, 0 false, 0 maybe-false

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| `scripts/verify_readme_samples.py:421,534` (`pack_projects` & `resolve_target_framework` omit `cwd=str(repo_root)`) | `medium` | `patch` | Confirmed both `runner(...)` calls omit `cwd=str(repo_root)`, so running `--repo <repo-path> --pack` from `Hexalith.Docs` root ignores `<repo-path>/global.json`. |
| `scripts/verify_readme_samples.py:482,959-965` (`discover_packable_projects` over-broad `src/` match & `verify_samples` swallowing `SampleError`) | `high` | `patch` | Confirmed line 482 diverges from `registry_sources.py:224` (breaks on `Hexalith.Builds` AppHost `.csproj` under `src/hosts/`) and lines 959-965 swallow `SampleError`, silently falling back to an empty expected package map in `--local-feed` mode (R1, R4, AD-3). |
| `scripts/verify_readme_samples.py:331-379` (`extract_samples` `"after_output"` fence state-machine bugs) | `medium` | `patch` | Confirmed `"after_output"` accepts non-`text` / duplicate prompt blocks, leaks `install_packages`/`consumer_name` across samples, and ignores trailing install blocks without a following `csharp` sample (R5, AD-9). |
| `scripts/verify_readme_samples.py:868-879,899-911` (`--all-readmes` package ID discovery & AD-18 legacy README handling) | `medium` | `patch` | Confirmed non-`--module` `--all-readmes` uses directory names beside any `.csproj` instead of packable `project_id`s, and unconditional `## Usage` extraction fails on AD-18 legacy obsolescence READMEs listed in `projectReadmes` (e.g., `Hexalith.Memories.Cli`/`.Mcp`). |
| `scripts/verify_readme_samples.py:499-500,945-953` (`mapped_readme_paths` ignores `--project` subset when `--module` is set) | `medium` | `patch` | Confirmed combining `--module <name> --pack --project <csproj>` packs only explicit projects while `mapped_readme_paths` demands the full module inventory. |
| `scripts/verify_published_readmes.py:440,627-650` & `scripts/verify_readme_samples.py:1039-1041` (`--json` error output, mislabeled runtime errors, repeated local-feed scans) | `medium` | `patch` | Confirmed `--json` writes plain text to stderr on error paths in both scripts, `verify_published_readmes.py:648-650` mislabels `evaluate_module` runtime errors as unreadable registry, and `scan_local_feed` re-reads `.nupkg`s once per publisher in multi-module runs. |

## Design Notes

- **AD-9 fence sequence:** Leading install fences (`sh`/`bash`) and explanatory prose are allowed. Once a `csharp` fence starts a sample group, consecutive `csharp` fences become `SampleTypes1.cs`, …, `Program.cs`, and the **very next fence** must be a `text` fence not starting with `You are running a Hexalith quickstart.`. Any prompt fence directly after `csharp`, intermediate non-`csharp` fence, or missing `text` output fails with `D-QUICKSTART`/`D-PROMPT`.
- **Feed isolation:** Pack with a unique local version (`0.0.0-sample.<utc>.<pid>` or `--version`), write `NuGet.Config` clearing `<packageSources>` and `<fallbackPackageFolders>` with only the temp feed added, and pass `--packages <temp-cache>`.
- **Compatibility & routes:** Preserve `STABLE`, `VerificationError`, `latest_stable`, `package_readme`, `normalize`, `approved_files`, and `verify_module` backwards compatibility. Surface advisory route notes for `Hexalith.Builds` (Story 3.5 qualifying release + HTTPS receipt) and `Hexalith.McpCli` (Story 3.14 Platform/McpCli AD-11 hold).

## Verification

**Commands:**
- `python3 -m unittest discover -s scripts/tests -v` -- expected: all existing + new tests pass offline.
- `python3 scripts/validate_registry.py --check-sources` -- expected: `Validated 21 module registry entries, 0 inventories pending`.
- `python3 scripts/docs_paired_check.py --repo Hexalith.Docs --mode warn` -- expected: exit 0 with no new findings on `docs/development.md`.
- Synthetic local `.NET` SDK smoke test: run `python3 scripts/verify_readme_samples.py --pack` against a self-contained temp package (2 `csharp` blocks + 1 `text` block, zero external deps) -- expected: passes on matching output/README and fails when output or nuspec README is broken.
