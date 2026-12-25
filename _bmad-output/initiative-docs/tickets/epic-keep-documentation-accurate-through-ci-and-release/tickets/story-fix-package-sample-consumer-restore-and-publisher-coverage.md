---
id: 5
type: story
title: "Fix package sample consumer restore and publisher coverage"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R1, R3, R4, R5]
invariants: [NFR-2, NFR-5]
context: [_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, docs/documentation-standard.md, docs/module-registry.json, docs/development.md]
after: [2, 4]
refined: true
hitl: false
risk: medium
---

# Fix package sample consumer restore and publisher coverage

## Description

Maintainers can run README samples against packages from the same revision even when the consumer needs external dependencies or targeting packs. They can check all 16 confirmed publishers without issuing a receipt for mixed versions.

## Requirements

- **R1 — Archive path** WHEN reading a nuspec, the published-README verifier shall strip leading `./` prefixes from its README path.
- **R1 — Archive casing** WHEN selecting the README archive member, the published-README verifier shall match its path case-insensitively.
- **R1 — Checkout** WHEN no checkout override is supplied, both verifiers shall resolve the publisher’s checkout through the shared registry helper.
- **R3 — Release evidence** IF a publisher's packages span multiple versions, THEN the published-README verifier shall withhold the candidate receipt.
- **R4 — Project discovery** WHEN reading a release manifest from a checkout or pinned revision, the sample verifier shall include packable projects under `tests/`.
- **R4 — Tool publishers** WHEN the registry lists only “Use the tool”, the sample verifier shall check that section without requiring “Use the package”.
- **R4 — Incomplete tool example** IF the installation, first command or expected output is missing, THEN the sample verifier shall reject the tool quickstart.
- **R5 — Sample extraction** WHEN reading root or package READMEs, the sample verifier shall use Story 2.4’s shared Markdown and prompt parser.
- **R5 — Install syntax** WHEN reading install blocks, the sample verifier shall recognize both `dotnet package add` and `dotnet add package`.
- **R5 — Same revision** WHEN packing samples, the verifier shall place the revision’s Release packages in a temporary feed at a unique unpublished version.
- **R5 — Default framework** WHEN the caller omits `--tfm`, the sample verifier shall require the .NET 11 SDK and target `net11.0`.
- **R5 — Selected framework** WHEN the caller supplies `--tfm`, the sample verifier shall accept only `net11.0` and retain the same SDK checks.
- **R5 — Cache isolation** WHEN restoring each fresh consumer, the sample verifier shall start with a separate empty private `NUGET_PACKAGES` directory.
- **R5 — Inherited settings** WHEN preparing `NuGet.Config`, the sample verifier shall clear inherited package sources and fallback folders.
- **R5 — Source list** WHEN preparing `NuGet.Config`, the sample verifier shall declare only `local-sample-feed` and one explicit upstream source.
- **R5 — Local inventory** WHEN writing `<packageSourceMapping>`, the sample verifier shall map every exact ID in `feed_versions`, including local transitive dependencies, exclusively to `local-sample-feed`.
- **R5 — Upstream** WHEN writing `<packageSourceMapping>`, the sample verifier shall assign only `*` to the upstream for external dependencies and framework targeting packs.
- **R5 — Version check** WHEN restoring a consumer, the sample verifier shall require the verified packed version of every local ID in its dependency graph.
- **R5 — No fallback** IF a required local ID or packed version is unavailable locally, THEN the sample verifier shall fail without upstream fallback.
- **R5 — Output** IF any output line differs from the documented result, THEN the sample verifier shall fail verification.
- **R5 — Timeout** IF a `dotnet` command exceeds its timeout, THEN the sample verifier shall terminate it with a timeout failure.

## Invariants & Boundaries

- `NFR-2` — rendering parity. Local checks earn no publication credit. Keep the launch ledger at 0 of 103 verified.
- `NFR-5` — one source per rule. Check the actual verifier files against the standard’s rule table.
- Keep per-commit checks and Python 3.12+ standard-library tests offline and SDK-independent. Only the separate consumer restore may contact its explicit upstream.
- Limit changes to Hexalith.Docs. Preserve the inventory tool’s `STABLE` import, Story 2.2’s built plan, sibling repositories and `references/*`. Story 2.6 owns the Builds stage-3 step.

## Verification

