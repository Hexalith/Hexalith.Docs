---
id: 6
type: story
title: "Deliver full docs checker, sample step, and release selector in Builds"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R1, R2, R3, R5, R9, R11, R12, R13, R14, R20]
invariants: [NFR-5, NFR-7]
context: [_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/launch-ledger.md, docs/documentation-standard.md, docs/development.md]
after: [4, 5, 9]
refined: true
hitl: true
risk: medium
---

# Deliver full docs checker, sample step, and release selector in Builds

## Description

The Builds maintainer releases one tested tag that lets contributors reproduce documentation findings, run packaged README examples and select eligible module patches. The Docs maintainer pins that release in both the workflow and gitlink and verifies hosted parity.

## Requirements

- **R9 — Prepare** WHEN enabled, Builds shall check documentation offline between the stage-1 guard and restore, including repositories without solutions.
- **R11 — Profiles** WHEN running in managed CI, a repository’s own CI or a standalone caller, Builds shall apply the committed page profile.
- **R20 — Reproduction** WHEN source, checker, configuration and profile match, the local check shall reproduce the hosted result.
- **R9 — Scope** WHEN checking a repository, Builds shall judge the profile’s checked pages against every applicable checkout-local rule.
- **R1 — Rendering** IF a README violates a mechanical NuGet source rule, THEN Builds shall identify the offending line.
- **R2 — Planning** WHEN scanning visible content, Builds shall report the calibrated planning patterns on checked pages, the organization profile and community files.
- **R2 — Other docs** WHEN a planning match occurs on an unchecked documentation page, Builds shall report it without blocking.
- **R13 — Resolution** WHEN checking relative paths, fragments or absolute self-links, Builds shall resolve them within the checkout.
- **R13 — Broken targets** IF a local target, fragment or self-link ref is invalid, THEN Builds shall emit `D-LINK`.
- **R12 — Findings** WHEN reporting a finding, Builds shall emit one JSON line containing `file`, `line`, `rule`, `level` and `hint`.
- **R12 — Summary** WHEN writing a step summary, Builds shall keep the complete summary below 256 KiB.
- **R14 — Exception** WHEN applying suppressions, Builds shall honor only reasoned exact `D-PLANNING` matches for a pinned action or submodule SHA in the specified file.
- **R14 — Rejection** IF an exception is invalid, THEN Builds shall report the configuration error without hiding the finding.
- **R9 — Exit** WHEN evaluating findings, Builds shall block only for unsuppressed fail-level findings on checked pages in fail mode.
- **R9 — Rollout** WHEN introducing or widening a rule, Builds shall assign `report` until a later release qualifies for promotion under AD-8.
- **R5 — Stage 3** WHEN `readmeSamples` is true, Builds shall run one native sample step after successful unit tests before the `after-unit-tests` hook.
- **R5 — Packing** WHEN packing samples with `--no-restore`, Builds shall use that revision’s restored stage-2 Release outputs at a unique unpublished version in a temporary feed.
- **R1 — Archives** IF a fresh archive’s nuspec selects missing, ambiguous or stale README content, THEN Builds shall fail the sample step.
- **R5 — Extraction** WHEN reading “Use the package” or package `## Usage`, Builds shall extract every displayed sample using the amended AD-9 fence rules.
- **R5 — Framework** WHEN creating a README consumer, Builds shall use the .NET 11 SDK and target only `net11.0`. Reject any other `--tfm` before packing and check the isolated SDK before restore.
- **R5 — Isolation** WHEN restoring each fresh consumer, Builds shall use an empty private package cache with inherited sources and fallback folders cleared.
- **R5 — Mapping** WHEN generating `packageSourceMapping`, Builds shall map each verified local ID exclusively to `local-sample-feed`, including transitive dependencies.
- **R5 — External packages** WHEN resolving external dependencies or targeting packs, Builds shall use one explicit upstream mapped only to `*`.
- **R5 — Provenance** WHEN restore succeeds, Builds shall verify all local versions in `obj/project.assets.json` against `feed_versions` before building the consumer.
- **R5 — No fallback** IF a required local ID or exact version is unavailable locally, THEN Builds shall stop before execution without upstream substitution.
- **R5 — Result** WHEN executing a sample, Builds shall compare stdout line by line with the documented output.
- **R5 — Failure** IF extraction, restore, compilation, execution or output comparison fails, THEN Builds shall fail stage 3 even in docs warning mode.
- **R3 — Module** WHEN eligible module history contains only documentation changes including exact `docs(readme)`, Builds shall select a patch.
- **R3 — Other documentation** IF documentation-only history lacks `docs(readme)`, THEN Builds shall select no release.
- **R3 — Precedence** WHEN a release includes product changes, Builds shall preserve the highest applicable version increment.
- **R3 — Builds** WHEN selecting its own release, Builds shall exclude documentation, test and style changes.
- **R11 — Delivery** WHEN the combined tag ships, Docs shall pin both the checker workflow and direct Builds gitlink to its resolved commit.

