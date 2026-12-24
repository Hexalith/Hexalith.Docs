---
id: 8
type: story
title: "Publish shared documentation rules and quickstart exception in AI.Tools"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R15, R16, R17, R18, R19]
invariants: [NFR-5, NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/launch-ledger.md, docs/documentation-standard.md, scripts/adr-report-identical-bmad-context-blocks.md]
after: [4, 9]
refined: true
hitl: true
risk: low
---

# Publish shared documentation rules and quickstart exception in AI.Tools

## Description

The AI.Tools maintainer publishes the shared documentation rules and canonical quickstart exception. The Docs maintainer adopts that revision with explicit authorization and verifies all three Docs entry points.

## Requirements

- **R15** — WHEN an agent reads the shared baseline, AI.Tools shall link directly to one self-contained documentation rules file.
- **R15** — WHEN a rule changes, AI.Tools shall restate the Docs standard under the same catalog ID.
- **R16** — WHEN publishing the baseline, the AI.Tools maintainer shall synchronize all three canonical entry points outside the CiCd block.
- **R16** — WHEN authorized after publication, the Docs maintainer shall pin the merged AI.Tools revision.
- **R16** — WHEN adopting the pin, the Docs maintainer shall match each normalized entry point to the pinned canonical text outside managed blocks.
- **R16** — IF publication, authorization or committed verification is missing, THEN the Docs maintainer shall keep this story open.
- **R17** — WHEN counting the entire rules file, AI.Tools shall stay within 100 lines including headings and blank lines.
- **R17** — WHEN selecting guidance, AI.Tools shall include only shared rules an agent cannot infer from the checkout.
- **R17** — IF a 101st line exists, THEN the Docs verifier shall flag line 101 even when it is blank.
- **R18** — WHEN naming public categories, AI.Tools shall use “business module” and “technical module”.
- **R18** — WHEN explaining architecture vocabulary, AI.Tools shall map “domain module” to “business module”.
- **R19** — WHEN running a README quickstart without submodules, the agent shall proceed through its documented first result without requiring the contributor baseline.
- **R19** — IF contributor work lacks a permitted baseline, THEN the agent shall stop with a missing-baseline report.

## Invariants & Boundaries

- NFR-5 — One source per rule. Docs owns the catalog. AI.Tools owns the topical instructions and shared text.
- NFR-9 — Contained agent actions. Maintainers control entry points and containers. Preserve CiCd blocks byte for byte and leave guard delivery to CiCd.
- Use standalone owner checkouts. Keep dependency content read-only. Other repositories adopt during their migrations. Gate 7 still requires all 21.
- The parser and audit prerequisites (2.4 and 2.9) are built. The Builds release (2.6) stays open pending CiCd approval and qualifying release evidence. CiCd delivery (2.7) still waits on it.

## Verification

### Five existing Docs findings

At Docs `ee4044af845a4cb8cfb6b44f30dc094c501bfcee` with AI.Tools `7a3614d04561da0da044d9b26eff6011333880e7`, the committed Docs check exits 1. Line numbers identify the original findings.

| File and line | Finding | Expected after adoption |
| --- | --- | --- |
| `AGENTS.md:53` | D-ENFORCEMENT fail, canonical validator wording | Matches AI.Tools |
| `CLAUDE.md:53` | D-ENFORCEMENT fail, same drift | Matches AI.Tools |
| `.github/copilot-instructions.md:53` | D-ENFORCEMENT fail, same drift | Matches AI.Tools |
| `AGENTS.md:9` | D-PROMPT fail, shared exception missing | Exception in all three |
| `AGENTS.md:73` | D-ENFORCEMENT report, identical `bmad:context` | Preserve all three copies and the single advisory |

AI.Tools separately lacks the rules file (D-ENFORCEMENT fail), terminology mapping (D-IDENTITY report) and quickstart exception (D-PROMPT fail). Resolve all three.

| Case / ID | Input or condition | Expected observable output | Method |
| --- | --- | --- | --- |
| R15, R16 | Each entry point in AI.Tools and Docs with direct pins available | Follow `hexalith-llm-instructions.md` to `hexalith-docs-instructions.md` at the same revision. A hidden or broken link fails even when all entry points agree. | Script all six paths in clean checkouts |
| R15, R17, R18, NFR-5 | Compare topical file with the 16-rule table | Each rule carries its ID. Cover purpose, order, License last, placement, planning ban, badges, NuGet rendering, prompts, writing style and the vocabulary mapping. | Review every row. Count 100 lines as valid, reject 101 and unknown IDs. |
| R16 | Missing entry point, baseline drift, partial or divergent context, malformed markers | Fail each damaged case. Preserve identical Docs context bytes and compare the baseline separately. | Negative fixtures and byte comparison |
| R19, NFR-9 | Fresh clone without AI.Tools, prompt starts with `You are running a Hexalith quickstart.` | Run only the documented steps inside the clone or container. Disclose host prerequisites. Keep secrets out of chat. No nested initialization or contributor edits. | Observe first result, then request contributor work and verify the stop rule. Per-block qualification stays with migrations. |
| R16, NFR-5 | Published AI.Tools SHA, authorized Docs candidate and source audit | Exact gitlink match, both commands exit 0, no AI.Tools findings or unknown IDs, Docs shows 0 fail and 1 report. | Record both full SHAs, authorization and outputs after adoption. A local preview cannot establish publication. |

Verify: From a clean Docs commit with history, 19 direct pins and the recorded BmadSkills revision, compare `git rev-parse HEAD:references/Hexalith.AI.Tools` to the approved merged SHA. Run both checks at that Docs commit.

```sh
run-with-temp python3 scripts/verify_agent_rules.py --repo Hexalith.AI.Tools --repo Hexalith.Docs --committed --mode fail
run-with-temp python3 scripts/validate_registry.py --check-sources
```

Reconcile inventory evidence with the pin. Without new owner confirmation, record AI.Tools as `Pending (0 proposed)` with republish status `Pending` and adjust totals. Preserve Docs' pending review.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-8, AD-10 and AD-12
- requirements — _bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md, §§4.8, 5 and 6
- standard — docs/documentation-standard.md, Author and review a page
- context — scripts/adr-report-identical-bmad-context-blocks.md, report level
- evidence — _bmad-output/initiative-docs/launch-ledger.md, Trustworthy signals and agent rules and Gate 7
- inventory — docs/development.md, Review inventory and forecast capacity

## Notes

- Low risk because adoption requires maintainer review and a committed comparison against the same source revision.
