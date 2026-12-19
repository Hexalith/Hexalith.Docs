---
ticket: 2
baseline_revision: 51cf747a2f33f9d6f19cf5e180119d8575cb1855
status: built
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 2
type: feature
---

# Publish the standard and inventory

## Migration notes

The migrated tracker supplied status only. The baseline above identifies the starting commit for this resumed work.

## Resumed scope

The Docs maintainer needs a reproducible inventory before publishing the hub. Publication approval covers only the baseline above. Keep all follow-up work unstaged and unpublished. Preserve the existing uncommitted exposure records including all edits to the launch ledger. Do not edit the exposure review or its story. Keep all source pins unchanged.

## Tasks and acceptance

- [x] Check the root Start here links, overview and standard. Validate a single Markdown rule table with one entry per ID against the pinned Builds checker and AI.Tools instruction files. Preserve the public catalog gate for maintainer-confirmed values.
- [x] Reconcile docs/module-registry.json with the two pinned tools/release-packages.json manifests, adding the missing Folders and Projects EventStoreExtensions packages and counts as proposals for a maintainer commit. Preserve existing status and Sonar fields. No agent confirmations.
- [x] Extend scripts/validate_registry.py to validate required fields and pinned file evidence for all 21 rows, including package IDs and complete package-to-README mappings with root fallback. Keep offline CI independent of submodules. Use the Docs tree, its 19 direct gitlinks and the external BmadSkills revision `c0b2171aa205ba2743413a7e61732a16762d4b8b` in the launch ledger, available at ../bmadskills. Distinguish exposure evidence from inventory approval. Fail clearly on missing evidence.
- [x] Apply the architecture's AD-16 inventory rules to the validator, ledger and capacity forecast. Bind owner confirmation to an exact source revision and package set. Only confirmed empty inventories qualify for exemption. Legacy empty rows and changed sets stay pending and keep migration and forecast open. Update only the untouched inventory table at the top of _bmad-output/initiative-docs/launch-ledger.md as proposed evidence. Provide a reproducible forecast from registry data. Cover all three cases and source and rule checks in scripts/tests. Document usage in docs/development.md.
- [x] Report evidence and any remaining maintainer decisions. Leave the story open while acceptance is pending.
- [x] In scripts/validate_registry.py and scripts/registry_sources.py distinguish preview inputs from the committed catalog, verify available Docs history offline and keep shallow validation usable without awarding an unverified exemption. Require history for acceptance and forecasts.
- [x] In the same validators bind README overrides to individual projects, cover the pinned Copilot instructions, and reject rule tables hidden inside code fences or HTML comments.
- [x] In scripts/inventory.py reject invalid acceptance dates and outstanding readability or hosted checks before closing a migration. Cover these changes in scripts/tests and explain the checks in docs/development.md.
- [x] In scripts/registry_sources.py check every catalog input against the pinned regular files even when Git ignores working files. In scripts/validate_registry.py require usable navigation with visible labels. Test both checks in scripts/tests/test_registry_sources.py.
- [x] In scripts/registry_sources.py resolve project package IDs in declaration order and reject unresolved conditional overrides. In scripts/inventory.py use the publication verifier's stable version grammar. Test both in scripts/tests.
- [x] Separate Docs review evidence from package approval in scripts/validate_registry.py, scripts/registry_sources.py and scripts/inventory.py. Allow a later ledger entry for a reviewed Docs commit with unchanged public pages, registry, pins and validation inputs. Check both review links against that commit. Withhold credit when history is unavailable in shallow CI. Test in scripts/tests and explain in docs/development.md.

## Verification

Use local checks only during implementation. Run disposable jobs with `run-with-temp` and keep any temporary workspaces under its private `$TMPDIR`. Keep the approved registry, maintainer evidence and ledger unchanged.

Validate all 21 registry rows and verify the standard, overview and inventory signed out. The forecast alone previews the working tree. The combined catalog command must reject uncommitted inputs and must pass on the maintainer's frozen candidate before publication.

```sh
run-with-temp python3 scripts/validate_registry.py
run-with-temp python3 scripts/validate_registry.py --check-sources
run-with-temp python3 scripts/validate_registry.py --forecast
run-with-temp python3 scripts/validate_registry.py --check-sources --check-catalog --forecast
run-with-temp python3 -m unittest discover -s scripts/tests
git diff --check
```

## Acceptance evidence on 18 December 2026