## Invariants & Boundaries

- `NFR-5` — One source per rule.
- `NFR-7` — CI time budget.
- Account for all 16 catalog rules across local, paired, live and human checks. Module checks never consult Docs, its registry, sibling checkouts or live branches.
- **Builds** owns the checker, config validation, stage-3 integration, packaging and release analysis in a standalone Hexalith.Builds checkout. Use Python 3.12+ standard library for the checker. Keep variation in configuration. Use the existing reusable workflow. Hooks cannot call Builds.
- **Docs** owns both pins, the catalog audit, registry comparisons, cross-repository links at pinned revisions, scheduled live links and calibration. Keep `references/` read-only. Work in each owning repository separately.
- **CiCd** owns rendering managed settings and delivering the tested tag to 17 modules in Story 2.7, including commit lint, guards and the Sonar decision. AI.Tools owns Story 2.8. Pilot owners retain their hooks until the shared step ships and reaches them, then remove duplicate execution.
- Epic 3 owns migrations, owner-authorized nightly releases, all 103 package and gallery checks, the Builds tool receipts and the McpCli publisher hold. Caller rollout stays with BmadSkills (3.7) and the organization (5.1). This story grants no migration, republish or visibility approval.

## Verification

| Case / ID | Input or condition | Expected observable output | Method |
| --- | --- | --- | --- |
| R9, R11, R20 | Same clean SHA and released checker through managed prepare, local pre-push check and standalone CLI | Same records, suppression totals and exits. Guard failure stops preparation. A blocking finding stops restore. README-only checks run. | Offline fixtures and hosted job logs |
| R9, R11 | `module`, `hub`, `org` fixtures | Root README, READMEs beside any `src/**/*.csproj` and directly linked docs count. Exercise hub overview links and organization `profile/README.md` and community files. Exclude dependency trees and `_bmad-output/`. | Paired positive and negative fixtures |
| R2, R9 | Move a planning match from linked to unlinked docs in fail mode | With a promoted pattern the exit changes from 1 to 0 while the finding remains visible. New or widened patterns emit `report` in both locations. | Compare JSON and exits |
| R1, R9, NFR-5 | One valid and one broken example per applicable local rule | Detect section order errors, overruns (README 150 lines, audience 5, each quickstart 30, description 120 characters), `.github/README.md`, local CONTRIBUTING, missing MIT license, stale workflow badges and SDK/container mismatch. Reject relative README links/images, raw HTML and untrusted image hosts. Allow in-page anchors. | Compare exact lines, IDs and hints against catalog |
| R2, R5 | Planning paths, story/epic/requirement IDs, run links, prose hashes, commented fences, inline backticks and prompts | Visible matches agree with calibration. Ignore hidden examples. Reject unclosed fences and prompts replacing output. A separate `text` prompt begins with `You are running a Hexalith quickstart.` on its first nonempty line. | Replay shared Docs fixtures offline |
| R13 | Relative docs links, GitHub blob/tree/raw and raw.githubusercontent.com URLs, duplicate headings, encoded fragments | `main` and `refs/heads/main` resolve identically. Other refs including `refs/tags/main`, missing paths, invalid anchors and checkout escapes fail resolution. No network calls. | Offline resolver tests |
| R9, R12 | Same fail-level defect under legacy absent/off, warn and fail modes, plus report-only findings | Legacy disabled checks skip content. Warn exits 0. Fail exits nonzero only for qualifying findings. POSIX path, one-based line, catalog ID, `report` or `fail`, one imperative fix. Summary includes totals, suppression count and all findings that fit. Only overflow shows a truncation notice. Stdout retains every record. | CLI exits and UTF-8 byte count |
| R14 | Managed `.github/hexalith-ci.json` versus own/caller `.github/hexalith-docs.json` | Only the authorized source applies. One exact `{file, rule, match, reason}` for a verified 40-hex pin counts once. Wrong path, partial SHA, arbitrary prose SHA, empty reason and `D-BADGE` never suppress. | Config and summary tests |
| R5 | Enabled, false, absent, malformed knob or failed unit tests | Exactly one enabled execution before the hook. False, absent or failed tests yield none. Reject malformed settings. A failed sample blocks the hook. | Execute stage fixtures and inspect hosted order |
| R1, R5 | Fresh feed, project README or root fallback, packable project under `tests/`, `dotnet package add` and `dotnet add package` | Verify ID, version and selected source for every expected archive, allowing only UTF-8 BOM and CRLF normalization. Reject missing or stale archives. Earlier consecutive `csharp` blocks define types, last holds top-level statements. Require exactly one immediately following `text` result. | Archive and extraction fixtures |
| R5 | Tool-only publisher, obsolete notice, missing required package sample | Tool-only and obsolete pages require no C# example. A missing required example fails. | Match Story 2.5 fixtures |
| R5 | SDK 11, A → local B → external C, unused local D. Use the default target, then explicit `--tfm net11.0` in an isolated SDK 11 installation with its runtime present and matching reference pack absent. | Both consumers target `net11.0` and print expected lines. Clear sources and fallback folders. Exact A/B/D mappings, upstream wildcard only, private `NUGET_PACKAGES` equals `--packages` per consumer. Metadata proves local A/B, upstream C and the missing .NET 11 reference pack. | Inspect NuGet.Config, assets and package metadata in real SDK runs |
| R5 | Another target, non-11 repository SDK or consumer SDK rolling forward to another major | Reject the target or repository SDK before packing. Stop on a mismatched consumer SDK before restore. | Negative CLI and executor fixtures |
| R5 | Remove A then B separately or leave only higher versions, with originals upstream and cached | All four runs fail before execution. Omitted local transitives cannot escape through the wildcard. A changed output line reports a diff. A stalled command terminates with failure. | Controlled feeds and timeout tests |
| R3 | Frozen module history after v2.3.4 | Exact README scope selects 2.3.5. Plain docs, other scopes and prefix matches select nothing. A feature wins minor, a breaking product change wins major. Builds excludes all three non-release types. | Locked release analyzer tests without dispatch |
| NFR-7 | Hosted qualification | Record checker elapsed time and run link. Story 3.11 owns the two-minute EventStore comparison after delivery. | Hosted job timings |
| R11, R20, NFR-5 | Released tag, Docs workflow SHA and gitlink, same Docs candidate and committed hub config | All three Builds identities match. Both hosted Docs jobs pass. Each agrees with its own local result. Unknown rule IDs in any emitting helper fail the source audit. | Compare SHAs, run URLs and local outputs |