| Case / ID | Input / Condition | Expected observable output | Check method |
| --- | --- | --- | --- |
| R1, NFR-2 | Shared helper returning a non-default checkout, nuspec `./readme.md`, archive member `README.md` | Both verifiers use the registered path unless explicitly overridden. Matching README bytes pass. Stale bytes fail. | Offline resolver stub and archive fixtures |
| R3 | Immutable revision, simulated NuGet results, two matching READMEs | One stable version yields a receipt. Mixed versions yield `candidateReceipt: null` even if both files pass. An explicit `--version` mismatch also exits nonzero. | Offline CLI and receipt tests |
| R4 | Manifest and project fixtures for all 16 confirmed publishers, both checkout and pinned Git trees | All 103 IDs match their inventories, including `Hexalith.Works.Testing` under `tests/`. | Offline parameterized tests |
| R4 | `Hexalith.Builds` and `Hexalith.McpCli` with only “Use the tool” | Installation, first command and expected output pass without C#. Omitting any one fails. Both IDs per publisher remain in scope. | Offline parameterized tests |
| R5, NFR-5 | Root “Use the package” and package `## Usage`, both install forms, commented fences, inline backticks, “command prompt” before output | Both forms select the same ID. Only visible samples count. Consecutive `csharp` blocks use one following `text` output. Rule IDs resolve on disk. | Offline parser and catalog tests |
| R5 — prompts | A prompt in place of output, a non-`text` prompt, extra words on the first non-empty prompt line or an unclosed fence | Each fails. A separate `text` prompt with the exact opening line after the output passes. | Offline parser tests |
| R5 — isolation | Two consumers, inherited source and fallback folder, populated host cache | `packageSources` and `fallbackPackageFolders` start with `<clear />`. Only the temporary `local-sample-feed` and one explicit upstream remain. Each consumer’s `--packages` matches its own empty `NUGET_PACKAGES`. | Offline capture of XML, environment and arguments |
| R5 — mapping | The README installs only A. A depends on locally packed B, which needs external C. The verified feed also contains unused D. | `local-sample-feed` has only exact patterns A, B and D. The upstream has only `*`. | Offline XML assertions |
| R5 — restore | SDK 11, same graph, competing upstream B, first default then `--tfm net11.0` in an isolated SDK 11 copy without its reference pack | Both consumers target `net11.0`. A and B resolve from the temporary feed at the unique packed version. Upstream supplies C and the missing 11.x `Microsoft.NETCore.App.Ref`. Both build, run and match stdout line by line. Other targets and SDK majors fail. | Separate .NET smoke test with restore evidence and negative fixtures |
| R5 — missing local package | After inventory verification, remove A or B in turn. Repeat with only a higher local version. Offer the required package upstream and in the host cache. | Each case exits nonzero without substituting a package or running the sample. | Separate .NET test with controlled feeds |
| R5 — failure reporting | Change one expected line, then separately stall a `dotnet` command | A mismatch reports the differing output. A timeout stops the command. Each run fails. | Offline runner tests |

Verify: Run `run-with-temp python3 -m unittest discover -s scripts/tests` offline and `python3 scripts/validate_registry.py --check-sources` with Docs history, all 19 direct checkouts and the pinned revision in `../bmadskills`. The isolation and mapping cases replace the old assertions requiring a single source and forbidding nuget.org.

For the separate smoke test, use a disposable fixture with a real external NuGet dependency. Run `python3 scripts/verify_readme_samples.py --repo "$fixture" --pack --json` inside `run-with-temp`, then repeat with `--tfm net11.0` and the matching reference pack absent from the disposable SDK copy. Check resolved sources and versions alongside sample output. Repeat the missing-package cases against controlled feeds.

Check that “Review a change” in the development guide describes the two sources, private cache and .NET 11-only consumer target.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, Findings #5, #6, #10, #14, #15 and Action Items #1, #3, #4
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-3, AD-9 (amended 2026-12-19), AD-11, AD-18, Consistency conventions
- standard — docs/documentation-standard.md, Author and review a page
- registry — docs/module-registry.json
- guide — docs/development.md, Prerequisites, Validate registry sources, Review a change

## Notes

- Decision: 2026-12-20 — Apply [AD-9 as amended on 2026-12-19](../../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md#ad-9--readme-samples-run-as-one-builds-step). Source mapping supersedes Story 2.2’s local-only restore rule. This resolves the `NU1101` design conflict in retrospective finding 5.
- Medium risk because a cached or published package could make a broken revision appear to pass.
