---
id: 13
type: story
title: "Fix reproduced Builds guard bypasses and publish patch release"
parent: epic-keep-documentation-accurate-through-ci-and-release
covers: [R2, R11]
invariants: [NFR-9]
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md, _bmad-output/initiative-docs/deferred-work.md]
after: [6]
refined: false
hitl: true
risk: medium
---

# Fix reproduced Builds guard bypasses and publish patch release

## Description

Standalone `Hexalith.Builds` patches the three guard bypasses reproduced against `v6.24.0`–`v6.24.2` and publishes a new immutable patch release above `v6.24.2` so Story 2.10 can re-qualify the guard for managed CiCd delivery.

- **Protected-file and restore hardening:** Close the multi-external-parent merge bypass, stop automated restore from wrapping bundled unapproved protected-file edits or planning-ID commits on `main` into green `workflow_dispatch` CI, and match protected paths case-insensitively on Linux CI.
- **Maintainer release handoff:** The Builds maintainer reviews, merges, and publishes the patched release with its embedded CLI approval reader intact, then provides the immutable tag, CI run, release run, and package SHA-256 evidence to Story 2.10.

## Requirements

- **R2 — Multi-parent merge:** IF any parent outside the selected commit range differs from the evaluated commit on a protected path without matching maintainer approval, THEN the Builds guard shall reject the commit.
- **R2 — Bundled violations:** IF an evaluated commit range combines owned-file drift with an unapproved protected-file change or a commit-policy violation, THEN the Builds guard shall fail without emitting `drift=true` for automated restore.
- **R2 — Case-variant paths:** IF an unapproved commit adds, modifies, or deletes any case variant of a protected entry-point or dev-container path, THEN the Builds guard shall reject the commit on Linux CI.
- **R11 — Packaged reader:** WHEN the released Builds CLI packages run managed-authority verification outside a Builds source checkout, the embedded verifier shall load the matching approval reader without import failure.
- **R11 — Release handoff:** WHEN Builds CI and package publication succeed for the patched commit, the Builds maintainer shall identify the immutable tag commit above `v6.24.2` with its CI, release, and archive digest links for independent re-qualification in Story 2.10.

## Invariants & Boundaries

- Binding invariants: `NFR-9` (Contained agent actions).
- Must not change: Existing commit-policy rules, skip-marker bans, isolated marker-repair byte preservation (foreign text, `<!-- bmad:context -->`, CRLF), or the approved checker, sample step, and release selector from Story 2.6.
- Scope boundary: Patch and release in standalone `Hexalith.Builds` only. Independent guard qualification stays with Story 2.10; CiCd PR-title trigger and managed delivery stay with Story 2.14; shared Sonar analysis stays with Story 2.11.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R2, NFR-9 · Multi-parent merge | Fast-forward-compatible merge `[B0, B1]` deleting `.devcontainer.json` back to `B0` on push `B1..M` with zero approvals | Guard rejects the merge before product checks | Isolated Git replay and Builds guard unit test |
| R2, NFR-9 · Bundled violation | Single commit or multi-commit push range on `main` combining `.github/dependabot.yml` drift with an unapproved `.devcontainer.json` edit or planning-ID subject | Guard fails and emits `drift=false`; automated restore does not run | Isolated guard + restore contract test on Linux |
| R2, NFR-9 · Case-variant paths | Unapproved commit adding `.DevContainer.json`, `agents.md`, or a directory-prefix case variant such as `.DevContainer/devcontainer.json` or `.GitHub/copilot-instructions.md` on `ubuntu-latest` with literal pathspecs | Guard rejects the commit as an unapproved protected-file change | Isolated guard test on Linux |
| R2, NFR-9 · Marker repair preserved | Isolated owned-marker drift without unapproved protected edits or commit-policy violations | Guard emits `drift=true`; restore repairs only owned markers, preserves foreign bytes, and still requires approval of the repaired commit | Existing restore regression suite |
| R11, NFR-9 · Packaged CLI & release | Published `.nupkg` archives for `Hexalith.Builds.Module.Cli` and `Hexalith.Builds.Evidence.Cli` above `v6.24.2` | Both archives match release manifest SHA-256 digests and run their extracted embedded authority verifier cleanly outside a checkout | Outside-checkout CLI extraction check plus hosted Builds CI and release runs |

Verify: From a disposable checkout of the new Builds tag (`> v6.24.2`), run Builds' locked Python 3.12 guard/restore suite, replay all three previously reproduced bypass fixtures (including a multi-commit push range and a directory-prefix case variant) expecting refusal (`drift=false` on bundled violations), and run the extracted embedded authority verifier from both published CLI `.nupkg` archives outside any checkout.

## References

- parent — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md, Requirements and Rollout dependencies on 26 December 2026
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md, AD-11 and AD-12
- reproduction — _bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md, Reproduced blocking defects in v6.24.1 (and v6.24.2)
- deferred — _bmad-output/initiative-docs/deferred-work.md, Builds guard bypass fixes

## Notes

- Medium risk. A guard defect or missing packaged resource affects every managed repository.
- Reproduced `Hexalith.Builds` locations at `v6.24.1` (`b921aab637a151c3382f2b67dcb95bb10785ba3d`) and `v6.24.2` (`62ebf2f5dee1d18e635d7d32b521728482bdb7f0`): `Github/lib/guard.py:36-46` (single external parent), `Github/lib/guard.py:61-63` + `.github/workflows/ci.yml:196-200` + `Github/lib/restore.py:254` + `Github/lib/guard_commitlint.py:51-52` + `Github/lib/release_state.py:317` (restore laundering), and `Github/lib/guard.py:31` + `Github/lib/expected_state.py:68` (case-sensitive pathspecs). Embedded CLI verifier modules to verify outside a checkout: `module_authority.py` and `maintainer_approvals.py`.
- Cleanup on completion: retire the matching Builds guard bypass entry from `_bmad-output/initiative-docs/deferred-work.md` when recording the verified release result.