### Release sequence and evidence

1. **Builds qualification.** Run `run-with-temp uv run --no-cache --locked --script --python 3.12 Tools/ci/run_python_tests.py` from standalone Builds and the repository’s required CI on the frozen candidate. Use `run-with-temp` for the SDK matrix, keeping disposable feeds and outputs under `$TMPDIR`. Exercise the native step on a hosted Builds fixture without waiting for pilot rollout.
2. **Maintainer release.** Obtain CiCd’s admission of stage 3 under its AD-12 before release. Agree the managed inputs with CiCd before rendering. Story 2.7 consumes this release and cannot be a prerequisite for it. The Builds maintainer records the qualifying tag beyond v6.18.1, full SHA, hosted run, sample source/version/output evidence and selector results. A missing capability keeps this story open.
3. **Docs adoption.** Advance the workflow pin and direct gitlink together to the same full SHA. Preserve committed mode, profile and suppressions. Reconcile inventory rows and totals in that change. Without fresh owner evidence keep Docs pending at zero proposed and return Builds to pending at two proposed if unchanged. Only maintainers reconfirm inventories against the new revisions.
4. **Docs verification.** On the committed candidate with history, 19 direct pins and the approved BmadSkills revision, run the checks below. Compare the released standalone checker with the hosted Documentation check, and the paired result with Documentation registry. Record the Docs SHA and links to both jobs in subsequent evidence. A handoff or a passing local run alone leaves the story open.

