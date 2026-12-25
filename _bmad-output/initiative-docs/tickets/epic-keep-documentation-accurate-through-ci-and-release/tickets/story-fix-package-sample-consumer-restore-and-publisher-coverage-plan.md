---
title: 'Fix package sample consumer restore and publisher coverage'
type: bugfix
ticket: 5
created: '2026-12-20'
status: built
baseline_revision: '65384a1a0fdcb0e897bbf8bad26e3989017b05a6'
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
  - docs/documentation-standard.md
  - docs/module-registry.json
  - docs/development.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R1, R3, R4, R5, NFR-2, NFR-5

**Problem:** Sample restores exclude external packages and targeting packs. Discovery misses valid publishers.

**Approach:** Share parsing and checkout resolution. Verify package sources and versions before running examples.

## Boundaries & Constraints

**Always:** R1 archive parity, R3 consistent release evidence, R4 complete inventories, R5 same-revision execution, NFR-2 zero local publication credit (0 of 103), NFR-5 one rule table. Keep Python 3.12+ stdlib tests and per-commit checks offline and SDK-independent. Only separate consumer restore may contact its explicit upstream.

**Never:** Change the ledger, registry, prior plans, siblings, references, or inventory's STABLE import. Leave the Builds stage-3 step to 2.6.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R1 | Checkout | Both CLIs | When no override is given, each shall use the shared resolver | Honor explicit overrides |
| R1, NFR-2 | Archive | ././readme.md | When reading the nuspec, the verifier shall strip leading ./ prefixes and match README.md case-insensitively | Reject stale, missing or ambiguous matches |
| R3 | Immutable NuGet check | Two passing IDs | When one stable version passes, it shall yield a candidate receipt | Mixed versions yield null. Explicit mismatch exits 1 |
| R4 | Working and pinned trees | 16 publishers | When scanning, discovery shall match all 103 IDs including Hexalith.Works.Testing under tests/ | Fail incomplete inventories |
| R4 | Builds and McpCli | Tool only | When selected, each shall verify installation, first command and output without C#. Keep both IDs | Reject each omission |
| R5 | Root and Usage | Both dotnet add package and dotnet package add | When parsed, both shall select the same ID | Ignore comments and inline backticks |
| R5 | Output | Consecutive csharp blocks | When grouped, blocks shall share one following text result even after “command prompt” prose | Reject missing output or unclosed fences |
| R5 | Prompt | Optional after output | When present, it shall use text with the exact shared opening on its first nonempty line | Reject suffixes and prompts replacing output |
| R5 | Pack | Source revision | When packing, the verifier shall use a unique unpublished Release version in a temporary feed | Fail archive mismatch |
| R5 | Framework | SDK 11 | When --tfm is absent, consumers shall target the SDK major (net11.0) | Otherwise honor --tfm |
| R5 | Isolation | Two consumers | When restoring, each shall use its own empty NUGET_PACKAGES matching --packages | Clear inherited sources and fallback folders |
| R5 | Mapping | A → B → external C, unused D | When configuring restore, list only local-sample-feed (exact A, B, D) and one upstream (* only) | No local ID fallback |
| R5 | Versions | Competing cache and upstream | When restoring, consumers shall require verified local versions throughout the graph | Missing or higher-only A or B shall fail before execution |
| R5 | Runner | Output differs | If any line differs, verification shall fail with a diff | If any dotnet call times out, terminate it and report failure |
| NFR-5 | Actual scripts | Standard | When checked, both verifiers shall resolve every rule ID | Fail undefined IDs |

</frozen-after-approval>

## Code Map

- `scripts/registry_sources.py` owns GitTree and package_projects. Move repo_path here to avoid an import cycle through inventory.
- `scripts/verify_published_readmes.py` already guards mixed versions in build_candidate_receipt. Reuse versions_match for local packages.
- `scripts/markdown_utils.py` supplies scan_markdown, FencedBlock, is_prompt and PROMPT_PREFIX.

## Tasks & Acceptance

