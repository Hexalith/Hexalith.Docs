---
title: 'Fix paired documentation checks and bound job summaries'
type: bugfix
ticket: 4
created: '2026-12-19'
status: built
baseline_revision: '84ba0a011accf356b2b8a66245984a49481c012c'
route: full
route_source: pinned
risk: medium
review: thorough
review_source: pinned
lenses_ran: [blind-hunter, edge-case-hunter, verification-gap, intent-alignment]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md
  - _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
  - docs/documentation-standard.md
  - docs/development.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R6, R7, R8, R9, R10, R12, R13, R18, R19, NFR-3, NFR-5, NFR-9

**Problem:** The paired checker misses violations, contradicts valid workflows and overflows job summaries.

**Approach:** Correct offline checks against pinned sources and share Markdown parsing and bounded output.

## Boundaries & Constraints

**Always:** NFR-3 honest badge claims, NFR-5 one rule table, NFR-9 contained agent actions. Preserve Python 3.12+ standard library, JSONL, badge non-suppressibility and inventory approval.

**Never:** Edit .github/, references/, siblings, registry data, ledger or prior plans. Leave sample adoption to 2.5 and agent summary adoption, workflows, live links, calibration, checkout parity and guide changes to 2.9.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R6, NFR-3 | Badges | Insecure URL, untrusted host, missing destination or relative license link | Each shall fail D-BADGE | Require img.shields.io for Shields |
| R7 | Registered workflows | Platform tuple-ci.yml or self-owned Builds builds-ci.yml | Each shall pass valid badges | If CiCd-owned with committed hexalith-ci.json, source validation shall require ci.yml |
| R8 | Sonar | Commented scan or no default-branch push | Neither shall admit analysis | Fail unsupported badge |
| R9, NFR-5 | Rule IDs | Real checker files | Offline tests shall validate all against the table | Reject undefined IDs |
| R9 | Preview | Edited checker | Local file shall take precedence over blob | Reject symlinks |
| R9 | README | .github/README.md | Shall fail D-README as checked | Exit 1 in fail mode |
| R9 | Package | Bare ID before period | Shall match | Exclude longer IDs |
| R10 | CiCd off | Config mode | Shall silence content only | Keep D-ENFORCEMENT errors |
| R12 | Repeated --repo | Duplicate names | Shall emit findings once | Count once |
| R12 | Summary | 21 repositories | Each append shall stay below 256 KiB | Announce truncation |
| R13 | Links | Escaped entities | Shall decode once | Ignore data-href and data-src |
| R13 | GitHub blob/tree/raw and raw host | refs/heads/main | Shall resolve as main | Reject wrong branches |
| R18 | Mixed paragraphs | One vocabulary mapping | Shall report other unmapped domain module paragraphs | Preserve lines |
| R19 | Fences | Commented examples or inline triple backticks | Neither shall open fences | If unclosed at EOF, emit D-RENDER fail on checked pages and report elsewhere |
| R19 | Prompt | Non-text fence | Shall fail D-PROMPT | Still check body |
| R19 | Prompt opening | First nonempty line | Shall equal `You are running a Hexalith quickstart.` | Reject suffixes |
| R19, NFR-9 | Chat | Ask or request secrets | Shall report D-PROMPT | Respect negation |
| R19 | Output | Prompt prose after csharp or “command prompt” | Shall keep output as data | Preserve real prompts |

</frozen-after-approval>

## Code Map

- `scripts/registry_sources.py` owns GitTree, DOCS_CHECKERS and check_rule_references. Preserve package_input.
- `scripts/docs_paired_check.py` owns check_repository, TreeResolver and check_badges. Reuse _strip_yaml_comment and workflow_runs_on_default_branch_push on the same workflow.

## Tasks & Acceptance

**Execution:**
- [x] `scripts/registry_sources.py` and `scripts/tests/test_registry_sources.py` — check adoption, preview safety and real catalog parity. Register shared checker modules.
- [x] `scripts/markdown_utils.py` and `scripts/validate_registry.py` — consolidate visible_lines and fence parsing, exposing lines, headings, closure and prompt classification.
- [x] `scripts/docs_paired_check.py` — integrate parser, fix badge, Sonar, registry, vocabulary and link checks, honor modes and deduplicate repositories.
- [x] `scripts/check_output.py` and `scripts/docs_paired_check.py` — bound escaped UTF-8 previews including markup, retain full stdout and totals.
- [x] `scripts/tests/test_docs_paired_check.py` — cover matrix, checked_and_other_pages, check_registry_rules branches, local paths, root escapes, heading and line anchors and unmocked CLI exits.

**Acceptance Criteria:**
- R10 — When explicitly run in warn or fail, the checker shall report content even for off repositories.
- R9 — When fail mode encounters an unsuppressed checked-page failure, it shall exit 1.

## Implementation Notes

Implemented the five tasks in the seven Python files listed above. The first verification passed 134 tests and validated 21 sources with zero inventories pending. The 21-repository preview was 262,120 bytes with an explicit truncation notice and no Platform badge findings.