```sh
run-with-temp python3 -m unittest discover -s scripts/tests
run-with-temp python3 scripts/validate_registry.py --check-sources
python3 scripts/docs_paired_check.py --repo Hexalith.Docs --committed --mode config
python3 references/Hexalith.Builds/Github/lib/docs_check.py --root . --mode warn --repository Hexalith/Hexalith.Docs
```

Read mode, profile and suppressions from the same committed caller configuration (currently `warn`, `hub`, no suppressions). Use the standalone CLI in Docs. Exercise `python3 references/Hexalith.Builds/check.py` only from an adopted standalone module with matching tag and gitlink.

Before promotion, Docs records the candidate planning patterns, rule and checker revisions, all 21 source SHAs, coverage and dispositions. Repeat after pattern changes. Require zero weekly findings for each new or widened rule across fail-mode repositories before raising its level. Repository promotion requires hosted warning evidence and maintainer review.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md, Requirements, Boundaries and Notes
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-2, AD-3, AD-5 through AD-9 (amended 2026-12-24), AD-11, AD-13, AD-15 through AD-18 and upstream amendments
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, findings 1 and 5–15
- coverage — _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md, FR-41 through FR-46 and FR-64
- standard — docs/documentation-standard.md, Author and review a page
- verification — docs/development.md, Build and test, Review inventory and forecast capacity
- evidence — _bmad-output/initiative-docs/launch-ledger.md, 19 December visibility, shared enforcement and package verification
- selector — https://github.com/Hexalith/Hexalith.Builds/commit/aaf27a2c9e1a91a8ea215bafaf6db3891a464fd8, module scope and Builds exclusions

## Notes

- **Framework alignment, 24 December 2026.** The .NET 11-only requirement replaces the earlier two-framework matrix. Builds v6.23.2 permits alternate targets. Require a release containing the restriction and hosted verification before adoption. Earlier results below describe their original revisions.

- Medium risk because an incorrect result could release a broken package example or block unrelated builds.
- **Prerequisites reviewed 2026-12-20.** All three are built and in review. Both jobs in [Docs run 50627514969](https://github.com/Hexalith/Hexalith.Docs/actions/runs/50627514969) passed at `436c1fa` with the pilot checker.
  - [2.4 — Parser and paired checks](story-fix-shared-markdown-parser-bounded-summaries-and-paired-docs-checker-plan.md) at `1ead0fb` passed 141 tests and kept all 9,914 findings with a 262,120-byte preview.
  - [2.5 — Consumer verification](story-fix-package-sample-consumer-restore-and-publisher-coverage-plan.md) at `436c1fa` passed 168 tests, covered 16 publishers and demonstrated both frameworks and four negative restores. Mapping alone admitted a higher transitive version.
  - [2.9 — Workflow and calibration](story-wire-docs-ci-workflows-and-harden-live-link-agent-rule-and-calibration-checks-plan.md) at `4c74268` passed 158 tests and reproduced both mode exits locally. Its [812 findings](../calibration-21-repos.md) establish a baseline only.
- **Selector evidence.** Contrary to retrospective finding 1, the module rule from `aaf27a2c` already exists in v6.18.1 (`acefd8f5`) and the Docs gitlink (`94e0d13a`). Both share the three-rule checker with v6.22.3 (`651ce6b4`). Requalify the existing selector with the full checker and native step.
- **Outstanding decisions.** Builds and CiCd owners confirm the AD-6, AD-8 and AD-9 profile, suppression and sample settings before rollout. The PRD owner retains FR-41 (tooling and registry split), FR-45 (paired internal links) and FR-46 (suppression ownership). CiCd must admit the module patch rule before first republish. Each module owner reviews the candidate and accompanying changes before authorizing one README release commit after tag delivery.
- **Immediate, separate review.** Under [continued visibility](../../../launch-ledger.md#continued-visibility-review-on-19-december-2026), the security maintainer reviews intervening versions privately, refreshes all 21 tips and both controls on 22 targets, then records a dated disposition outside the candidate. The Docs maintainer separately authorizes that exact public SHA. Reconcile every later candidate.
