---
id: 4
type: story
title: "Fix shared Markdown parser, bounded summaries, and paired Docs checker"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R6, R7, R8, R9, R10, R12, R13, R18, R19]
invariants: [NFR-3, NFR-5, NFR-9]
context: [_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, docs/documentation-standard.md, docs/development.md]
after: [1, 3]
refined: true
hitl: false
risk: medium
---

# Fix shared Markdown parser, bounded summaries, and paired Docs checker

## Description

Maintainers run an accurate offline paired Docs checker backed by one shared Markdown/prompt parser (consumed by Story `2.5`), a shared bounded summary helper (consumed by Story `2.9`), and real-disk rule-table parity checks, without altering `.github/` workflows or resetting `Hexalith.Docs` inventory confirmation.

## Requirements

- **R6 — Badge HTTPS and host rules:** IF a badge uses non-HTTPS or an untrusted host, THEN the paired checker shall emit a fail-level `D-BADGE` finding.
- **R6 — Linked badge images:** IF a badge image has no destination link, THEN the paired checker shall emit a fail-level `D-BADGE` finding.
- **R6 — Absolute license badge links:** IF a root README license badge uses a relative link, THEN the paired checker shall emit a fail-level `D-BADGE` finding.
- **R7 — Pre-adoption workflow alignment:** WHEN a repository is not CiCd-adopted, the paired checker shall validate CI badges against its registered workflow name.
- **R7 — Adopted workflow consistency:** WHEN source validation checks a CiCd-adopted repository committing `.github/hexalith-ci.json`, the registry validator shall require `ci.yml` in `docs/module-registry.json`.
- **R8 — Comment-safe Sonar detection:** WHEN detecting admitted Sonar workflows, the paired checker shall ignore inline YAML comments.
- **R8 — Default-branch Sonar trigger:** WHEN detecting admitted Sonar workflows, the paired checker shall require a default-branch push trigger.
- **R9 — Real-disk rule-table parity:** WHEN offline unit tests run, the test suite shall validate every Docs checker script on disk against the single rule table.
- **R9 — Preview rule-check precedence:** WHEN previewing local edits, the registry source validator shall inspect working-tree scripts before committed blobs.
- **R9 — Symlink rejection in preview:** IF a preview checker script is a symlink, THEN the registry source validator shall fail validation.
- **R9 — Hidden GitHub README failure:** IF a repository commits `.github/README.md`, THEN the paired checker shall emit a fail-level checked-page `D-README` finding.
- **R9 — Sentence-ending package IDs:** WHEN scanning READMEs for package identifiers, the paired checker shall match unquoted package IDs immediately before a period.
- **R10 — Config-mode silent off behavior:** IF a CiCd repository sets mode `off` under `--mode config`, THEN the paired checker shall emit zero content findings.
- **R10 — Config-error visibility in off mode:** IF an `off`-mode repository contains invalid enforcement configuration, THEN the paired checker shall still emit `D-ENFORCEMENT` findings.
- **R12 — Bounded step summary:** WHEN a checker writes a job summary, the shared summary helper shall cap each summary write below 256 KiB.
- **R12 — Repeatable repository deduplication:** IF a caller passes duplicate `--repo` flags, THEN the paired checker shall emit each finding once.
- **R13 — HTML entity link unescaping:** WHEN extracting links, the paired checker shall unescape HTML entities before validation.
- **R13 — Strict HTML link attributes:** WHEN extracting HTML links or images, the paired checker shall ignore custom attributes such as `data-href` and `data-src`.
- **R13 — Explicit branch-ref normalization:** WHEN resolving GitHub file links, the paired checker shall normalize `refs/heads/main` URLs to `main`.
- **R18 — Scoped vocabulary checking:** IF one paragraph maps `business module` to `domain module`, THEN the paired checker shall still report unmapped `domain module` paragraphs.
- **R19 — HTML comment fence isolation:** WHEN scanning Markdown fences, the shared parser shall ignore fenced examples inside HTML comments.
- **R19 — Unclosed EOF fence detection:** IF a Markdown fence remains unclosed at end of file, THEN the paired checker shall emit a `D-RENDER` finding.
- **R19 — Strict text prompt fences:** IF a quickstart prompt uses a non-`text` fence, THEN the paired checker shall emit a fail-level `D-PROMPT` finding.
- **R19 — Prompt body checks on bad fence:** WHEN a quickstart prompt uses a non-`text` fence, the paired checker shall still evaluate the remaining prompt body rules.
- **R19 — Consistent prompt prefix check:** WHEN validating quickstart prompts, the shared parser shall require the first non-empty line to equal the fixed quickstart prefix.
- **R19 — Unsafe secret-chat wording:** IF a prompt asks or requests secrets in chat, THEN the paired checker shall emit a `D-PROMPT` finding.
- **R19 — Inline code-span fence safety:** WHEN scanning fence openings, the shared parser shall ignore inline triple-backtick code spans.
- **R19 — Output fence protection:** IF prose mentions `prompt` before a non-prompt output block, THEN the shared parser shall not classify that `text` fence as a prompt.

## Invariants & Boundaries