**Execution:**
- [x] `scripts/registry_sources.py`, `scripts/docs_paired_check.py` and both verifiers — share repo_path without breaking imports.
- [x] `scripts/verify_published_readmes.py` — normalize inspect_nupkg selection and preserve receipt checks.
- [x] `scripts/verify_readme_samples.py` — include tests in both trees, consolidate parsing and validate tool sections. Preserve project overrides and legacy notices.
- [x] `scripts/verify_readme_samples.py` — pass feed_versions into config generation, enforce versions, bound runner calls and preserve stdout comparisons.
- [x] `scripts/tests/test_verify_readme_samples.py`, `scripts/tests/test_verify_published_readmes.py` — test matrix offline, replacing single-source assertions. Reuse catalog tests in `scripts/tests/test_registry_sources.py`.
- [x] `docs/development.md` — update “Review a change”.

**Acceptance Criteria:**
- R5 — When reviewing changes, maintainers shall find both sources, private cache and --tfm documented.

## Implementation Notes

Both verifiers use the registry checkout resolver. The sample verifier shares the Markdown scanner, checks tool instructions without executing shell commands, and validates resolved package versions before building. Packing uses previously restored projects and a fresh feed. Each dotnet command has a 180-second timeout.

All 168 offline tests passed. Both checkout and pinned scans matched 103 IDs across 16 publishers. The paired check reported no findings. The source audit validated 21 entries with the existing Docs inventory pending. Publication credit remains 0 of 103.

SDK 11.0.101 ran the sample on net11.0 and net10.0. Restore metadata showed A and B at each run's local version, Newtonsoft.Json 13.0.4 and the missing Microsoft.NETCore.App.Ref 10.0.16 from NuGet.org. Both printed `[11,22]`. A controlled upstream and populated cache could neither displace local packages nor mask any of the four missing or higher-only cases. A stalled sample process exited on timeout.

## Plan Change Log

## Review Triage Log

Quick review found 2 high and 4 medium issues. All six went to patch.

| Finding | Verdict | Route | Evidence and correction |
|---|---|---|---|
| Publisher restore | medium | patch | The pack command inherited project feeds before consumer isolation. Require previously restored projects and pack with --no-restore. |
| Partial publisher | high | patch | Works.Server references Works.Contracts. Selecting only Server let the wildcard supply Contracts. Reserve all registered local IDs and reject unverified dependencies. |
| Existing feed | high | patch | A successful pack with no output could reuse a matching archive from the supplied directory. Verify fresh temporary output before exporting it. |
| Execution timeout | medium | patch | The run command starts a separate sample process outside the runner's timeout. Execute the built DLL directly. |
| Tool installation | medium | patch | The parser matched an ID used as a tool path even when another package was installed. Check the package operand. |
| Guide example | medium | patch | A checkout path alone supplies no registry quickstarts. Show --module for tools. |

## Design Notes

Default to NuGet.org with an upstream override. Pin direct references and check transitive versions in obj/project.assets.json before build.

## Verification

The 24 December amendment to [AD-9](../../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md#ad-9--readme-samples-run-as-one-builds-step) supersedes the original framework override in the built plan. Preserve the earlier run as historical evidence.

- `run-with-temp python3 -m unittest discover -s scripts/tests` — all pass.
- `run-with-temp python3 scripts/validate_registry.py --check-sources` — validate 21 entries against local history, 19 direct checkouts and the BmadSkills pin.
- `python3 scripts/docs_paired_check.py --repo Hexalith.Docs --mode fail` — no blocking findings.
- Inside `run-with-temp`, run `python3 scripts/verify_readme_samples.py --repo "$fixture" --pack --json` on SDK 11. Repeat with `--tfm net11.0` in an isolated SDK 11 copy (runtime installed, matching targeting pack absent). Reject other targets and SDK majors. Inspect package sources, versions and stdout for real external C and Microsoft.NETCore.App.Ref. After verification remove A or B or leave only higher versions. With originals upstream and cached, expect four failures before execution.
