---
title: "Publish community and organization pages"
ticket: 1
status: blocked
interactive: true
review: "medium"
baseline_revision: "6b0e50f79f8c51aa4e72d5727ae32815b1c59931"
blocked_at: "2026-12-31"
blocked_reason: "Local candidate only. Await maintainer decisions, publication, inheritance, reporting and signed-out verification. No launch credit."
---

# Community pages on 31 December 2026

The standalone `Hexalith/.github` checkout started empty on `main` (no baseline commit). Its files are local candidates. The launch maintainer approved [No-Go on 1 January 2027](../../../launch-ledger.md#launch-checkpoints) with nine gates open. Community publication remains pending. Withhold the Try it link and any announcement.

## Verification & AC Proof

Paths for community pages refer to the organization repository. Checks used signed-out HTTP and a fresh Chrome profile for public surfaces and read-only GitHub CLI queries for settings.

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R1 | profile/README.md:1–36 | Rendered with `markdown-it` and compared with the pinned registry | 36 lines, 9 business and 12 technical modules, 21 matching sentences, chat in development, no trial link. Signed out at [Hexalith](https://github.com/Hexalith), only popular repositories. Publication NOT VERIFIED. |
| R4 | scripts/live_link_check.py:267 and docs/development.md:61 | Compared paginated public repository data with the weekly check | 0/21 descriptions and 0/21 topic sets matched. Maintainer sets both, preserving unrelated topics. Hosted weekly report NOT VERIFIED. |
| R5 | Archive review below | `gh api 'orgs/Hexalith/repos?type=public&per_page=100' --paginate` | 40 earlier candidates plus one newer repository outside scope. No decisions recorded or applied in this work. |
| R6 | profile/README.md:5–34 | Inspected rendered repository links and live pin area signed out | Catalog lists only in-scope repositories. Owner choice and verification of up to six pins, Platform first under the PRD assumption, pending. |
| R7 | .github/docs-revision:1 and .gitmodules:1 | Checked signed-out destinations and compared raw files with `git show` | [Approval](../../../launch-ledger.md#continued-visibility-on-20-december-2026) covers only `ee4044af845a4cb8cfb6b44f30dc094c501bfcee`. The 16-character web references resolved to this commit. Overview, standard, registry and development guide matched. No approval inferred for later Docs commits. |
| R8 | CONTRIBUTING.md:1, CODE_OF_CONDUCT.md:1, SECURITY.md:1, SUPPORT.md:1, .github/ISSUE_TEMPLATE/ and .github/PULL_REQUEST_TEMPLATE.md:1 | Reviewed Markdown, bug and feature templates, support contact link and PR checklist. Checked local destinations and public URLs | One registered development guide. 20 absent paths remain open. PRD owner must reconcile 2.1 with the [Contributor Covenant 3.0](https://www.contributor-covenant.org/version/3/0/code_of_conduct/) adaptation. Confirm support and moderation routes before publication. |
| R9 | CONTRIBUTING.md:9 | Read default branch trees for all 21 including separate root, docs and .github listings for Conversations. Checked [Docs community standards](https://github.com/Hexalith/Hexalith.Docs/community), community profile API and issue chooser | No inherited defaults observed. Chooser required sign-in. Agents, EventStore, FrontComposer, Memories and Tenants retain CONTRIBUTING. EventStore also retains its conduct file. After publication move repository-specific guidance into owning development guides, remove overrides and verify [inheritance](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file), including issue and PR forms. |
| R10 | SECURITY.md:5 | `gh api repos/Hexalith/<repository>/private-vulnerability-reporting` on all 63 public repositories | Organization-wide requirement failed. No settings changed or reports submitted. Owner must enable and verify [private reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately) everywhere. Keep individual results private. |
| R15 | .github/workflows/documentation.yml:15–37 and .github/hexalith-docs.json:1 | Signed-out [community repository](https://github.com/Hexalith/.github), `actionlint`, Builds v6.23.3 checker | Public and empty, including an HTTP 200 empty page at the profile path. Local org profile in warning mode had zero findings. Hosted CI and immutable organization revision NOT VERIFIED. |
| Generated sections and CI drift | scripts/render_organization.py:19–96 | `python3 scripts/render_organization.py --repo-path ../github --check` and negative tests | Initially failed for both empty sections. Passed after generation. Rejects unconfirmed entries, hidden content, marker errors, mismatched pin and edits. The initial organization commit must include a mode 160000 Docs gitlink at the reviewed revision. No staging, commit or push here. |

## Publication dependencies

Use the [local commands](../../../../../docs/development.md#update-the-organization-pages). The approved Docs pin predates the renderer. The organization caller uses a byte-identical copy with the pinned Docs libraries. Compare the copies before publication. Switch to the submodule script and retire the copy once an approved pin includes it. Verify the hosted workflow, then supply the published organization SHA and checkout to the Docs paired check. Repeat signed-out checks of the profile, every guide, community file and chosen pin. Check inherited forms without submitting anything.

Ruling — Propose repository Issues for support because all 21 have Issues enabled. The organization maintainer can replace the proposal before publication. Use only the authorized Docs revision to avoid linking later changes. This leaves 20 development guides unlisted until their owners supply paths and a new revision receives approval.

## Archive review

The [brief](../../../brief-docs-2026-11-09/addendum.md#archive-candidates-awaiting-review) groups 40 candidates without a complete name list. Reconcile this public inventory with the original scope. The additional `FrontComposer` appeared on 27 December and is distinct from the in-scope `Hexalith.FrontComposer`. Only the maintainer may choose keep, archive, make private or transfer. Record the date and application evidence, including explicit keeps. Never delete. For archived packages with replacements, verify deprecation and the replacement on NuGet.

| Public repository | Maintainer disposition | Applied evidence |
| --- | --- | --- |
| `FrontComposer` | Pending | — |
| `Hexalith` | Pending | — |
| `Hexalith.AI` | Pending | — |
| `Hexalith.AI.Project` | Pending | — |
| `Hexalith.Applications` | Pending | — |
| `Hexalith.ChatClient` | Pending | — |
| `Hexalith.Contacts` | Pending | — |
| `Hexalith.DaprIdentityStore` | Pending | — |
| `Hexalith.Documents` | Pending | — |
| `Hexalith.Documents_OLD` | Pending | — |
| `Hexalith.Domains` | Pending | — |
| `Hexalith.Dynamics365Finance` | Pending | — |
| `Hexalith.EventStores` | Pending | — |
| `Hexalith.ExternalSystems` | Pending | — |
| `Hexalith.FrontShell` | Pending | — |
| `Hexalith.GitStorage` | Pending | — |
| `Hexalith.Identities` | Pending | — |
| `Hexalith.IdentityStores` | Pending | — |
| `Hexalith.Inventories` | Pending | — |
| `Hexalith.KeyValueStorages` | Pending | — |
| `Hexalith.MarkdownEditor` | Pending | — |
| `Hexalith.MyNewModule` | Pending | — |
| `Hexalith.MyNewPackage` | Pending | — |
| `Hexalith.NetAspire` | Pending | — |
| `Hexalith.Oidc` | Pending | — |
| `Hexalith.Sales` | Pending | — |
| `Hexalith.Security` | Pending | — |
| `Hexalith.Security_OLD` | Pending | — |
| `Hexalith.Streams` | Pending | — |
| `Hexalith.Tasks` | Pending | — |
| `Hexalith.Templates` | Pending | — |
| `Hexalith.Todos` | Pending | — |
| `Hexalith.UrlToText` | Pending | — |
| `HexalithApp` | Pending | — |
| `HexalithAspire` | Pending | — |
| `kernel-memory` | Pending | — |
| `ollama` | Pending | — |
| `open-webui` | Pending | — |
| `qdrant` | Pending | — |
| `semantic-kernel` | Pending | — |
| `slide-video-producer` | Pending | — |

## Review

Independent medium two-pass reviews covered the pages, both renderer copies, caller, registry, weekly reporting, tests, ledger and evidence. Reproduced and fixed hidden sections in Markdown fences, test dependence on live confirmation states and truncated GitHub responses. Corrected the catalog file list. No findings rejected. Reviewers could not verify remote state from the diff. The read-only checks above establish the current baseline only.

All 198 tests passed with `python3 -m unittest discover -s scripts/tests`. Registry validation with and without `--check-sources` passed with 19 pending inventories. The paired Docs check found no issues. The agent check reported the existing context advisory and the Builds hub check reported the missing local license. No new suppressions. Both generated sections failed on intentional drift and passed after regeneration in a disposable checkout. A changed revision failed. The organization patch includes the gitlink and passed `git apply --check --whitespace=error` against an empty repository.
