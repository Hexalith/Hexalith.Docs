# 21-Repository Trustworthy Signals and Agent Rules Baseline Audit

Offline baseline audit of root README badge signals, Sonar workflow admission, public vocabulary, quickstart prompts, 3-way agent entry-point parity, and pinned `Hexalith.AI.Tools` documentation rules across all 21 pinned revisions.

## Revision Metadata

| Input | Revision / Identity |
| --- | --- |
| Docs baseline commit | `c31a2a0a20b029eb7ccaefb4fb021051cbdcf872` |
| Pinned `Hexalith.AI.Tools` commit | `7a3614d04561da0da044d9b26eff6011333880e7` |
| Rule catalog (`docs/documentation-standard.md`) | 16 rules |

## Summary Totals

- **Repositories audited:** 21
- **Root README badge images detected:** 36 (42 `D-BADGE` fail findings across 4 repositories)
- **Repositories with admitted Sonar workflow step:** 0 of 21 (FR-40 remains open)
- **Unmapped `domain module` findings on checked pages (`D-IDENTITY` report):** 17
- **Prompt / `Run it` findings (`D-PROMPT` / `D-QUICKSTART`):** 0
- **All 3 agent entry points present:** 18 of 21
- **3-way normalized entry-point parity:** 11 of 21
- **Identical 3-way `bmad:context` blocks (report-only):** 8 of 21 (9 divergent)
- **Matches pinned `Hexalith.AI.Tools` canonical baseline:** 1 of 21
- **Contains AD-12 quickstart exception:** 0 of 21
- **Agent-rules checker findings total:** 136 (127 fail, 9 report)
- **Pinned `Hexalith.AI.Tools` documentation rules file:** `missing` (Gate 7 remains open)

## Signals, Badges, Vocabulary, and Quickstart Prompts (21 Repositories)

| Repository | Pin | Badges | `D-BADGE` fail | Workflow | `sonarKey` | Sonar workflow | `D-IDENTITY` vocab | `D-PROMPT` / `Run it` |
| --- | --- | ---: | ---: | --- | --- | --- | ---: | ---: |
| Hexalith.AI.Tools | `7a3614d04561` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.Agents | `423076ab60bd` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.BmadSkills | `c0b2171aa205` | 0 | 0 | `none` | `none` | no | 0 | 0 |
| Hexalith.Builds | `94e0d13a358b` | 1 | 1 | `builds-ci.yml` | `none` | no | 6 | 0 |
| Hexalith.ChatBot | `a0a1f6d5ce9c` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.CiCd | `e559db1ac9fe` | 0 | 0 | `deliver.yml` | `none` | no | 0 | 0 |
| Hexalith.Commons | `43c6a4dbf274` | 10 | 13 | `ci.yml` | `Hexalith_Hexalith.Commons` | no | 1 | 0 |
| Hexalith.Conversations | `cb6e54665b73` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.Docs | `c31a2a0a20b0` | 0 | 0 | `none` | `none` | no | 0 | 0 |
| Hexalith.EventStore | `a4790079368b` | 5 | 2 | `ci.yml` | `none` | no | 3 | 0 |
| Hexalith.Folders | `6c01fad37003` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.FrontComposer | `bd07c121e3f8` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.McpCli | `881daa6fd9e1` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.Memories | `ec5e505b574b` | 0 | 0 | `ci.yml` | `none` | no | 2 | 0 |
| Hexalith.Parties | `4bc70be73b57` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.Platform | `7f79f5e4fbd1` | 0 | 0 | `tuple-ci.yml` | `none` | no | 3 | 0 |
| Hexalith.PolymorphicSerializations | `d00a0423b021` | 17 | 26 | `ci.yml` | `Hexalith_Hexalith.PolymorphicSerializations` | no | 0 | 0 |
| Hexalith.Projects | `fa955a459197` | 0 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.Tenants | `2869dcfea890` | 3 | 0 | `ci.yml` | `none` | no | 0 | 0 |
| Hexalith.Timesheets | `6109e1619ea0` | 0 | 0 | `ci.yml` | `none` | no | 1 | 0 |
| Hexalith.Works | `a6095e4eb9c4` | 0 | 0 | `ci.yml` | `none` | no | 1 | 0 |

## Agent Entry Points and Markers (21 Repositories)

| Repository | Pin | Files | 3-way parity | `hexalith-cicd` | `bmad:context` | Canonical match | Quickstart exception | Agent findings |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| Hexalith.AI.Tools | `7a3614d04561` | 3/3 | yes | yes | none | yes | no | 2 fail / 1 report |
| Hexalith.Agents | `423076ab60bd` | 3/3 | no | yes | divergent | no | no | 10 fail / 0 report |
| Hexalith.BmadSkills | `c0b2171aa205` | 0/3 | no | no | none | no | no | 3 fail / 0 report |
| Hexalith.Builds | `94e0d13a358b` | 3/3 | no | no | divergent | no | no | 10 fail / 0 report |
| Hexalith.ChatBot | `a0a1f6d5ce9c` | 3/3 | no | no | divergent | no | no | 10 fail / 0 report |
| Hexalith.CiCd | `e559db1ac9fe` | 1/3 | no | no | divergent | no | no | 5 fail / 0 report |
| Hexalith.Commons | `43c6a4dbf274` | 3/3 | yes | yes | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.Conversations | `cb6e54665b73` | 3/3 | yes | yes | none | no | no | 4 fail / 0 report |
| Hexalith.Docs | `c31a2a0a20b0` | 3/3 | yes | no | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.EventStore | `a4790079368b` | 3/3 | yes | yes | none | no | no | 4 fail / 0 report |
| Hexalith.Folders | `6c01fad37003` | 3/3 | yes | yes | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.FrontComposer | `bd07c121e3f8` | 3/3 | yes | yes | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.McpCli | `881daa6fd9e1` | 3/3 | yes | yes | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.Memories | `ec5e505b574b` | 3/3 | yes | yes | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.Parties | `4bc70be73b57` | 3/3 | no | yes | divergent | no | no | 10 fail / 0 report |
| Hexalith.Platform | `7f79f5e4fbd1` | 2/3 | no | no | divergent | no | no | 7 fail / 0 report |
| Hexalith.PolymorphicSerializations | `d00a0423b021` | 3/3 | no | yes | divergent | no | no | 10 fail / 0 report |
| Hexalith.Projects | `fa955a459197` | 3/3 | no | no | divergent | no | no | 10 fail / 0 report |
| Hexalith.Tenants | `2869dcfea890` | 3/3 | no | yes | divergent | no | no | 10 fail / 0 report |
| Hexalith.Timesheets | `6109e1619ea0` | 3/3 | yes | no | identical-3way | no | no | 4 fail / 1 report |
| Hexalith.Works | `a6095e4eb9c4` | 3/3 | yes | yes | identical-3way | no | no | 4 fail / 1 report |

## Pinned `Hexalith.AI.Tools` Documentation Rules Audit

- **Documentation rules file present:** `none`
- **Reachable from `hexalith-llm-instructions.md`:** `no`
- **Line count (`<= 100` required):** `n/a`
- **All cited rule IDs in 16-rule catalog:** `yes`
- **Uses `business module` and `technical module`:** `no`
- **`domain module` mapped to `business module`:** `no`
