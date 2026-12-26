---
id: 14
type: story
title: "Add PR title edit trigger and deliver qualified Builds guard in CiCd"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R2, R9, R10, R11, R14]
invariants: [NFR-5, NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md, _bmad-output/initiative-docs/deferred-work.md, docs/documentation-standard.md]
after: [10]
refined: true
hitl: true
risk: medium
---

# Add PR title edit trigger and deliver qualified Builds guard in CiCd

## Description

Standalone `Hexalith.CiCd` adds pull-request title edit re-triggering to rendered module CI workflows and delivers the Story 2.10-qualified Builds guard release across registered managed modules without waiting on the Sonar policy and access decision.

- **PR title coverage:** Update the rendered module CI workflow template so editing a pull request title after opening re-runs the guard and catches added planning IDs or skip markers.
- **Retire withheld guard deliveries:** Replace the withheld `v6.24.1` and `v6.24.2` deliveries on live `delivered/*` refs (and `v6.23.4` in CiCd's own documentation workflow) with the qualified Builds release, keeping explicit `docs: warn`, `readmeSamples: false`, and `docsSuppressions: []`.
- **Maintainer delivery:** The CiCd maintainer reviews, validates online, merges, and delivers the refreshed outputs; module owners verify hosted warning parity and PR title-edit guard rejection.

## Requirements

- **R2 — PR title trigger:** WHEN CiCd renders a managed module CI workflow, the rendered `pull_request` trigger shall declare activity types `opened`, `synchronize`, `reopened`, and `edited`.
- **R2 — Title re-check:** WHEN a pull request title is edited after opening to include a planning ID or skip marker, the delivered module CI workflow shall re-run the qualified guard to reject the pull request.
- **R10 — Qualified tag:** WHEN Story 2.10 qualifies the patched Builds guard release, CiCd shall regenerate every registered managed module from setup against that tag with explicit `docs: warn`, `readmeSamples: false`, and `docsSuppressions: []` unless repository setup declares a maintainer-reviewed override.
- **R11 — Own CI pin:** WHEN CiCd updates its standalone documentation workflow, CiCd shall pin the same qualified Builds release tag used for managed delivery.
- **R11 — Own CI parity:** WHEN CiCd validates its own repository, CiCd's hosted standalone documentation check shall match local checker output on the same revision and emit only catalog rule IDs.
- **R9 — Delivery gate:** IF render drift, approval-reader validation, or full hosted CiCd validation fails, THEN the CiCd maintainer shall withhold delivery to managed modules.
- **R14 — Hosted evidence:** WHEN managed delivery updates each registered module, the reviewer shall record the accepted delivery SHA, Builds tag, resolved gitlink, suppression count, checker elapsed time, and local-to-hosted warning parity for that module commit.

## Invariants & Boundaries

- Binding invariants: `NFR-5` (One source per rule), `NFR-9` (Contained agent actions).
- Must not change: Maintainer-only control over entry points and dev containers, preserved foreign text and `bmad:context` blocks, pilot sample hooks, or existing warning modes and empty suppressions.
- Scope boundary: Covers the PR-title trigger fix and qualified guard re-delivery for currently registered managed modules independently of Sonar (`2.11`–`2.12`). Shared Sonar enrollment, missing module registrations (`ChatBot`, `Platform`, `Projects`, `Timesheets`), pilot native-sample transition, `docs(readme)` release-policy admission, and authorized Docs gitlink adoption remain with Story 2.7.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R2 · Rendered PR trigger | Rendered managed CI workflows across all registered modules | `on.pull_request.types` equals `[opened, synchronize, reopened, edited]` with zero render drift | CiCd render drift check and template unit tests |
| R2, NFR-9 · Edited PR title | Pull request whose title is edited after opening to add a planning ID or `[skip ci]` | Hosted CI re-triggers on `edited` and fails in Stage 1 guard | Hosted PR title-edit check on a managed module or controlled sandbox |
| R10, R11, NFR-5 · Qualified tag & own CI | CiCd release pin, rendered callers, perimeters, and CiCd's standalone documentation workflow | All reference the exact Story 2.10-qualified tag (`> v6.24.2`); CiCd hosted documentation job matches local standalone checker JSONL and cites only IDs in the 16-rule Docs catalog | Full hosted CiCd validation including online checks, local parity replay, and catalog ID resolution |
| R9, R14, NFR-9 · Managed delivery parity & perimeter boundaries | Accepted `delivered/<Repo>` refs for registered managed modules | Every delivered module replaces withheld `v6.24.1`/`v6.24.2` with the qualified tag; local pre-push check and hosted warning findings, suppression counts, and exits match; only CiCd-owned perimeter regions change while foreign text, `bmad:context` blocks, and maintainer-only entry-point/dev-container control remain intact | Delivery report comparison, hosted-to-local parity audit, and perimeter diff check |

Verify: From standalone `Hexalith.CiCd` with the Story 2.10-qualified tag present locally, run `run-with-temp uv run --locked --script --python 3.12 tools/render.py --check`, pass full hosted CiCd validation (including online checks), confirm `delivered/*` refs advance off withheld `v6.24.1`/`v6.24.2`, and verify hosted warning parity and a PR title-edit guard rejection.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md, Requirements and Rollout dependencies on 26 December 2026
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-2, AD-6, AD-8, AD-11 and AD-12
- finding — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md, Separate verified handoff defect in Hexalith.CiCd (for Story 2.7)
- deferred — _bmad-output/initiative-docs/deferred-work.md, CiCd PR title trigger
- catalog — docs/documentation-standard.md, D-PLANNING and D-ENFORCEMENT

## Notes

- Medium risk. Updating the shared `ci.yml` template and Builds tag affects every registered managed repository.
- Observed `Hexalith.CiCd` state at `963ddc3a` (`v2026.12.25` `6b11a052` delivered `v6.24.2` to 12 `delivered/*` refs; `Hexalith.Works` stayed held at `16d38142` on `v6.24.1`): `templates/.github/workflows/ci.yml.j2:5-6` omits `pull_request.types`, and `.github/workflows/documentation.yml:29` still pins `v6.23.4` (`82ffd849`). Retiring withheld `v6.24.1` on `Hexalith.Works` requires resolving or explicitly dispositioning any unrelated pre-existing `Hexalith.Works` delivery hold before closing this story.
- Cleanup on completion: retire the matching CiCd `pull_request.types` entry from `_bmad-output/initiative-docs/deferred-work.md` when recording the verified delivery result.
- Story 2.10 qualified Hexalith.Builds v6.24.4 (fb2cffb87ed5f541b292dc3912a4694aad4f8f4b) for CiCd delivery (v6.24.5 at 0818c1c04 differs only by an AI.Tools gitlink sync; all 13 delivered/* refs are already at 5ed97e78 on v6.24.3 with the Hexalith.Works hold lifted).