- Binding invariants: `NFR-3` (honest claims), `NFR-5` (one source per rule), `NFR-9` (contained agent actions).
- Must not change: `.github/` workflows or configs (kept in Story `2.9` so `Hexalith.Docs` inventory confirmation in `launch-ledger.md` is preserved), sibling repositories, `references/*`, built Story `2.1`–`2.3` plans, Python 3.12+ standard-library-only offline execution, `D-BADGE` non-suppressibility, or `docs/module-registry.json` confirmation/sonar fields.
- Any new shared script module citing `D-*` rules must be registered in the registry source validator's checker list so offline real-disk `NFR-5` tests cover it.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R6, R7, R8, NFR-3 | `Hexalith.Platform` (`tuple-ci.yml`) badge fixture; HTTP/untrusted/unlinked/relative-license badges; `Hexalith.Builds` (`ciOwnerTarget: self`) vs CiCd-adopted repo committing `.github/hexalith-ci.json`; commented or non-default-branch Sonar YAML | `Hexalith.Platform` and `Hexalith.Builds` pass; invalid badges emit fail-level `D-BADGE`; CiCd-adopted non-`ci.yml` fails `--check-sources`; non-admitted Sonar fails | Offline `unittest` |
| R9, NFR-5 | Real Docs checker scripts on disk; preview script edit and symlink; `.github/README.md` fixture under `--mode fail`; package ID ending a sentence before `.` | Offline test validates all real scripts against rule table; preview checks local edit and rejects symlink; `.github/README.md` emits fail-level checked-page finding and exits non-zero; sentence-ending package ID matches | Offline `unittest` |
| R10, R12 | CiCd repo with `docs: off` under `--mode config` vs `--mode warn` vs invalid config; 21-repo paired run with `--summary`; duplicate `--repo` flags | `--mode config` emits 0 content findings (invalid config still emits `D-ENFORCEMENT`); `--mode warn` still reports findings; summary stays below 256 KiB with truncation notice; duplicate `--repo` emits single finding set | CLI run + offline `unittest` |
| R13 | HTML-escaped links, `data-href`/`data-src` across link/image/src patterns, `github.com/.../refs/heads/main`, local relative links / root-escape / `#fragment` / `#L<n>`, unmocked CLI `--mode` exit codes | Links resolve accurately; custom attributes ignored; `refs/heads/main` normalizes to `main`; all CLI modes exit as expected | Offline `unittest` |
| R18, R19, NFR-9 | Mixed vocabulary paragraphs; HTML-commented fences; unclosed EOF fence (`fail` on checked page, `report` on other doc); inline triple-backtick code spans; non-`text` prompt fence with body violations; `ask`/`request` secret wording; prose mentioning `prompt` between `csharp` and output `text` or `"command prompt"` before output | Unmapped paragraphs reported; unclosed EOF emits `D-RENDER`; non-`text` prompt emits `D-PROMPT` `fail` and still reports body violations; output fences not misclassified as prompts | Offline `unittest` |

Verify: Run `python3 -m unittest discover -s scripts/tests`, `python3 scripts/validate_registry.py --check-sources`, and `python3 scripts/docs_paired_check.py --mode warn --summary /tmp/summary.md` (confirm summary size `< 256 KiB` with truncation notice and zero `Hexalith.Platform` badge contradiction).

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md
- retrospective — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release-retrospective.md, Findings #3, #4, #7–#10, #12, #15 and Action Items #2, #3, #4
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-6, AD-7, AD-8, AD-12, AD-17
- standard — docs/documentation-standard.md, Author and review a page
- guide — docs/development.md, Build and test

## Notes

- Decision: 2026-12-19 — Split original Story `2.4` into Story `2.4` (shared Markdown/prompt parser, bounded summary helper, paired checker, and registry source checks; unblocks Story `2.5` with zero `.github/` changes) and Story `2.9` (CI workflows, live-link/agent-rule/calibration hardening, Docs working-tree parity, `docs/development.md`, and `deferred-work.md`).
- Decision: 2026-12-19 — `off` mode silences content findings only under `--mode config` (explicit `--mode warn`/`fail` still reports findings, and invalid configs still emit `D-ENFORCEMENT`); `.github/hexalith-docs.json` remains restricted to `warn|fail`.
- Decision: 2026-12-19 — Normalize `refs/heads/main` to `main` on `github.com/{blob,tree,raw}/` URLs as well as `raw.githubusercontent.com` (intentional pragmatic relaxation of literal AD-7 wording).
- Decision: 2026-12-19 — Emit `D-RENDER` (`fail` on checked pages, `report` on other docs) for unclosed EOF fences, and emit `D-PROMPT` `fail` for non-`text` prompt fences while continuing to evaluate the remaining prompt body rules in the same pass.
- Decision: 2026-12-19 — Enforce non-HTTPS, untrusted `shields.io` host, unlinked badge images, and relative root README license links under non-suppressible `D-BADGE` (badge-specific enforcement of `D-BADGE` + `D-RENDER`) and update existing unit tests in `scripts/tests/test_docs_paired_check.py` that previously allowed unlinked or relative badges.
- Covers retrospective Action Items #2, #3 (shared Markdown/fence/prompt parser and bounded summary helper), and the paired-checker / registry-source portion of #4 (real-disk `NFR-5` test and missing tests for `checked_and_other_pages`, `check_registry_rules`, local links/fragments, and unmocked `docs_paired_check.main()` exit codes).
