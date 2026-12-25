---
title: "Renew package inventories at the reviewed revisions"
ticket: 5
status: built
interactive: true
review: medium
baseline_revision: "161c398d01c3cbea3b2f5c711e91252863edcf4b"
---

# Package inventory review

## Owner decisions

**25 December 2026 · The owner approved all 20 renewals.** The [launch ledger](../../../launch-ledger.md#inventory-renewal-on-25-december-2026) shows 21 confirmed inventories, including the earlier BmadSkills decision. All 103 IDs across 16 publishers still require independent verification. Five approved empty sets qualify for package exemptions. All 21 migrations remain open.

Docs `161c398d01c3cbea3b2f5c711e91252863edcf4b` selects these 19 gitlinks, its own tree and the [approved external BmadSkills revision](../maintainer-acceptance.md#bmadskills). The ID links point to the identical registry in its parent, with Git blob `e7fd68d7101a1a071575ad73fcaab06d4fd7ec65`. Source links identify the Git objects checked locally. The [previous review](../maintainer-acceptance.md) remains valid only for its original inputs.

| Repository | Reviewed source | Exact registry set | Owner decision |
| --- | --- | --- | --- |
| [Commons](https://github.com/Hexalith/Hexalith.Commons/tree/cc879766c558c46cd2bbe6ac7d73dc20caaff67c/src/libraries) | `cc879766c558c46cd2bbe6ac7d73dc20caaff67c` | [12 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L240-L253) | Approved |
| [PolymorphicSerializations](https://github.com/Hexalith/Hexalith.PolymorphicSerializations/tree/a9f0ae2046e84d68283deb84ef832cab3c8447c1/src/libraries) | `a9f0ae2046e84d68283deb84ef832cab3c8447c1` | [2 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L749-L752) | Approved |
| [AI.Tools](https://github.com/Hexalith/Hexalith.AI.Tools/tree/c00fde1fe594f6b278dcf5dde8ac349ae835f6f9) | `c00fde1fe594f6b278dcf5dde8ac349ae835f6f9` | [`[]`](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L15) | Approved |
| [Agents](https://github.com/Hexalith/Hexalith.Agents/blob/8ebfe96ba6c187c879f2495c4153de878a6fab3c/eng/release-packages.json) | `8ebfe96ba6c187c879f2495c4153de878a6fab3c` | [6 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L48-L55) | Approved |
| [Builds](https://github.com/Hexalith/Hexalith.Builds/tree/e7028e6846c3a0f240668f56c4c0e32b390cea41/src/libraries) | `e7028e6846c3a0f240668f56c4c0e32b390cea41` | [2 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L128-L131) | Approved |
| [ChatBot](https://github.com/Hexalith/Hexalith.ChatBot/tree/e2382900eebcede4232eb69f19809e49cf9862c1/src) | `e2382900eebcede4232eb69f19809e49cf9862c1` | [3 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L168-L172) | Approved |
| [CiCd](https://github.com/Hexalith/Hexalith.CiCd/tree/3dbeee98c2fa4b846906f6ad9d54a60446a03431) | `3dbeee98c2fa4b846906f6ad9d54a60446a03431` | [`[]`](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L207) | Approved |
| [Conversations](https://github.com/Hexalith/Hexalith.Conversations/blob/8978540cfc6d8c561e17ec516a88b0f296bedbfd/tools/release-packages.json) | `8978540cfc6d8c561e17ec516a88b0f296bedbfd` | [5 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L307-L313) | Approved |
| [Docs](../../../../../docs/development.md#review-inventory-and-forecast-capacity) | `161c398d01c3cbea3b2f5c711e91252863edcf4b` | [`[]`](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L352) | Approved |
| [EventStore](https://github.com/Hexalith/Hexalith.EventStore/blob/8fa4c767d4a1324c83df2b5c156c3416a6e16ae1/tools/release-packages.json) | `8fa4c767d4a1324c83df2b5c156c3416a6e16ae1` | [14 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L386-L401) | Approved |
| [Folders](https://github.com/Hexalith/Hexalith.Folders/blob/dd1b228782720975f0b0b45fc4e1f881f24cfc09/tools/release-packages.json) | `dd1b228782720975f0b0b45fc4e1f881f24cfc09` | [6 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L450-L457) | Approved |
| [FrontComposer](https://github.com/Hexalith/Hexalith.FrontComposer/blob/8c32072d1ba8e0138b83b50cf89b361528e1e00f/tools/release-packages.json) | `8c32072d1ba8e0138b83b50cf89b361528e1e00f` | [8 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L498-L507) | Approved |
| [McpCli](https://github.com/Hexalith/Hexalith.McpCli/blob/0cc11b364551255dc4e1ec9847123c53e6cec202/tools/release-packages.json) | `0cc11b364551255dc4e1ec9847123c53e6cec202` | [2 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L552-L555) | Approved |
| [Memories](https://github.com/Hexalith/Hexalith.Memories/blob/9a7ce6e7331649b7e482a2bdb2138e147e344936/tools/release-packages.json) | `9a7ce6e7331649b7e482a2bdb2138e147e344936` | [10 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L592-L603) | Approved |
| [Parties](https://github.com/Hexalith/Hexalith.Parties/blob/5b7f7d3ff70d59226339b887148ec51883ec492f/tools/release-packages.json) | `5b7f7d3ff70d59226339b887148ec51883ec492f` | [11 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L659-L671) | Approved |
| [Platform](https://github.com/Hexalith/Hexalith.Platform/tree/068262f9be09673440c01917004329a2f98aab35) | `068262f9be09673440c01917004329a2f98aab35` | [`[]`](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L716) | Approved |
| [Projects](https://github.com/Hexalith/Hexalith.Projects/blob/e09f22b2e7c7d757d4cc66c3422e4a6b08c22017/tools/release-packages.json) | `e09f22b2e7c7d757d4cc66c3422e4a6b08c22017` | [6 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L789-L796) | Approved |
| [Tenants](https://github.com/Hexalith/Hexalith.Tenants/blob/962198fbf6bc4c87791bc95d7ae71d207955760d/tools/release-packages.json) | `962198fbf6bc4c87791bc95d7ae71d207955760d` | [5 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L837-L843) | Approved |
| [Timesheets](https://github.com/Hexalith/Hexalith.Timesheets/blob/800320014f073f76c8eaf97cb5a0f99be36fc2cf/tools/release-packages.json) | `800320014f073f76c8eaf97cb5a0f99be36fc2cf` | [6 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L883-L890) | Approved |
| [Works](https://github.com/Hexalith/Hexalith.Works/blob/059477054de9b79d010e53be196323cf1a8748d9/tools/release-packages.json) | `059477054de9b79d010e53be196323cf1a8748d9` | [5 IDs](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L930-L936) | Approved |
| [BmadSkills](https://github.com/Hexalith/Hexalith.BmadSkills/tree/c0b2171aa205ba2743413a7e61732a16762d4b8b) | `c0b2171aa205ba2743413a7e61732a16762d4b8b` | [`[]`](https://github.com/Hexalith/Hexalith.Docs/blob/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5/docs/module-registry.json#L95) | Approved earlier |

All proposed sets match the IDs in the previous maintainer commits `828438f1` and `edd0fddf`. All 19 direct pins have changed since then. The source audit checked 19 project READMEs and 84 root fallbacks.

- Commons keeps six project READMEs and six root fallbacks. The Aspire project added a YamlDotNet reference. Both PolymorphicSerializations packages still use the root README. Both pilots received fresh approval.
- The Folders and Parties manifests omit the explicitly packable `Hexalith.Folders.Cli` and `Hexalith.Parties.UI`, respectively. The owner approved both manifest sets and Platform's empty set. Platform's Custody and Identity projects still omit `IsPackable`.
- Builds lists two tools. The source check covers the local projects only. The publication receipt and McpCli publisher decision remain separate.
- Docs changed both workflows and the Copilot entry point since its earlier approval. The new approval covers the reviewed Docs tree above. Package inputs stayed unchanged through recording.

The verifier change landed separately in `c1f40f609c44e48b621c3b532a97358419cf6f54`. The maintainer commit `d5cb58042d4d069fab7a3f362e015cd57479052f` records only the [registry](../../../../../docs/module-registry.json) and ledger changes. Repeat the [source forecast](../../../../../docs/development.md#review-inventory-and-forecast-capacity) after each pin or workflow change.

## Verification & AC Proof

Run these checks from the Docs root with full history.

```sh
run-with-temp python3 scripts/validate_registry.py --check-sources --forecast
run-with-temp python3 -m unittest discover -s scripts/tests
run-with-temp python3 scripts/validate_registry.py --check-sources --check-catalog --forecast
```

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R2 — Source | `scripts/registry_sources.py:323` | Source forecast | All 21 sets match the selected trees. |
| R2 — Approval | `docs/development.md:92` | Compared the registry with all source SHAs | All 20 approved SHAs match. The external approval and every ID set stayed unchanged. |
| R2 — Expiry | `scripts/inventory.py:17` | `test_same_size_changed_set_invalidates_approval_and_past_verification` and source comparison | A replacement ID or changed pin invalidates the approval. No progress carries over. |
| R2 — Exemption | `scripts/inventory.py:45` | `test_empty_legacy_inventory_stays_pending_and_cannot_close_migration` and forecast | The four previously unknown counts became zero on approval. The ledger marks only the five approved empty sets inapplicable. |
| R2 — Receipt | `scripts/verify_published_readmes.py:297` | Publication CLI with each pilot's previous SHA and a separate simulation with synthetic archives | Both old SHAs failed. All 16 simulated receipts matched the current SHA and exact ID set. |
| R2 — Completion | `scripts/validate_registry.py:176` | Combined catalog check | Exit 1 for the pending baseline and the uncommitted renewal. Exit 0 at `d5cb5804`, with zero pending, zero unknown counts and no preview inputs. |
| NFR-5 | `scripts/registry_sources.py:370` | Source audit and rule tests | All references resolve against the single 16-rule table. |
| R2 · Reconciled baseline in the ledger | `_bmad-output/initiative-docs/launch-ledger.md:7` | Full-history baseline and parent comparison | Parent failed first on Agents. Baseline had no previews, 20 pending, 103 IDs across 16 publishers, four unknown counts and 21 open migrations. |
| R2 · One pilot renewed | `scripts/tests/test_verify_published_readmes.py:239` | Disposable Commons-only forecast and receipt test | 19 pending. Commons still needs 12 verifications and PolymorphicSerializations still needs two. |
| R2 · Same count with a replaced ID, changed pin or missing approval | `scripts/tests/test_inventory.py:75` | Inventory tests and pilot CLI with historical SHA | Pending rows stay open with zero credit. |
| R2 · Approved nonempty or empty set | `scripts/tests/test_inventory.py:29` | Compared the maintainer commit with its parent and all reviewed rows | Five exemptions and 103 IDs still to verify. All 21 migrations open. |

The single-pilot forecast and archive checks used simulations. Live releases, gallery rendering, public exposure and Level 1 acceptance remain outside this check.

All 179 tests passed locally and in a depth-one checkout without submodules. The shallow checkout correctly withheld the Docs exemption because it lacked the reviewed ancestor. The full-history audit confirmed all 21 rows. The paired Docs check found no issues. The agent check and pinned Builds checker reported the existing context and license advisories. Git whitespace checks passed.

## Review

Independent medium review covered the change and its callers in two passes. Both findings reproduced. The README tests now cover proposed package shapes independently of live approvals, and the guide distinguishes online previews from offline feeds. In disposable copies, the 44 publication and sample tests passed with a replaced ID, a missing approval and a proposed approval.

The follow-up review confirmed both fixes. A separate two-pass review of the registry and ledger found no issues. Reviewers checked every approved SHA and linked ID range. No findings were rejected.

**Ruling** — Keep alternate registries available for comparison and withhold receipts. Only a committed forecast can establish the reviewed source. A reviewer using an alternate registry must repeat the release check on the canonical inputs.

## Code Review

### 2026-12-25

**Code review complete.** 0 `decision-needed`, 3 `patch`, 0 `defer`, 0 rejected.

- [x] [Review][Patch] Check `previewInputs` before per-repository inventory status in `release_publishers` [scripts/verify_published_readmes.py:303-315]
- [x] [Review][Patch] Decouple `test_module_cli_defaults_to_shared_checkout_and_honors_override` from live `Hexalith.Commons` approval [scripts/tests/test_verify_readme_samples.py:753-766]
- [x] [Review][Patch] Pin `release_publishers` `audit` call arguments and non-empty `problems` failure path in unit tests [scripts/tests/test_verify_published_readmes.py:86-96,239-273]

#### Rejected

None.
