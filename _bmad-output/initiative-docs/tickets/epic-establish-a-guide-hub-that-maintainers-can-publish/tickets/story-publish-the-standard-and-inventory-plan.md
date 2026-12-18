---
ticket: 2
baseline_revision: 51cf747a2f33f9d6f19cf5e180119d8575cb1855
status: built
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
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

## Verification

Validate all 21 registry rows and verify the standard, overview and inventory signed out. See the full criteria in the corresponding epic entry.

```sh
run-with-temp python3 scripts/validate_registry.py
run-with-temp python3 scripts/validate_registry.py --check-sources
run-with-temp python3 -m unittest discover -s scripts/tests
git diff --check
```

## Acceptance evidence on 18 December 2026

- The [exposure disposition](../../../launch-ledger.md#security-disposition-and-final-check) covers the exact baseline only. Signed-out requests from [Start here](../../../../../README.md#start-here) returned HTTP 200 without redirects for the [overview](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/overview.md), [standard](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/documentation-standard.md) and [registry](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/module-registry.json). GitHub served public main at `ffeade53bf39e1a65408029cb216e7902940ead4`, the baseline’s parent. All three files matched the baseline line for line. The public registry still listed 101 packages.
- The standard defines 15 unique rules. The pinned Builds checker cites D-BADGE, D-LENGTH and D-README. The five pinned AI.Tools instruction files cite no rule IDs.
- The 19 baseline gitlinks, Docs tree and recorded external BmadSkills tree account for all 21 rows. The Folders manifest at `6c01fad3700336f55f53cb979e557488dc4a2079` and Projects manifest at `fa955a4591973150a86a8727ed65249548a4a2cb` each declare six packages. Both added projects are packable and map to their repository README. The proposal maps 103 IDs across 16 repositories to 19 project READMEs and 84 root fallbacks. These are source mappings. Release and gallery verification remain separate.
- The [Builds 6.3.1 receipt](https://github.com/Hexalith/Hexalith.Builds/releases/download/v6.3.1/hexalith-package-publication.v1.json) returned HTTP 200. Its two package IDs matched the pinned tool projects and both file lists included README.md.
- Offline and pinned-source validation passed. All 35 tests passed here and in a shallow checkout without source repositories. All five review findings were fixed. The forecast reports 21 open migrations, 16 potential publishers, 103 IDs awaiting verification and five unknown package counts. `run-with-temp python3 scripts/validate_registry.py --check-sources --check-catalog` exited 1 as expected for all 21 rows requiring confirmed catalog text and for missing owner confirmations. The build remains under review until maintainers accept the inventory and the publication gate is satisfied.

## Maintainer decisions

- On 18 December 2026 the authorized owner approved [all 21 rows and their exact source revisions](../maintainer-acceptance.md), including 21 descriptions, 17 category recommendations, 103 IDs across 16 repositories and five empty sets. Four existing category confirmations and all badge keys remain unchanged.
- AI.Tools, BmadSkills, CiCd, Docs and Platform have owner-approved empty inventories. The owner explicitly approved BmadSkills `c0b2171aa205ba2743413a7e61732a16762d4b8b` for inventory use. The registry now carries the reviewed revision and IDs for each row as proposed evidence.
- [Formal recording](../maintainer-acceptance.md#maintainer-recording-steps) awaits a maintainer commit under AD-16. An in-memory rehearsal of the registry and ledger changes passed the catalog and pinned-source checks with zero pending inventories, five exemptions and 103 IDs awaiting verification. The live catalog check remains blocked by the proposed statuses. All 21 migrations remain open.
- No commit, push or publication was authorized. Before publishing a changed revision, reconcile the intervening changes, obtain a new security disposition for that exact commit and repeat the signed-out checks on publication. No public links were added.

## Review Triage Log

| Finding | Verdict | Evidence and correction |
| --- | --- | --- |
| Shallow Docs checkout | high | The offline audit called merge-base against an earlier approval even with only HEAD available. Separate offline validation from history verification and require the history for source and publication evidence. |
| Catalog test | medium | The test read current statuses and required outstanding decisions, so full confirmation would break CI. Use explicit pending and approved fixtures. |
| Republish credit after renewal | high | The ledger accepted a count without identifying the reviewed packages or revision. Require positive verification to match the renewed inventory and a release version. |
| Non-packable project | medium | The manifest branch ignored the explicit packability value. Reject unconditional false declarations. |
| Empty package README | medium | The project override checked only existence while the fallback checked content. Require nonblank content for both. |