- The [exposure disposition](../../../launch-ledger.md#security-disposition-and-final-check) covers the exact baseline only. Signed-out requests from [Start here](../../../../../README.md#start-here) returned HTTP 200 without redirects for the [overview](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/overview.md), [standard](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/documentation-standard.md) and [registry](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/module-registry.json). GitHub served public main at `ffeade53bf39e1a65408029cb216e7902940ead4`, the baseline’s parent. All three files matched the baseline line for line. The public registry still listed 101 packages.
- At 22:57 UTC on 18 December, all three Start here links returned HTTP 200 without redirects signed out. GitHub served proposal `e1e621340fb80cdd38761f0910e87db2f8822a9b`. The raw registry matched the proposal digest, with 103 IDs and all 21 descriptions still proposed. Security review of continued visibility is required for this revision.
- The standard defines 15 unique rules. The pinned Builds checker cites D-BADGE, D-LENGTH and D-README. The five root AI.Tools instruction files and the separately checked Copilot entry cite no rule IDs.
- The 19 baseline gitlinks, Docs tree and recorded external BmadSkills tree account for all 21 rows. The Folders manifest at `6c01fad3700336f55f53cb979e557488dc4a2079` and Projects manifest at `fa955a4591973150a86a8727ed65249548a4a2cb` each declare six packages. Both added projects are packable and map to their repository README. The proposal maps 103 IDs across 16 repositories to 19 project READMEs and 84 root fallbacks. These are source mappings. Release and gallery verification remain separate.
- The [Builds 6.3.1 receipt](https://github.com/Hexalith/Hexalith.Builds/releases/download/v6.3.1/hexalith-package-publication.v1.json) returned HTTP 200. Its two package IDs matched the pinned tool projects and both file lists included README.md.
- At the proposal stage, offline and pinned-source validation passed. All 35 tests passed here and in a shallow checkout without source repositories. The five findings below were fixed. The catalog check then exited 1 because all 21 inventories and descriptions still had proposed status.

## Maintainer decisions

- On 18 December 2026 the authorized owner approved [all 21 rows and their exact source revisions](../maintainer-acceptance.md), including 21 descriptions, 17 category recommendations, 103 IDs across 16 repositories and five empty sets. Four existing category confirmations and all badge keys remain unchanged.
- AI.Tools, BmadSkills, CiCd, Docs and Platform have owner-approved empty inventories. The owner explicitly approved BmadSkills `c0b2171aa205ba2743413a7e61732a16762d4b8b` for inventory use. The registry and ledger record those decisions.
- After proposal commit `e1e621340fb80cdd38761f0910e87db2f8822a9b`, the maintainer confirmed the reviewed values. The 18 December working tree passed the then-current offline, pinned-source and catalog checks, all 35 tests and `git diff --check`. The [committed result](#committed-candidate-on-19-december-2026) supersedes this preview.
- Inventory approval grants no push, release or publication authority. The earlier security disposition covers neither the public proposal nor the confirmed catalog.

## Follow-up verification on 19 December 2026

The earlier working-tree catalog result and 35 tests describe the previous validator. The revised checks address the four limits in the [owner review](../maintainer-acceptance.md#validator-limits-found-during-review), distinguish previews from committed inputs and check migration evidence against the approved source.

- Offline and pinned-source checks passed for all 21 rows. All 45 tests passed here and in a depth-one checkout without submodules. The shallow check withheld the Docs exemption and the forecast refused missing history. `git diff --check` passed.
- The full-history preview still shows five exemptions, 103 IDs awaiting verification across 16 publishers and 21 open migrations. The registry digest matches the owner review.
- `run-with-temp python3 scripts/validate_registry.py --check-sources --check-catalog --forecast` exited 1 as expected for the uncommitted registry and launch ledger. A passing result on the maintainer commit, security disposition, publication authorization and signed-out checks of the published candidate remain outstanding.

### Second review on 19 December 2026

All nine findings from the two review passes have regression coverage. All 54 tests passed locally and in a depth-one checkout without submodules. The shallow run withheld the Docs exemption and refused the forecast without history. Offline validation, the 21-source audit, the full-history forecast and `git diff --check` passed. The inventory digest and forecast totals are unchanged.

The combined command exited 1 as expected while the registry, ledger and three validator scripts differed from HEAD. This preview preceded the separate validator and maintainer commits.

At 07:22 UTC on 19 December, the three Start here links returned HTTP 200 signed out. GitHub served proposal `e1e621340fb80cdd38761f0910e87db2f8822a9b` and all three raw files matched that commit byte for byte. That registry listed 103 IDs and zero confirmed descriptions.

### Committed candidate on 19 December 2026

The [guide hub requirements](../epic-establish-a-guide-hub-that-maintainers-can-publish.md#requirements) have the following evidence at Docs `828438f1c91cfcfff8688b28bcd7dde74b7fe286`. The validator landed separately at `2f7062a069880e143e890b0c961a3dfce853e8f5`.

- **R1 and NFR-5, standard.** The source audit passed against the single 15-rule table, the pinned Builds checker and AI.Tools instructions. The [Documentation run](https://github.com/Hexalith/Hexalith.Docs/actions/runs/50459736157) passed the offline registry and test steps. All 54 local tests passed.
- **R2, inventory.** Before these follow-up edits, `run-with-temp python3 scripts/validate_registry.py --check-sources --check-catalog --forecast` exited 0 on the clean maintainer commit with no preview inputs. The four expected files changed. The registry diff consisted solely of the 59 [approved status changes](../maintainer-acceptance.md). All 21 inventories are complete with zero unknown counts. The [ledger](../../../launch-ledger.md#publication-and-release-decisions) tracks the outstanding migrations and package evidence.
- **R10, public access.** At 07:33:47–48 UTC, all three [Start here](../../../../../README.md#start-here) links returned HTTP 200 signed out without redirects. GitHub identified the maintainer commit on each page. The raw overview, standard and registry on `main` matched that commit byte for byte. Registry SHA-256 was `013f0e7dd6e35bec18d56b68728c01a6644febca66f9bb30a3b0116ed42bfca2`.

**Still in review.** The [security disposition](../../../launch-ledger.md#security-disposition-and-final-check) covers the earlier baseline only. The security and Docs maintainers must reconcile continued visibility and separate authorization for the actual public revision. These notes are outside the checked commit. See the [remaining steps](../maintainer-acceptance.md#maintainer-recording-steps).

## Review Triage Log

| Finding | Verdict | Evidence and correction |
| --- | --- | --- |
| Shallow Docs checkout | high | The offline audit called merge-base against an earlier approval even with only HEAD available. Separate offline validation from history verification and require the history for source and publication evidence. |
| Catalog test | medium | The test read current statuses and required outstanding decisions, so full confirmation would break CI. Use explicit pending and approved fixtures. |
| Republish credit after renewal | high | The ledger accepted a count without identifying the reviewed packages or revision. Require positive verification to match the renewed inventory and a release version. |
| Non-packable project | medium | The manifest branch ignored the explicit packability value. Reject unconditional false declarations. |
| Empty package README | medium | The project override checked only existence while the fallback checked content. Require nonblank content for both. |
| Catalog preview | medium | The CLI accepts the working registry and ledger, including alternate input. The reviewed 59 changes pass while HEAD still contains proposals. Distinguish preview from committed evidence. |
| Docs approval history | high | The offline path returns the claimed SHA without comparing inputs even with full history. A changed input can therefore retain an exemption or conflict with a pending ledger. |
| Package ownership | high | Comparing path sets loses project identity. The publication verifier selects by parent directory, so swapped directories can misdirect both packages. |
| Instruction coverage | medium | The pinned Copilot instructions exist below .github and the root-only tree listing omits them. |
| Visible standard | medium | The header scan counts lines inside comments and fenced examples as a rule table. |
| Migration closure | medium | The forecast discards both review cells and accepts impossible dates before subtracting migrations from the workload. |
| Publication evidence | high | This existing owner gate stays open. At 23:42 UTC on 18 December all three links returned HTTP 200 without redirects signed out. The raw files matched public proposal `e1e621340fb80cdd38761f0910e87db2f8822a9b` with 103 IDs and zero confirmed descriptions. The prior disposition only covers the baseline. |
| Reused Level 1 checks | medium | A date and two status words survive a changed pin. Bind the ledger's review cells to the source with evidence links before the forecast can count a migration as closed. |
| Docs root project | high | Neither the package input comparison nor the source directory scan includes a root project. A new packable project could leave the old empty exemption in place. |
| Hidden navigation | medium | The hub checks search raw text, so comments and code can hide the links. Apply the same visibility filter to navigation. |
| Preformatted table | medium | An HTML pre block bypasses the fence filter, and the table would render as text. Exclude these blocks. |
| Earlier acceptance evidence | low | The 35-test and catalog results describe the prior validator. Preserve the owner's historical record and identify the new preview and outstanding acceptance check separately. |
| Untracked hub page | high | The catalog tests working files, and Git diff omits files absent from both the index and commit. A local overview can mask a missing public page. |
| Docs review identity | high | The forecast replaces the Docs pin with its inventory approval. Page changes preserve that exemption and can wrongly retain old review credit. |
| Nonfunctional navigation | medium | The closing link syntax alone passes for inline code, images and text with no link label. |
| Project package overrides | high | The first XML match can report a superseded or conditional ID as the manifest identity. |
| Invalid release metadata | medium | The ledger accepts empty metadata components or underscores that the stable package verifier rejects. |
| Uncommitted validator | high | The catalog input list omitted its four Python files. The staged owner records alone would leave different validation rules in a clean checkout. Include the scripts in the existing comparison and keep validator delivery separate. |
| Module review identity | high | The two existing evidence cells both checked the module pin. Check the Docs result against a Docs commit that actually pins the module, and the hosted result against that module revision. |
| Direct and external root projects | high | The tree lists root projects only for Docs. Apply the same root discovery to all sources so directory inventories cover explicitly packable root projects. |
| Comment between label and target | medium | Removing inline comments joined separated Markdown syntax into a link. Preserve a boundary when filtering comments. |

## Plan Change Log

1. The resumed review found that preview checks could overstate acceptance and miss invalid rule and package evidence. Added regression tasks for the six validator findings. Keep the 21 approved rows, all existing owner edits, source pins, offline CI, source mapping and zero republish credit. The implementation is already committed and the pending edits belong to the maintainer. Apply corrections on top without reverting either. Keep any validator changes separate from the maintainer recording step. Leave publication and continued visibility to the authorized maintainers.
2. Quick review found five cases where incomplete or stale evidence could pass. Added tasks for committed files, visible links, package identity, release syntax and independent Docs review evidence. Preserve the existing working tree, approved registry, ledger, source pins, and offline behavior. No implementation edits from this run preceded review. Keep publication and acceptance open.