After review, all 141 tests passed and the source audit still had zero pending inventories. Docs passed the paired check in fail mode with no findings. The full warning run emitted 9,914 findings (945 fail, 8,969 report), retained the 262,120-byte preview with a truncation notice and reported no Platform badge failures. The separate agent audit still reports four failures and one advisory on the unchanged entry points. Job and step conditions are recorded in [deferred work](../../../deferred-work.md).

## Plan Change Log

## Review Triage Log

Thorough review recorded 0 high, 26 medium, 7 low, 1 false, 0 maybe-false.

| Reviewer and finding | Verdict | Route | Evidence and action |
|---|---|---|---|
| Blind 1 | medium | patch | An environment key named run admitted analysis. Restrict matching to step keys. |
| Blind 2 | medium | patch | Scanner version output qualified as analysis. Exclude informational commands. |
| Blind 3 | medium | defer | A workflow with a push trigger can restrict a job to pull requests. The existing checker does not evaluate conditions. This story checks workflow triggers. |
| Blind 4 | medium | patch | “Ask in chat for the API key” escaped detection with a safe cue. Check the full clause. |
| Blind 5 | low | patch | Asking for confirmation of token setup triggered a report. Distinguish confirmation from a request for values. |
| Blind 6 | medium | patch | A line break before “in chat” hid a request. Join wrapped text. |
| Blind 7 | medium | patch | A C# fence after an explicit agent instruction skipped prompt checks. Honor that instruction. |
| Blind 8 | medium | patch | “You are running version 2.0” triggered two findings after a sample. Prioritize expected output over this weak cue. |
| Blind 9 | medium | patch | Inline comment syntax hid a following link. Skip matched code spans while locating HTML markers. |
| Blind 10 | medium | patch | Two adjacent list items shared a vocabulary exemption. Split at list items and headings. |
| Blind 11 | low | patch | A literal &copy.md changed to ©.md. Require complete character references. |
| Blind 12 | low | patch | The CLI test assumed Docs always warns. Use the committed mode for the expected exit. |
| Edge 1 | medium | patch | Inline pre or comment syntax obscured later lines. Ignore literal markers in code spans. |
| Edge 2 | low | patch | An empty second-level heading left Run it active. End that section. |
| Edge 3 | medium | patch | An explicit prompt introduction before a malformed C# fence was ignored. Keep checking its body. |
| Edge 4 | medium | patch | The singular label test missed the Prompts heading. Accept both forms. |
| Edge 5 | medium | patch | A run environment key passed the scan detector. Check step scope. |
| Edge 6 | medium | patch | Help-only invocations appeared to run analysis. Filter these commands. |
| Edge 7 | medium | patch | A secret noun after the channel phrase was missed. Include text following chat. |
| Edge 8 | medium | patch | A wrapped request escaped the line matcher. Match wrapped clauses. |
| Edge 9 | medium | patch | A mapping in a sibling list item masked an unmapped term. Recognize block boundaries. |
| Edge 10 | medium | patch | A quoted title containing href produced a link. Match actual attributes only. |
| Edge 11 | medium | patch | The preview path check lost resolved containment for redirected directories. Restore it alongside symlink rejection. |
| Gap 1 | medium | patch | A removed checker would vanish from the generated fixtures too. Assert all eight paths independently. |
| Gap 2 | low | patch | A hidden-prompt cue masked the negation test. Exercise negation alone. |
| Gap 3 | medium | patch | The overflow test missed stdout. Check the full record set including the last finding. |
| Gap 4 | medium | patch | The managed positive fixture lacked its adoption config. Include it. |
| Gap 5 | low | patch | The host test only covered licenses. Include a Shields workflow image. |
| Gap 6 | medium | patch | A chat-first request passed with a safe cue. Check the entire request. |
| Alignment 1 | low | patch | The subprocess test covered a description failure. Add main exit coverage for an overriding README and a valid off config. |
| Alignment 2 | false | reject | Synthetic workflow and summary cases are the required offline fixtures. The separate 21-source audit and warning run exercised real inputs. |
| Alignment 3 | medium | patch | A multiline description with a uses key admitted analysis. Restrict recognition to workflow steps. |
| Alignment 4 | medium | patch | “In chat, ask for the API key” escaped detection. Allow the channel before the verb. |
| Alignment 5 | medium | patch | A malformed C# prompt identified by its introduction was missed. Cover this case with the other languages. |

## Design Notes

Separate prompt recognition from validation so malformed prompts still receive every applicable check.

## Verification

- `run-with-temp python3 -m unittest discover -s scripts/tests` — all pass.
- `run-with-temp python3 scripts/validate_registry.py --check-sources` — 21 valid, zero pending.
- `run-with-temp bash -ec 'python3 scripts/docs_paired_check.py --mode warn --summary "$TMPDIR/summary.md" > "$TMPDIR/results"; wc -c "$TMPDIR/summary.md"; grep -i truncat "$TMPDIR/summary.md"; grep "Hexalith.Platform.*D-BADGE" "$TMPDIR/results" || true'` — verify byte limit, notice and no Platform workflow contradiction.
