---
id: 5
type: story
title: "Fix package sample consumer restore and publisher coverage"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R1, R3, R4, R5]
invariants: [NFR-2, NFR-5]
context: [_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, docs/documentation-standard.md, docs/module-registry.json]
after: [2, 4]
refined: false
hitl: false
risk: medium
---

# Fix package sample consumer restore and publisher coverage

## Description

Maintainers verify README package samples using the shared Markdown/prompt parser from Story `2.4` against same-source packages with external dependencies and non-host target frameworks, discover packable test projects across all 16 confirmed publishers, and validate published READMEs with consistent path and receipt checks.

## Requirements

- **R1 — Case-insensitive nuspec README:** WHEN inspecting a `.nupkg` archive, the published-README verifier shall match `<readme>` paths case-insensitively.
- **R1 — Normalized nuspec README prefix:** WHEN inspecting a `.nupkg` archive, the published-README verifier shall strip leading `./` path prefixes.
- **R1 — Registry path resolution:** WHEN locating local repository checkouts, both package verifiers shall resolve paths through the shared registry helper instead of hardcoded paths.
- **R3 — Mixed-version receipt withholding:** IF a multi-package module contains mismatched package versions, THEN the published-README verifier shall withhold the candidate receipt.
- **R4 — Packable test project discovery:** WHEN discovering packable projects across all 16 confirmed publishers, the sample verifier shall include `tests/` directories so `Hexalith.Works` resolves.
- **R4 — Tool-only publisher handling:** WHEN validating tool-only publishers, the sample verifier shall accept `"Use the tool"` sections instead of requiring `"Use the package"`.
- **R5 — Isolated package source mapping:** WHEN restoring a sample consumer project, the sample verifier shall map locally packed IDs exclusively to the temporary feed via `<packageSourceMapping>`.
- **R5 — Upstream transitive dependency restore:** WHEN a sample depends on external NuGet packages or a non-host target framework, the sample verifier shall restore them from an explicit upstream source.
- **R5 — Subprocess execution timeout:** IF a sample `dotnet` command exceeds its timeout, THEN the sample verifier shall terminate the process with a timeout failure.
- **R5 — Shared fence parser adoption:** WHEN extracting README samples, the sample verifier shall use the shared Markdown and prompt parser from Story `2.4`.
- **R5 — Modern package-add syntax:** WHEN parsing sample install blocks, the sample verifier shall recognize `.NET 10` `dotnet package add` commands.

## Invariants & Boundaries

- Binding invariants: `NFR-2` (rendering parity), `NFR-5` (one source per rule).
- Must not change: sibling repositories, `references/*`, built Story `2.2` plan, `STABLE` export compatibility for `scripts/inventory.py`, offline unit-test execution, or `launch-ledger.md` verified package count (`0 of 103`).

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R1, R3, NFR-2 | `.nupkg` with `./readme.md` casing; custom registry repo path; multi-package module with one mismatched version | Archive README matches; path resolves via helper; receipt is withheld and exit is non-zero | Offline `unittest` |
| R4 | Parameterized discovery across all 16 confirmed publishers including `Hexalith.Works`; tool-only publisher (`Hexalith.Builds`, `Hexalith.McpCli`) | All 16 publishers resolve without `missing source file`; tool-only publishers validate `"Use the tool"` | Offline `unittest` |
| R5, NFR-5 | Consumer fixture with external dependency and `--tfm net10.0`; stalled subprocess fixture; `.NET 10` `dotnet package add` and shared fence edge cases | Local IDs restore solely from temporary feed while transitive/targeting packs restore from upstream; hung command times out; real-disk NFR-5 test passes | Live `.NET` smoke test + offline `unittest` |

Verify: Run `python3 -m unittest discover -s scripts/tests`, `python3 scripts/validate_registry.py --check-sources`, and execute `python3 scripts/verify_readme_samples.py --pack` against a fixture package with an external NuGet dependency and `--tfm net10.0`.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, Findings #5, #6, #10, #14, #15 and Action Items #1, #3, #4
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-3, AD-9, AD-11, AD-18
- standard — docs/documentation-standard.md, Author and review a page
- registry — docs/module-registry.json

## Notes

- Unknown: Has Winston amended AD-9 in _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md to replace the clear-only NuGet.Config rule with packageSourceMapping?
- Covers retrospective Action Item #1, wiring `verify_readme_samples.py` onto the shared Markdown/prompt parser from Story `2.4` (Action Item #3), and `verify_published_readmes.py` hardening plus mixed-version receipt withholding tests (Findings #14 and #15).
