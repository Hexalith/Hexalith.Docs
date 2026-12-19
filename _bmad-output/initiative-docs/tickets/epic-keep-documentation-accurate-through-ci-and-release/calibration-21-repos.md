# 21-Repository D-PLANNING Warning Calibration

Offline warning-mode calibration of candidate `D-PLANNING` patterns across all 21 pinned source revisions.

## Revision Metadata

| Input | Revision / Identity |
| --- | --- |
| Docs baseline commit | `1ead0fb2419c6b98399c792302c2112738fdec20` |
| Rule catalog (`docs/documentation-standard.md`, 16 rules) | blob `1c1ac7b03fc0098911a7bc7076c0e8c5358d5094` |
| Calibration script (`scripts/calibrate_planning.py`) | working sha256:`bb23b2d952e1bbab12740a0ebb0ed5ebace8bb1fbb3088929e184759d68954df` (base blob `65074b09e11618f212c89e7820fe9fdfdd506c90`) |
| Paired checker (`scripts/docs_paired_check.py`) | working sha256:`1c3d3ed474ca04f01c3a914cb5e31a38b40abd9ec31da46a521c6790c57a139b` (base blob `bf32d7154c1d32e39ae51bfdb078b578b588582c`) |
| Pinned Builds repository | `94e0d13a358b8e945fd20245eb46043a36fbde36` |
| Pinned Builds checker (`Github/lib/docs_check.py`) | blob `70d458dac161cb0626c10030510690c5eebd9f85` |

## Candidate Patterns

| Pattern ID | Regular Expression |
| --- | --- |
| `bmad-output` | `_bmad-output` |
| `epic-id` | `\bEpic\s+\d+\b` |
| `story-id` | `\bStory\s+\d+(?:\.\d+)*\b` |
| `req-id` | `\b(?:N?FR\|UJ\|SM)-\d+\b` |
| `action-run` | `actions/runs/\d+` |
| `sha-40` | `(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])` |

## Summary Totals

- **Repositories scanned:** 21 (5 clean with checked pages, 1 without checked pages)
- **Checked pages scanned:** 111
- **Total findings:** 812
- **Dispositions:** `true-positive`: 811, `false-positive`: 0, `pinned-sha`: 1

| Pattern ID | Findings |
| --- | ---: |
| `bmad-output` | 168 |
| `epic-id` | 63 |
| `story-id` | 277 |
| `req-id` | 27 |
| `action-run` | 75 |
| `sha-40` | 202 |

## 21-Repository Coverage and Dispositions

| Repository | Source SHA | Checked pages | Findings | true-positive | false-positive | pinned-sha | Coverage note |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Hexalith.AI.Tools | `7a3614d04561da0da044d9b26eff6011333880e7` | 1 | 0 | 0 | 0 | 0 | 1 checked page(s) |
| Hexalith.Agents | `423076ab60bd143cff32272e155f016274e75b1c` | 1 | 0 | 0 | 0 | 0 | 1 checked page(s) |
| Hexalith.BmadSkills | `c0b2171aa205ba2743413a7e61732a16762d4b8b` | 0 | 0 | 0 | 0 | 0 | No root README.md or linked docs pages at pinned revision |
| Hexalith.Builds | `94e0d13a358b8e945fd20245eb46043a36fbde36` | 2 | 32 | 32 | 0 | 0 | 2 checked page(s) |
| Hexalith.ChatBot | `a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1` | 2 | 54 | 54 | 0 | 0 | 2 checked page(s) |
| Hexalith.CiCd | `e559db1ac9fe8cc275b3c85261497257fd8ac8e4` | 3 | 6 | 6 | 0 | 0 | 3 checked page(s) |
| Hexalith.Commons | `43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716` | 7 | 0 | 0 | 0 | 0 | 7 checked page(s) |
| Hexalith.Conversations | `cb6e54665b737b36cc07a91fda9cdadc1dfa135e` | 6 | 39 | 39 | 0 | 0 | 6 checked page(s) |
| Hexalith.Docs | `1ead0fb2419c6b98399c792302c2112738fdec20` | 4 | 0 | 0 | 0 | 0 | 4 checked page(s) |
| Hexalith.EventStore | `a4790079368b969986f846cf5bb7742aa775b676` | 15 | 24 | 24 | 0 | 0 | 15 checked page(s) |
| Hexalith.Folders | `6c01fad3700336f55f53cb979e557488dc4a2079` | 1 | 4 | 4 | 0 | 0 | 1 checked page(s) |
| Hexalith.FrontComposer | `bd07c121e3f8e97a8a600ddbd600132ed340a5a2` | 6 | 8 | 8 | 0 | 0 | 6 checked page(s) |
| Hexalith.McpCli | `881daa6fd9e1a5262f64569c3cf18f0b8aa475bd` | 6 | 142 | 142 | 0 | 0 | 6 checked page(s) |
| Hexalith.Memories | `ec5e505b574b55356d3a66bf34e29c38ab5a8ee9` | 21 | 146 | 146 | 0 | 0 | 21 checked page(s) |
| Hexalith.Parties | `4bc70be73b57ff629cdcb706697cf618de2bfba5` | 8 | 13 | 13 | 0 | 0 | 8 checked page(s) |
| Hexalith.Platform | `7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8` | 13 | 296 | 296 | 0 | 0 | 13 checked page(s) |
| Hexalith.PolymorphicSerializations | `d00a0423b021ad2999b6c91276d1e3cc4ec37230` | 1 | 0 | 0 | 0 | 0 | 1 checked page(s) |
| Hexalith.Projects | `fa955a4591973150a86a8727ed65249548a4a2cb` | 1 | 4 | 4 | 0 | 0 | 1 checked page(s) |
| Hexalith.Tenants | `2869dcfea89010304ff77849d8c0820fed9d552e` | 8 | 7 | 7 | 0 | 0 | 8 checked page(s) |
| Hexalith.Timesheets | `6109e1619ea0dde2af65853b4ed5c95da8299713` | 3 | 26 | 26 | 0 | 0 | 3 checked page(s) |
| Hexalith.Works | `a6095e4eb9c459729a55b3a1724bddd18c4f3481` | 2 | 11 | 10 | 0 | 1 | 2 checked page(s) |

## Findings by Repository

### Hexalith.Builds (`94e0d13a358b`)

Checked pages (2): `README.md`, `docs/cicd-3-6-builds-shared-release-results.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 589 | `sha-40` | `21ce044ab465ccb2adab58b3d66e394ffbecf3c2` | `true-positive` |
| `README.md` | 714 | `epic-id` | `Epic 3` | `true-positive` |
| `README.md` | 830 | `story-id` | `Story 2.8` | `true-positive` |
| `README.md` | 856 | `sha-40` | `aa16227bd07f0564a3026d619a5abd973e02656f` | `true-positive` |
| `README.md` | 1026 | `story-id` | `Story 3.9` | `true-positive` |
| `README.md` | 1112 | `req-id` | `SM-2` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 3 | `story-id` | `Story 3` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 5 | `sha-40` | `aca0183fdeb4a7fcd02546ff8f082acbf73a0585` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 6 | `sha-40` | `142690a268cec17275cccadc1132bb1f77eff7cd` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 72 | `sha-40` | `aca0183fdeb4a7fcd02546ff8f082acbf73a0585` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 73 | `sha-40` | `6ad5854aa14a9950e1fbfc32d7e27953a1c4b82b` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 78 | `sha-40` | `d8b2be323528e624316d4049b7c86d03ba0f74e0` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 90 | `sha-40` | `d8b2be323528e624316d4049b7c86d03ba0f74e0` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 91 | `sha-40` | `6ad5854aa14a9950e1fbfc32d7e27953a1c4b82b` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 108 | `sha-40` | `c48c20d0fb2e39ef53888e5061ee27c7b8410344` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 111 | `sha-40` | `42cfc1413927b5c55d27835a40bc07c9079f50d9` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 118 | `sha-40` | `42cfc1413927b5c55d27835a40bc07c9079f50d9` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 121 | `sha-40` | `cac8bf5ca50741f9ece4f75d9633292c78f58d6c` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 122 | `sha-40` | `c48c20d0fb2e39ef53888e5061ee27c7b8410344` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 125 | `sha-40` | `25a6b5a613aca2ee37ebec582f69ad01a3b99e36` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 126 | `sha-40` | `1ecbcd6c6f61629086d019c37557d10d4247b0c3` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 136 | `action-run` | `actions/runs/43174705780` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 137 | `sha-40` | `d8b2be323528e624316d4049b7c86d03ba0f74e0` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 165 | `sha-40` | `14bb22d9fb2124405ce23c22bd0d38ad55be7836` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 166 | `action-run` | `actions/runs/43188274154` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 199 | `sha-40` | `9f5d751f7ab0b7a621dcd18b589bf061fabac6ec` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 200 | `action-run` | `actions/runs/43196500590` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 214 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 235 | `sha-40` | `75e1d4a3809b30684e67c7e9b2c8043720b49c53` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 237 | `action-run` | `actions/runs/43010609603` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 246 | `sha-40` | `75e1d4a3809b30684e67c7e9b2c8043720b49c53` | `true-positive` |
| `docs/cicd-3-6-builds-shared-release-results.md` | 247 | `sha-40` | `a8a87160f2708322d5520742b9a0c3f93d23db78` | `true-positive` |

### Hexalith.ChatBot (`a0a1f6d5ce9c`)

Checked pages (2): `README.md`, `docs/adrs/live-recovery-validation-drivers.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 3 | `epic-id` | `Epic 1` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 2` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 3` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 4` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 5` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 6` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 7` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 8` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 9` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 10` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 11` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 12` | `true-positive` |
| `README.md` | 3 | `epic-id` | `Epic 13` | `true-positive` |
| `README.md` | 71 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 102 | `epic-id` | `Epic 2` | `true-positive` |
| `README.md` | 104 | `epic-id` | `Epic 3` | `true-positive` |
| `README.md` | 106 | `epic-id` | `Epic 4` | `true-positive` |
| `README.md` | 108 | `epic-id` | `Epic 5` | `true-positive` |
| `README.md` | 110 | `epic-id` | `Epic 5` | `true-positive` |
| `README.md` | 112 | `epic-id` | `Epic 6` | `true-positive` |
| `README.md` | 114 | `epic-id` | `Epic 7` | `true-positive` |
| `README.md` | 114 | `epic-id` | `Epic 7` | `true-positive` |
| `README.md` | 114 | `epic-id` | `Epic 7` | `true-positive` |
| `README.md` | 116 | `epic-id` | `Epic 7` | `true-positive` |
| `README.md` | 116 | `epic-id` | `Epic 8` | `true-positive` |
| `README.md` | 118 | `epic-id` | `Epic 8` | `true-positive` |
| `README.md` | 120 | `epic-id` | `Epic 9` | `true-positive` |
| `README.md` | 120 | `epic-id` | `Epic 8` | `true-positive` |
| `README.md` | 120 | `epic-id` | `Epic 9` | `true-positive` |
| `README.md` | 120 | `epic-id` | `Epic 9` | `true-positive` |
| `README.md` | 120 | `story-id` | `Story 9.2` | `true-positive` |
| `README.md` | 120 | `story-id` | `Story 9.3` | `true-positive` |
| `README.md` | 122 | `epic-id` | `Epic 10` | `true-positive` |
| `README.md` | 122 | `epic-id` | `Epic 4` | `true-positive` |
| `README.md` | 122 | `epic-id` | `Epic 10` | `true-positive` |
| `README.md` | 122 | `epic-id` | `Epic 12` | `true-positive` |
| `README.md` | 122 | `epic-id` | `Epic 13` | `true-positive` |
| `README.md` | 122 | `story-id` | `Story 13.9` | `true-positive` |
| `README.md` | 122 | `story-id` | `Story 12.9` | `true-positive` |
| `README.md` | 126 | `story-id` | `Story 12.15` | `true-positive` |
| `README.md` | 217 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 217 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 218 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 218 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 5 | `story-id` | `Story 12.15` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 7 | `story-id` | `Story 12.15` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 11 | `story-id` | `Story 12.15` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 17 | `story-id` | `Story 12.15` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 173 | `story-id` | `Story 12.15` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 192 | `story-id` | `Story 12.15` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 195 | `action-run` | `actions/runs/33066358280` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 319 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 320 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/adrs/live-recovery-validation-drivers.md` | 321 | `bmad-output` | `_bmad-output` | `true-positive` |

### Hexalith.CiCd (`e559db1ac9fe`)

Checked pages (3): `README.md`, `docs/duplicate-scan.md`, `docs/nightly.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 79 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 80 | `sha-40` | `307405aba85e587982b69d6ce5847ab2c06000a3` | `true-positive` |
| `docs/duplicate-scan.md` | 891 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/duplicate-scan.md` | 921 | `sha-40` | `2c2e9b58990638ededf22e8e67ff5c12de75b434` | `true-positive` |
| `docs/duplicate-scan.md` | 922 | `sha-40` | `d89f234c4f020373aaabe0e3699ecdb5097b1079` | `true-positive` |
| `docs/duplicate-scan.md` | 951 | `story-id` | `Story 18` | `true-positive` |

### Hexalith.Conversations (`cb6e54665b73`)

Checked pages (6): `README.md`, `docs/integration-guide.md`, `docs/minimal-module-file-layout-disclosure.md`, `docs/release-evidence/contract-compatibility-policy.md`, `docs/runbooks/current-change-validation.md`, `src/Hexalith.Conversations.Contracts/README.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 128 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 129 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 135 | `epic-id` | `Epic 11` | `true-positive` |
| `README.md` | 136 | `req-id` | `SM-2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 3 | `epic-id` | `Epic 11` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 4 | `story-id` | `Story 11.2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 5 | `req-id` | `SM-2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 11 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 11 | `story-id` | `Story 11.2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 14 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 14 | `story-id` | `Story 11.3` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 32 | `req-id` | `SM-2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 63 | `req-id` | `SM-2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 63 | `req-id` | `SM-1` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 72 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 72 | `story-id` | `Story 11.2` | `true-positive` |
| `docs/minimal-module-file-layout-disclosure.md` | 87 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release-evidence/contract-compatibility-policy.md` | 24 | `story-id` | `Story 9.5` | `true-positive` |
| `docs/release-evidence/contract-compatibility-policy.md` | 54 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/release-evidence/contract-compatibility-policy.md` | 83 | `epic-id` | `Epic 5` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 170 | `sha-40` | `18fc9c90403b457ef81fedbd3c069577f8041e09` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 171 | `sha-40` | `ebf0f5f0ac9e1a61b7fed199ab66065c3596c17a` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 207 | `story-id` | `Story 5.4` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 208 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 215 | `sha-40` | `0bb017e641eb7bd03864466526c4918f9c55ef70` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 224 | `sha-40` | `6400c09d0ab8352d2ed9dd0221ffe6f4f96b91c4` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 226 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 236 | `epic-id` | `Epic 16` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 241 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 241 | `epic-id` | `Epic 16` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 256 | `sha-40` | `f6f8c4fea84c728568bfae4c4a5a58262a01c49d` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 257 | `sha-40` | `680d31f6f577e77d0e2eb55af5eb7c9fb8e3d871` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 259 | `sha-40` | `a283481c69393dcba911db6a0edcb152167238cc` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 281 | `story-id` | `Story 10.3` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 282 | `story-id` | `Story 10.3` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 283 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 284 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/runbooks/current-change-validation.md` | 292 | `story-id` | `Story 7.3` | `true-positive` |
| `src/Hexalith.Conversations.Contracts/README.md` | 124 | `story-id` | `Story 4.4` | `true-positive` |

### Hexalith.EventStore (`a4790079368b`)

Checked pages (15): `README.md`, `docs/community/awesome-event-sourcing.md`, `docs/community/roadmap.md`, `docs/concepts/architecture-overview.md`, `docs/concepts/choose-the-right-tool.md`, `docs/concepts/event-versioning.md`, `docs/getting-started/prerequisites.md`, `docs/getting-started/quickstart.md`, `docs/guides/dapr-faq.md`, `docs/guides/upgrade-path.md`, `docs/index.md`, `docs/reference/aot-and-trimming-posture.md`, `docs/reference/command-api.md`, `docs/reference/nuget-packages.md`, `docs/reference/query-api.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 164 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 164 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 165 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 165 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/community/roadmap.md` | 13 | `epic-id` | `Epic 13` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 83 | `story-id` | `Story 2.13` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 133 | `story-id` | `Story 4.5` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 180 | `story-id` | `Story 4.5` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 203 | `story-id` | `Story 2.13` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 203 | `story-id` | `Story 8.6` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 203 | `story-id` | `Story 3.17` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 282 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 282 | `story-id` | `Story 4.15` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 282 | `story-id` | `Story 4.15` | `true-positive` |
| `docs/concepts/architecture-overview.md` | 282 | `sha-40` | `5e8f175b2ced4715f7c6f765386812cc1001dbb4` | `true-positive` |
| `docs/reference/aot-and-trimming-posture.md` | 37 | `story-id` | `Story 6.7` | `true-positive` |
| `docs/reference/command-api.md` | 365 | `story-id` | `Story 3.18` | `true-positive` |
| `docs/reference/command-api.md` | 664 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/reference/command-api.md` | 664 | `story-id` | `Story 4.15` | `true-positive` |
| `docs/reference/command-api.md` | 664 | `story-id` | `Story 4.15` | `true-positive` |
| `docs/reference/command-api.md` | 664 | `sha-40` | `5e8f175b2ced4715f7c6f765386812cc1001dbb4` | `true-positive` |
| `docs/reference/query-api.md` | 295 | `story-id` | `Story 22.4` | `true-positive` |
| `docs/reference/query-api.md` | 295 | `story-id` | `Story 22.3` | `true-positive` |
| `docs/reference/query-api.md` | 307 | `story-id` | `Story 22.3` | `true-positive` |

### Hexalith.Folders (`6c01fad37003`)

Checked pages (1): `README.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 64 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 64 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 65 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 65 | `bmad-output` | `_bmad-output` | `true-positive` |

### Hexalith.FrontComposer (`bd07c121e3f8`)

Checked pages (6): `README.md`, `docs/how-to/adopter-bootstrap-proof.md`, `docs/index.md`, `docs/tutorials/getting-started.md`, `src/Hexalith.FrontComposer.Cli/README.md`, `src/Hexalith.FrontComposer.Testing/README.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 14 | `sha-40` | `b08612337b791fef0d819094d6c345c3d8ab4562` | `true-positive` |
| `README.md` | 15 | `sha-40` | `aa8578318971da04ce7d7bd07928d08c6b95bc1a` | `true-positive` |
| `README.md` | 30 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 30 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 31 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 31 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/how-to/adopter-bootstrap-proof.md` | 15 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/how-to/adopter-bootstrap-proof.md` | 15 | `req-id` | `SM-1` | `true-positive` |

### Hexalith.McpCli (`881daa6fd9e1`)

Checked pages (6): `README.md`, `docs/release/bootstrap-history.md`, `docs/release/canonical-scope-upgrade.md`, `docs/release/migration-status.md`, `docs/release/operator-setup-checklist.md`, `docs/release/operator-setup-history.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 48 | `sha-40` | `01e64857ab73bde74be137c675a8376c4da8cbee` | `true-positive` |
| `README.md` | 87 | `story-id` | `Story 5.11` | `true-positive` |
| `README.md` | 87 | `story-id` | `Story 5.10` | `true-positive` |
| `README.md` | 87 | `sha-40` | `01e64857ab73bde74be137c675a8376c4da8cbee` | `true-positive` |
| `README.md` | 89 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 89 | `story-id` | `Story 5.11` | `true-positive` |
| `README.md` | 95 | `req-id` | `FR-22` | `true-positive` |
| `README.md` | 198 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `README.md` | 565 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 565 | `story-id` | `Story 4.11` | `true-positive` |
| `README.md` | 569 | `story-id` | `Story 5.21` | `true-positive` |
| `README.md` | 569 | `sha-40` | `e2490842fffba312e1d6caf13cc883ce4e828bde` | `true-positive` |
| `README.md` | 571 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 739 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 749 | `req-id` | `FR-20` | `true-positive` |
| `docs/release/bootstrap-history.md` | 9 | `sha-40` | `d9f822d64f7afa9bd51ca1698f5051147b86b554` | `true-positive` |
| `docs/release/bootstrap-history.md` | 10 | `sha-40` | `8d4a8c07636c1ad065dfc8dc28dbfc956d5deb82` | `true-positive` |
| `docs/release/bootstrap-history.md` | 11 | `sha-40` | `06cfdf25a352034b36041e9ed44da514b167ca5a` | `true-positive` |
| `docs/release/bootstrap-history.md` | 13 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/bootstrap-history.md` | 13 | `sha-40` | `9b44fe2026efa4b9234dd6a5c53e068b752a1837` | `true-positive` |
| `docs/release/bootstrap-history.md` | 21 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/bootstrap-history.md` | 23 | `action-run` | `actions/runs/40576687691` | `true-positive` |
| `docs/release/bootstrap-history.md` | 24 | `action-run` | `actions/runs/41510077761` | `true-positive` |
| `docs/release/bootstrap-history.md` | 26 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/bootstrap-history.md` | 26 | `epic-id` | `Epic 4` | `true-positive` |
| `docs/release/bootstrap-history.md` | 30 | `req-id` | `FR-22` | `true-positive` |
| `docs/release/bootstrap-history.md` | 36 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/bootstrap-history.md` | 36 | `action-run` | `actions/runs/42230625514` | `true-positive` |
| `docs/release/bootstrap-history.md` | 36 | `sha-40` | `078fd22bbbe591d6b912fa6e33967b174b61379a` | `true-positive` |
| `docs/release/migration-status.md` | 12 | `sha-40` | `c6a40c10fd6db19cfce4cb0592f3b82bbb853729` | `true-positive` |
| `docs/release/migration-status.md` | 15 | `story-id` | `Story 5.10` | `true-positive` |
| `docs/release/migration-status.md` | 16 | `sha-40` | `2e591bddc6c951ee8a2018c2bac05755f2f5af00` | `true-positive` |
| `docs/release/migration-status.md` | 17 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/migration-status.md` | 17 | `sha-40` | `c6a40c10fd6db19cfce4cb0592f3b82bbb853729` | `true-positive` |
| `docs/release/migration-status.md` | 18 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/migration-status.md` | 18 | `sha-40` | `efc7f815937bbe116d410b59ecf15b4b4fb951cc` | `true-positive` |
| `docs/release/migration-status.md` | 29 | `story-id` | `Story 5.21` | `true-positive` |
| `docs/release/migration-status.md` | 29 | `sha-40` | `e2490842fffba312e1d6caf13cc883ce4e828bde` | `true-positive` |
| `docs/release/migration-status.md` | 37 | `req-id` | `SM-3` | `true-positive` |
| `docs/release/migration-status.md` | 41 | `epic-id` | `Epic 3` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 14 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 16 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 46 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 50 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 98 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 98 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 98 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 102 | `req-id` | `FR-22` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 102 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 109 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 115 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 115 | `sha-40` | `8e20524574901d71ad5f4876804c64c3c6c87b88` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 115 | `sha-40` | `d4415715b2517927655c538e6d41e05d71d4207e` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 117 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 117 | `sha-40` | `7e9ea7705dd07583dc29ffc4613e29efa8a3cffb` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 119 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 119 | `sha-40` | `624de50385ac3d9aab15f25d056f1f24ae651645` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 121 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 121 | `action-run` | `actions/runs/41307182275` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 121 | `sha-40` | `17eb4fbbc151ca4b99dfa452e9f65655db2b402f` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 123 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 123 | `action-run` | `actions/runs/41510077761` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 125 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 125 | `sha-40` | `7a4e4dcbd3ebb3cfc90b11fa3dcea1233283b397` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 127 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 127 | `sha-40` | `50e94096d0a0f74fc15e164d6013819655829d0c` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 129 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 129 | `sha-40` | `50e94096d0a0f74fc15e164d6013819655829d0c` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 131 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 131 | `sha-40` | `2322e2736024ef5f3aeb807d820e84b2a8f7acab` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 131 | `sha-40` | `4ae27c89226737e2d26925a23298ee619eb4efb9` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 131 | `sha-40` | `725754075e1d6369430a3adf94d46fb71e6eaf9e` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 133 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 133 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 133 | `action-run` | `actions/runs/41874049213` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 133 | `sha-40` | `c2ae2797259b76cb6ed744b017e502bec267bc5f` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 133 | `sha-40` | `06a51f55bfe2e03a06e1121d94a41e98f1e3e251` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 133 | `sha-40` | `4ae27c89226737e2d26925a23298ee619eb4efb9` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 135 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 135 | `sha-40` | `06a51f55bfe2e03a06e1121d94a41e98f1e3e251` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 137 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 137 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 137 | `sha-40` | `f24266b628a2abcfbdc9f0d064e0e4c324d8e7c8` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 137 | `sha-40` | `143cec60a3f5bb1831fa57f35c510880ceb788d8` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 137 | `sha-40` | `bb2783120c0eed620e3d4f52a2ebaf6aa510126f` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 139 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 139 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 139 | `sha-40` | `8e20524574901d71ad5f4876804c64c3c6c87b88` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 139 | `sha-40` | `b34fa6a6e39b942858c3756d2b09d68b00e0d292` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 141 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 146 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 154 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 154 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 158 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 160 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 160 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 162 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 166 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 166 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 166 | `story-id` | `Story 4.18` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 195 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-checklist.md` | 208 | `story-id` | `Story 4.18` | `true-positive` |
| `docs/release/operator-setup-history.md` | 3 | `story-id` | `Story 4.18` | `true-positive` |
| `docs/release/operator-setup-history.md` | 3 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/release/operator-setup-history.md` | 5 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 5 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-history.md` | 5 | `sha-40` | `32fb5dbf75216adaf21551bcfa36439741c41e01` | `true-positive` |
| `docs/release/operator-setup-history.md` | 15 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 15 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 15 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-history.md` | 15 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-history.md` | 18 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-history.md` | 20 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 20 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/release/operator-setup-history.md` | 22 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-history.md` | 22 | `sha-40` | `32fb5dbf75216adaf21551bcfa36439741c41e01` | `true-positive` |
| `docs/release/operator-setup-history.md` | 26 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 27 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 28 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 29 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 29 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 29 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 30 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 30 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 30 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 30 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 31 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 31 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 31 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 31 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 32 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 36 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 38 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 38 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 40 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 40 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 40 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 40 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 42 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 97 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/release/operator-setup-history.md` | 97 | `story-id` | `Story 4.17` | `true-positive` |
| `docs/release/operator-setup-history.md` | 99 | `story-id` | `Story 4.17` | `true-positive` |

### Hexalith.Memories (`ec5e505b574b`)

Checked pages (21): `README.md`, `docs/dev/cli-config.md`, `docs/dev/cli-output-formats.md`, `docs/dev/eventstore-integration.md`, `docs/dev/quickstart-walkthrough-log.md`, `docs/dev/quickstart.md`, `docs/dev/telemetry.md`, `docs/operations/deployment-configuration.md`, `docs/operations/failure-recovery.md`, `docs/operations/pipeline-persistence.md`, `docs/operations/rate-limiting.md`, `src/Hexalith.Memories.Aspire/README.md`, `src/Hexalith.Memories.Cli/README.md`, `src/Hexalith.Memories.Client.Rest/README.md`, `src/Hexalith.Memories.Contracts/README.md`, `src/Hexalith.Memories.EventStore/README.md`, `src/Hexalith.Memories.EventStoreExtensions/README.md`, `src/Hexalith.Memories.Mcp/README.md`, `src/Hexalith.Memories.Redis/README.md`, `src/Hexalith.Memories.ServiceDefaults/README.md`, `src/Hexalith.Memories.Telemetry/README.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 117 | `story-id` | `Story 7.2` | `true-positive` |
| `README.md` | 117 | `story-id` | `Story 7.3` | `true-positive` |
| `README.md` | 117 | `story-id` | `Story 7.4` | `true-positive` |
| `README.md` | 117 | `story-id` | `Story 7.5` | `true-positive` |
| `README.md` | 136 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 136 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 137 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 137 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 138 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 138 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 138 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 142 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/cli-config.md` | 1 | `story-id` | `Story 7.1` | `true-positive` |
| `docs/dev/cli-config.md` | 4 | `story-id` | `Story 7.1` | `true-positive` |
| `docs/dev/cli-config.md` | 5 | `story-id` | `Story 7.4` | `true-positive` |
| `docs/dev/cli-config.md` | 5 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/cli-config.md` | 61 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/cli-config.md` | 78 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/cli-config.md` | 173 | `story-id` | `Story 7.3` | `true-positive` |
| `docs/dev/cli-config.md` | 178 | `story-id` | `Story 7.2` | `true-positive` |
| `docs/dev/cli-config.md` | 180 | `story-id` | `Story 9.3` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 1 | `story-id` | `Story 7.2` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 5 | `story-id` | `Story 7.1` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 14 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 29 | `story-id` | `Story 7.2` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 36 | `story-id` | `Story 7.3` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 36 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 57 | `story-id` | `Story 7.1` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 87 | `story-id` | `Story 7.1` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 228 | `story-id` | `Story 2.7` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 248 | `story-id` | `Story 7.3` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 299 | `story-id` | `Story 7.4` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 333 | `story-id` | `Story 7.2` | `true-positive` |
| `docs/dev/cli-output-formats.md` | 349 | `story-id` | `Story 7.3` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 1 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 6 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 31 | `story-id` | `Story 28.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 74 | `story-id` | `Story 18.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 332 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 336 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 336 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 401 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 402 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 404 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 415 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 421 | `story-id` | `Story 21.3` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 479 | `story-id` | `Story 24.5` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 557 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 584 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 586 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 587 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 589 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 596 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 597 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 656 | `story-id` | `Story 22.7` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 669 | `story-id` | `Story 3.6` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 703 | `story-id` | `Story 9.3` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 705 | `story-id` | `Story 9.3` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 862 | `story-id` | `Story 16.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 955 | `story-id` | `Story 9.3` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 955 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 988 | `story-id` | `Story 20.1` | `true-positive` |
| `docs/dev/eventstore-integration.md` | 988 | `story-id` | `Story 20.2` | `true-positive` |
| `docs/dev/quickstart-walkthrough-log.md` | 11 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/dev/quickstart-walkthrough-log.md` | 20 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/dev/quickstart-walkthrough-log.md` | 20 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/dev/quickstart.md` | 182 | `story-id` | `Story 7.4` | `true-positive` |
| `docs/dev/quickstart.md` | 182 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/quickstart.md` | 186 | `story-id` | `Story 35.7` | `true-positive` |
| `docs/dev/telemetry.md` | 3 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/telemetry.md` | 3 | `story-id` | `Story 27.2` | `true-positive` |
| `docs/dev/telemetry.md` | 27 | `story-id` | `Story 27.2` | `true-positive` |
| `docs/dev/telemetry.md` | 31 | `story-id` | `Story 27.4` | `true-positive` |
| `docs/dev/telemetry.md` | 188 | `story-id` | `Story 27.2` | `true-positive` |
| `docs/dev/telemetry.md` | 213 | `story-id` | `Story 27.3` | `true-positive` |
| `docs/dev/telemetry.md` | 231 | `epic-id` | `Epic 20` | `true-positive` |
| `docs/dev/telemetry.md` | 244 | `story-id` | `Story 27.2` | `true-positive` |
| `docs/dev/telemetry.md` | 425 | `story-id` | `Story 24.1` | `true-positive` |
| `docs/dev/telemetry.md` | 435 | `epic-id` | `Epic 10` | `true-positive` |
| `docs/dev/telemetry.md` | 437 | `epic-id` | `Epic 10` | `true-positive` |
| `docs/dev/telemetry.md` | 441 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 443 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 443 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/dev/telemetry.md` | 452 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 484 | `story-id` | `Story 8.5` | `true-positive` |
| `docs/dev/telemetry.md` | 492 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 493 | `story-id` | `Story 8.5` | `true-positive` |
| `docs/dev/telemetry.md` | 501 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 502 | `epic-id` | `Epic 10` | `true-positive` |
| `docs/dev/telemetry.md` | 535 | `story-id` | `Story 8.5` | `true-positive` |
| `docs/dev/telemetry.md` | 581 | `story-id` | `Story 8.5` | `true-positive` |
| `docs/dev/telemetry.md` | 613 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 625 | `epic-id` | `Epic 11` | `true-positive` |
| `docs/dev/telemetry.md` | 625 | `epic-id` | `Epic 11` | `true-positive` |
| `docs/dev/telemetry.md` | 626 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 627 | `epic-id` | `Epic 11` | `true-positive` |
| `docs/dev/telemetry.md` | 629 | `epic-id` | `Epic 11` | `true-positive` |
| `docs/dev/telemetry.md` | 632 | `epic-id` | `Epic 11` | `true-positive` |
| `docs/dev/telemetry.md` | 651 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 690 | `story-id` | `Story 8.5` | `true-positive` |
| `docs/dev/telemetry.md` | 697 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 712 | `story-id` | `Story 8.5` | `true-positive` |
| `docs/dev/telemetry.md` | 713 | `story-id` | `Story 8.4` | `true-positive` |
| `docs/dev/telemetry.md` | 863 | `story-id` | `Story 8.1` | `true-positive` |
| `docs/dev/telemetry.md` | 867 | `story-id` | `Story 8.2` | `true-positive` |
| `docs/dev/telemetry.md` | 871 | `story-id` | `Story 8.3` | `true-positive` |
| `docs/dev/telemetry.md` | 876 | `story-id` | `Story 9.3` | `true-positive` |
| `docs/dev/telemetry.md` | 885 | `story-id` | `Story 16.1` | `true-positive` |
| `docs/dev/telemetry.md` | 888 | `story-id` | `Story 16.1` | `true-positive` |
| `docs/dev/telemetry.md` | 900 | `story-id` | `Story 7.5` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 7 | `story-id` | `Story 18.2` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 7 | `story-id` | `Story 26.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 11 | `story-id` | `Story 26.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 123 | `story-id` | `Story 26.2` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 143 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 150 | `story-id` | `Story 26.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 151 | `story-id` | `Story 26.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 157 | `story-id` | `Story 26.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 185 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 196 | `story-id` | `Story 18.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 218 | `story-id` | `Story 26.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 234 | `story-id` | `Story 18.2` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 237 | `story-id` | `Story 18.1` | `true-positive` |
| `docs/operations/deployment-configuration.md` | 242 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/operations/failure-recovery.md` | 3 | `story-id` | `Story 6.3` | `true-positive` |
| `docs/operations/failure-recovery.md` | 4 | `epic-id` | `Epic 23` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 1 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 3 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 36 | `story-id` | `Story 6.3` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 52 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 74 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 97 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/operations/pipeline-persistence.md` | 111 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/operations/rate-limiting.md` | 3 | `story-id` | `Story 34.28` | `true-positive` |
| `docs/operations/rate-limiting.md` | 123 | `epic-id` | `Epic 35` | `true-positive` |
| `docs/operations/rate-limiting.md` | 131 | `epic-id` | `Epic 35` | `true-positive` |
| `docs/operations/rate-limiting.md` | 133 | `story-id` | `Story 20.5` | `true-positive` |
| `docs/operations/rate-limiting.md` | 156 | `story-id` | `Story 1.7` | `true-positive` |
| `docs/operations/rate-limiting.md` | 247 | `story-id` | `Story 6.2` | `true-positive` |
| `docs/operations/rate-limiting.md` | 278 | `story-id` | `Story 6.2` | `true-positive` |
| `docs/operations/rate-limiting.md` | 293 | `story-id` | `Story 6.2` | `true-positive` |
| `docs/operations/rate-limiting.md` | 304 | `epic-id` | `Epic 8` | `true-positive` |
| `docs/operations/rate-limiting.md` | 305 | `story-id` | `Story 20.5` | `true-positive` |
| `docs/operations/rate-limiting.md` | 316 | `story-id` | `Story 20.5` | `true-positive` |
| `src/Hexalith.Memories.Aspire/README.md` | 3 | `story-id` | `Story 27.2` | `true-positive` |
| `src/Hexalith.Memories.Aspire/README.md` | 3 | `story-id` | `Story 27.3` | `true-positive` |

### Hexalith.Parties (`4bc70be73b57`)

Checked pages (8): `README.md`, `docs/accessibility.md`, `docs/ci.md`, `docs/deployment-guide.md`, `docs/event-publishing.md`, `docs/frontend/party-picker.md`, `docs/getting-started.md`, `docs/tenant-access-projection.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 114 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 168 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 168 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 168 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 168 | `story-id` | `Story 5.4` | `true-positive` |
| `README.md` | 168 | `sha-40` | `c70ca9784da393cb1929741c6a6c9564717eace5` | `true-positive` |
| `README.md` | 168 | `sha-40` | `c70ca9784da393cb1929741c6a6c9564717eace5` | `true-positive` |
| `README.md` | 244 | `story-id` | `Story 4.10` | `true-positive` |
| `docs/accessibility.md` | 9 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/accessibility.md` | 9 | `story-id` | `Story 8.9` | `true-positive` |
| `docs/frontend/party-picker.md` | 75 | `story-id` | `Story 12.5` | `true-positive` |
| `docs/getting-started.md` | 24 | `sha-40` | `4335a9671d11b25daa3cb64bb803e6483c3e0b64` | `true-positive` |
| `docs/tenant-access-projection.md` | 9 | `story-id` | `Story 11` | `true-positive` |

### Hexalith.Platform (`7f79f5e4fbd1`)

Checked pages (13): `README.md`, `docs/contracts/candidate-and-attachment-policy-v1.md`, `docs/contracts/image-and-dependency-vulnerability-policy-v1.md`, `docs/contracts/shared-infrastructure-currency-policy-v1.md`, `docs/contracts/staging-evidence-policy-v1.md`, `docs/contracts/staging-evidence-policy-v2.md`, `docs/contracts/test-environment-v1.md`, `docs/current-tuple-preparation.md`, `docs/domain-module-enrollment.md`, `docs/ext-host-1-agents-composition.md`, `docs/package-catalog-qualification.md`, `docs/platform-apphost-form.md`, `docs/source-releases.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 51 | `story-id` | `Story 2.14` | `true-positive` |
| `README.md` | 52 | `story-id` | `Story 2.13` | `true-positive` |
| `README.md` | 58 | `sha-40` | `99f7c86072ca7b35e3fbbaee4606a559a847805a` | `true-positive` |
| `README.md` | 59 | `action-run` | `actions/runs/43628367692` | `true-positive` |
| `README.md` | 62 | `sha-40` | `1968f12adb9151062915ab32cb76c5b9dbbc2a36` | `true-positive` |
| `README.md` | 76 | `story-id` | `Story 2.13` | `true-positive` |
| `README.md` | 82 | `sha-40` | `02ed624aa19781cac75d2c9112940e9bd830441a` | `true-positive` |
| `README.md` | 83 | `action-run` | `actions/runs/43455256492` | `true-positive` |
| `README.md` | 86 | `sha-40` | `5e75107dc795be7176ee5cd9b88cada0545ae326` | `true-positive` |
| `README.md` | 109 | `sha-40` | `0e7424fdce6373920fb2019d1ad2a74d8fe5295c` | `true-positive` |
| `README.md` | 110 | `action-run` | `actions/runs/43417380822` | `true-positive` |
| `README.md` | 113 | `sha-40` | `313a6a8fe6acff74f799fc9e381cc3a608ec61cc` | `true-positive` |
| `README.md` | 137 | `sha-40` | `27145e52ffab5623198ba5efdab5cdb71aa42d28` | `true-positive` |
| `README.md` | 138 | `action-run` | `actions/runs/42501966448` | `true-positive` |
| `README.md` | 139 | `action-run` | `actions/runs/42496435539` | `true-positive` |
| `README.md` | 147 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `README.md` | 164 | `sha-40` | `3c8096180ecf2aa539ac454815efbfceb8a92822` | `true-positive` |
| `README.md` | 165 | `action-run` | `actions/runs/42438005017` | `true-positive` |
| `README.md` | 166 | `action-run` | `actions/runs/42436815567` | `true-positive` |
| `README.md` | 174 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `README.md` | 179 | `sha-40` | `8984471f75657cd24236cf2d04f470f8e2545ace` | `true-positive` |
| `README.md` | 193 | `sha-40` | `b4703ec2247321f867f14cd9caca43fa00190feb` | `true-positive` |
| `README.md` | 194 | `action-run` | `actions/runs/42362019086` | `true-positive` |
| `README.md` | 195 | `action-run` | `actions/runs/42360911358` | `true-positive` |
| `README.md` | 201 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `README.md` | 204 | `sha-40` | `8984471f75657cd24236cf2d04f470f8e2545ace` | `true-positive` |
| `README.md` | 207 | `sha-40` | `50904cc4ba53c9b0b2c082d5872a0d276be8f5c3` | `true-positive` |
| `README.md` | 227 | `sha-40` | `d88aef6b52d7e8a2e2d81132b1d76b7e1d1f0f35` | `true-positive` |
| `README.md` | 228 | `action-run` | `actions/runs/42245346373` | `true-positive` |
| `README.md` | 229 | `action-run` | `actions/runs/42239774184` | `true-positive` |
| `README.md` | 242 | `sha-40` | `567604b616613ba429be0609636d805db776a709` | `true-positive` |
| `README.md` | 243 | `action-run` | `actions/runs/42252030945` | `true-positive` |
| `README.md` | 244 | `action-run` | `actions/runs/42249566014` | `true-positive` |
| `README.md` | 249 | `sha-40` | `e47b3ff72c2d7adac0c100b38279ba069501cdc1` | `true-positive` |
| `README.md` | 262 | `action-run` | `actions/runs/42134622308` | `true-positive` |
| `README.md` | 262 | `sha-40` | `246157a7ff8e2dcd8d356c833a77a02514490d2f` | `true-positive` |
| `README.md` | 264 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `README.md` | 294 | `story-id` | `Story 5.6` | `true-positive` |
| `README.md` | 321 | `sha-40` | `fc2122240a39f03628c04fa8433e5eece90b8b4c` | `true-positive` |
| `README.md` | 322 | `action-run` | `actions/runs/41998213500` | `true-positive` |
| `README.md` | 327 | `sha-40` | `f4e908206f2d6481c0ced6b7d4e62e28dcf3b330` | `true-positive` |
| `README.md` | 328 | `action-run` | `actions/runs/42223647770` | `true-positive` |
| `README.md` | 329 | `action-run` | `actions/runs/42221243284` | `true-positive` |
| `README.md` | 331 | `sha-40` | `2eccd7598d0e243b308fa504ef6f23724125d542` | `true-positive` |
| `README.md` | 352 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 352 | `story-id` | `Story 1.13` | `true-positive` |
| `README.md` | 354 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 354 | `story-id` | `Story 1.11` | `true-positive` |
| `README.md` | 356 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 356 | `story-id` | `Story 1.10` | `true-positive` |
| `README.md` | 484 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 484 | `story-id` | `Story 1.12` | `true-positive` |
| `README.md` | 485 | `story-id` | `Story 1.12` | `true-positive` |
| `README.md` | 490 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 490 | `story-id` | `Story 1.13` | `true-positive` |
| `README.md` | 497 | `req-id` | `SM-2` | `true-positive` |
| `README.md` | 499 | `req-id` | `SM-2` | `true-positive` |
| `README.md` | 500 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 500 | `story-id` | `Story 1.13` | `true-positive` |
| `README.md` | 643 | `story-id` | `Story 2.9` | `true-positive` |
| `README.md` | 667 | `epic-id` | `Epic 3` | `true-positive` |
| `README.md` | 669 | `epic-id` | `Epic 3` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 5 | `story-id` | `Story 2.1` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 19 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 19 | `req-id` | `FR-4` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 20 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 21 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 21 | `story-id` | `Story 2.1` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 207 | `story-id` | `Story 2.2` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 226 | `story-id` | `Story 2.2` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 227 | `story-id` | `Story 2.6` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 229 | `story-id` | `Story 2.7` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 230 | `story-id` | `Story 2.5` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 231 | `story-id` | `Story 2.8` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 232 | `story-id` | `Story 2.10` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 233 | `story-id` | `Story 3.1` | `true-positive` |
| `docs/contracts/candidate-and-attachment-policy-v1.md` | 235 | `story-id` | `Story 3.9` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 4 | `story-id` | `Story 5.2` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 19 | `sha-40` | `849b0be6849f14c097ab05ff9bafbc115bdabe7e` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 20 | `sha-40` | `849b0be6849f14c097ab05ff9bafbc115bdabe7e` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 26 | `story-id` | `Story 5.2` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 77 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 77 | `epic-id` | `Epic 5` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 94 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 108 | `story-id` | `Story 5.5` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 109 | `story-id` | `Story 5.11` | `true-positive` |
| `docs/contracts/image-and-dependency-vulnerability-policy-v1.md` | 109 | `story-id` | `Story 5.2` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 9 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 13 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 13 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 21 | `req-id` | `FR-10` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 22 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 23 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 50 | `story-id` | `Story 4.9` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 63 | `story-id` | `Story 8.17` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 72 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 73 | `story-id` | `Story 9.8` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 193 | `story-id` | `Story 4.9` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 231 | `story-id` | `Story 4.9` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 241 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 263 | `story-id` | `Story 4.9` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 269 | `story-id` | `Story 9.1` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 273 | `story-id` | `Story 9.7` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 280 | `story-id` | `Story 4.9` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 281 | `story-id` | `Story 9.2` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 282 | `story-id` | `Story 9.6` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 283 | `story-id` | `Story 9.8` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 283 | `story-id` | `Story 9.6` | `true-positive` |
| `docs/contracts/shared-infrastructure-currency-policy-v1.md` | 286 | `story-id` | `Story 6.22` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 4 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 5 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 6 | `req-id` | `FR-6` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 23 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 23 | `req-id` | `FR-6` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 24 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 24 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 25 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 26 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 26 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 28 | `req-id` | `FR-4` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 30 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 351 | `story-id` | `Story 5.1` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 371 | `story-id` | `Story 5.3` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 372 | `story-id` | `Story 5.4` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 373 | `story-id` | `Story 5.6` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 373 | `story-id` | `Story 6.16` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 374 | `story-id` | `Story 5.7` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 375 | `story-id` | `Story 5.8` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 376 | `story-id` | `Story 5.9` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 377 | `story-id` | `Story 5.10` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 377 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 377 | `story-id` | `Story 6.3` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 377 | `story-id` | `Story 6.15` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 378 | `story-id` | `Story 5.11` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 378 | `story-id` | `Story 6.14` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v1.md` | 379 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 3 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 7 | `sha-40` | `54d90be3b661591048640d3585a8eab4aea0e534` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 7 | `sha-40` | `48b6a4df0ed150b7b44e9fba664e9a118c2b5e22` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 15 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 27 | `story-id` | `Story 5.8` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 35 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 35 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 43 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/staging-evidence-policy-v2.md` | 43 | `story-id` | `Story 5.6` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 107 | `epic-id` | `Epic 3` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 111 | `epic-id` | `Epic 3` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 258 | `epic-id` | `Epic 3` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 345 | `epic-id` | `Epic 3` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 462 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 518 | `story-id` | `Story 3.9` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 527 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/contracts/test-environment-v1.md` | 529 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/current-tuple-preparation.md` | 33 | `story-id` | `Story 2.14` | `true-positive` |
| `docs/current-tuple-preparation.md` | 34 | `story-id` | `Story 2.13` | `true-positive` |
| `docs/current-tuple-preparation.md` | 40 | `sha-40` | `99f7c86072ca7b35e3fbbaee4606a559a847805a` | `true-positive` |
| `docs/current-tuple-preparation.md` | 41 | `action-run` | `actions/runs/43628367692` | `true-positive` |
| `docs/current-tuple-preparation.md` | 44 | `sha-40` | `1968f12adb9151062915ab32cb76c5b9dbbc2a36` | `true-positive` |
| `docs/current-tuple-preparation.md` | 58 | `story-id` | `Story 2.13` | `true-positive` |
| `docs/current-tuple-preparation.md` | 64 | `sha-40` | `02ed624aa19781cac75d2c9112940e9bd830441a` | `true-positive` |
| `docs/current-tuple-preparation.md` | 65 | `action-run` | `actions/runs/43455256492` | `true-positive` |
| `docs/current-tuple-preparation.md` | 68 | `sha-40` | `5e75107dc795be7176ee5cd9b88cada0545ae326` | `true-positive` |
| `docs/current-tuple-preparation.md` | 91 | `sha-40` | `0e7424fdce6373920fb2019d1ad2a74d8fe5295c` | `true-positive` |
| `docs/current-tuple-preparation.md` | 92 | `action-run` | `actions/runs/43417380822` | `true-positive` |
| `docs/current-tuple-preparation.md` | 95 | `sha-40` | `313a6a8fe6acff74f799fc9e381cc3a608ec61cc` | `true-positive` |
| `docs/current-tuple-preparation.md` | 153 | `sha-40` | `3c2f5944aaa28dc7854a00a8a9df171aa810b0c7` | `true-positive` |
| `docs/current-tuple-preparation.md` | 154 | `action-run` | `actions/runs/43241459875` | `true-positive` |
| `docs/current-tuple-preparation.md` | 176 | `sha-40` | `9ebc31f606bc02f8a0ec2f1ec344127e2468c6b4` | `true-positive` |
| `docs/current-tuple-preparation.md` | 185 | `sha-40` | `3c2f5944aaa28dc7854a00a8a9df171aa810b0c7` | `true-positive` |
| `docs/current-tuple-preparation.md` | 193 | `sha-40` | `5ec1779040606be89306129a7d2b245258c9acd2` | `true-positive` |
| `docs/current-tuple-preparation.md` | 194 | `action-run` | `actions/runs/42664680297` | `true-positive` |
| `docs/current-tuple-preparation.md` | 195 | `action-run` | `actions/runs/42661065183` | `true-positive` |
| `docs/current-tuple-preparation.md` | 203 | `sha-40` | `a9472e6159b0b7627b4de543651f9aa1912398ab` | `true-positive` |
| `docs/current-tuple-preparation.md` | 209 | `sha-40` | `aa16227bd07f0564a3026d619a5abd973e02656f` | `true-positive` |
| `docs/current-tuple-preparation.md` | 218 | `sha-40` | `ebe1739d70a4e76447938b0bb8c53db508bf6019` | `true-positive` |
| `docs/current-tuple-preparation.md` | 238 | `sha-40` | `bb2783120c0eed620e3d4f52a2ebaf6aa510126f` | `true-positive` |
| `docs/current-tuple-preparation.md` | 241 | `sha-40` | `ebe1739d70a4e76447938b0bb8c53db508bf6019` | `true-positive` |
| `docs/current-tuple-preparation.md` | 259 | `story-id` | `Story 3.2` | `true-positive` |
| `docs/current-tuple-preparation.md` | 266 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/current-tuple-preparation.md` | 272 | `sha-40` | `8a9cbb8d1bf25f6b2ff4c68f81e455551944119a` | `true-positive` |
| `docs/current-tuple-preparation.md` | 274 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/current-tuple-preparation.md` | 295 | `story-id` | `Story 3.2` | `true-positive` |
| `docs/current-tuple-preparation.md` | 301 | `sha-40` | `27145e52ffab5623198ba5efdab5cdb71aa42d28` | `true-positive` |
| `docs/current-tuple-preparation.md` | 302 | `action-run` | `actions/runs/42501966448` | `true-positive` |
| `docs/current-tuple-preparation.md` | 303 | `action-run` | `actions/runs/42496435539` | `true-positive` |
| `docs/current-tuple-preparation.md` | 311 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `docs/current-tuple-preparation.md` | 328 | `sha-40` | `3c8096180ecf2aa539ac454815efbfceb8a92822` | `true-positive` |
| `docs/current-tuple-preparation.md` | 329 | `action-run` | `actions/runs/42438005017` | `true-positive` |
| `docs/current-tuple-preparation.md` | 330 | `action-run` | `actions/runs/42436815567` | `true-positive` |
| `docs/current-tuple-preparation.md` | 338 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `docs/current-tuple-preparation.md` | 343 | `sha-40` | `8984471f75657cd24236cf2d04f470f8e2545ace` | `true-positive` |
| `docs/current-tuple-preparation.md` | 357 | `sha-40` | `b4703ec2247321f867f14cd9caca43fa00190feb` | `true-positive` |
| `docs/current-tuple-preparation.md` | 358 | `action-run` | `actions/runs/42362019086` | `true-positive` |
| `docs/current-tuple-preparation.md` | 359 | `action-run` | `actions/runs/42360911358` | `true-positive` |
| `docs/current-tuple-preparation.md` | 365 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `docs/current-tuple-preparation.md` | 368 | `sha-40` | `8984471f75657cd24236cf2d04f470f8e2545ace` | `true-positive` |
| `docs/current-tuple-preparation.md` | 371 | `sha-40` | `50904cc4ba53c9b0b2c082d5872a0d276be8f5c3` | `true-positive` |
| `docs/current-tuple-preparation.md` | 391 | `sha-40` | `d88aef6b52d7e8a2e2d81132b1d76b7e1d1f0f35` | `true-positive` |
| `docs/current-tuple-preparation.md` | 392 | `action-run` | `actions/runs/42245346373` | `true-positive` |
| `docs/current-tuple-preparation.md` | 393 | `action-run` | `actions/runs/42239774184` | `true-positive` |
| `docs/current-tuple-preparation.md` | 406 | `sha-40` | `567604b616613ba429be0609636d805db776a709` | `true-positive` |
| `docs/current-tuple-preparation.md` | 407 | `action-run` | `actions/runs/42252030945` | `true-positive` |
| `docs/current-tuple-preparation.md` | 408 | `action-run` | `actions/runs/42249566014` | `true-positive` |
| `docs/current-tuple-preparation.md` | 413 | `sha-40` | `e47b3ff72c2d7adac0c100b38279ba069501cdc1` | `true-positive` |
| `docs/current-tuple-preparation.md` | 426 | `action-run` | `actions/runs/42134622308` | `true-positive` |
| `docs/current-tuple-preparation.md` | 426 | `sha-40` | `246157a7ff8e2dcd8d356c833a77a02514490d2f` | `true-positive` |
| `docs/current-tuple-preparation.md` | 428 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/current-tuple-preparation.md` | 445 | `sha-40` | `f4e908206f2d6481c0ced6b7d4e62e28dcf3b330` | `true-positive` |
| `docs/current-tuple-preparation.md` | 446 | `action-run` | `actions/runs/42223647770` | `true-positive` |
| `docs/current-tuple-preparation.md` | 447 | `action-run` | `actions/runs/42221243284` | `true-positive` |
| `docs/current-tuple-preparation.md` | 449 | `sha-40` | `2eccd7598d0e243b308fa504ef6f23724125d542` | `true-positive` |
| `docs/current-tuple-preparation.md` | 494 | `sha-40` | `0577f0c2d70bd4c2999aa3d98a705c83919bfc00` | `true-positive` |
| `docs/current-tuple-preparation.md` | 498 | `sha-40` | `b3b2258a4e51264cd675a6ae8a5e985fdcf06c50` | `true-positive` |
| `docs/current-tuple-preparation.md` | 506 | `sha-40` | `26b9c1d192c844efe0e074cf91fc87afd1d43f4d` | `true-positive` |
| `docs/current-tuple-preparation.md` | 507 | `action-run` | `actions/runs/42173656418` | `true-positive` |
| `docs/current-tuple-preparation.md` | 508 | `action-run` | `actions/runs/42171362850` | `true-positive` |
| `docs/current-tuple-preparation.md` | 514 | `sha-40` | `f109d49d49588fb83d25a5f417169b35f343976b` | `true-positive` |
| `docs/current-tuple-preparation.md` | 523 | `sha-40` | `0b08666cb2aac1264007564f86ca9c52376499e4` | `true-positive` |
| `docs/current-tuple-preparation.md` | 524 | `action-run` | `actions/runs/42169350830` | `true-positive` |
| `docs/current-tuple-preparation.md` | 525 | `action-run` | `actions/runs/42166762850` | `true-positive` |
| `docs/current-tuple-preparation.md` | 531 | `sha-40` | `f109d49d49588fb83d25a5f417169b35f343976b` | `true-positive` |
| `docs/current-tuple-preparation.md` | 538 | `sha-40` | `ad50acf920d78ee16033bdc1cf26c34e8275cdcb` | `true-positive` |
| `docs/current-tuple-preparation.md` | 539 | `action-run` | `actions/runs/42144370420` | `true-positive` |
| `docs/current-tuple-preparation.md` | 540 | `action-run` | `actions/runs/42142102328` | `true-positive` |
| `docs/current-tuple-preparation.md` | 544 | `sha-40` | `f109d49d49588fb83d25a5f417169b35f343976b` | `true-positive` |
| `docs/current-tuple-preparation.md` | 552 | `sha-40` | `afb2d4fd556b5d30a92734d21cb62bfe946ae958` | `true-positive` |
| `docs/current-tuple-preparation.md` | 563 | `sha-40` | `5fa2b97c8b22047c2c33e2c9f7017fd5d604c9ef` | `true-positive` |
| `docs/current-tuple-preparation.md` | 576 | `sha-40` | `fc2122240a39f03628c04fa8433e5eece90b8b4c` | `true-positive` |
| `docs/current-tuple-preparation.md` | 577 | `action-run` | `actions/runs/41998213500` | `true-positive` |
| `docs/current-tuple-preparation.md` | 588 | `sha-40` | `6cc96b4ff23c40c77651e1e4f85ed3170c25c7a4` | `true-positive` |
| `docs/current-tuple-preparation.md` | 589 | `sha-40` | `5d7eeadf561eed182fcb03c2b1fd97565dd52852` | `true-positive` |
| `docs/current-tuple-preparation.md` | 597 | `story-id` | `Story 6.4` | `true-positive` |
| `docs/domain-module-enrollment.md` | 34 | `story-id` | `Story 2.14` | `true-positive` |
| `docs/domain-module-enrollment.md` | 35 | `story-id` | `Story 2.13` | `true-positive` |
| `docs/domain-module-enrollment.md` | 41 | `sha-40` | `27145e52ffab5623198ba5efdab5cdb71aa42d28` | `true-positive` |
| `docs/domain-module-enrollment.md` | 42 | `action-run` | `actions/runs/42501966448` | `true-positive` |
| `docs/domain-module-enrollment.md` | 43 | `action-run` | `actions/runs/42496435539` | `true-positive` |
| `docs/domain-module-enrollment.md` | 51 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `docs/domain-module-enrollment.md` | 68 | `sha-40` | `3c8096180ecf2aa539ac454815efbfceb8a92822` | `true-positive` |
| `docs/domain-module-enrollment.md` | 69 | `action-run` | `actions/runs/42438005017` | `true-positive` |
| `docs/domain-module-enrollment.md` | 70 | `action-run` | `actions/runs/42436815567` | `true-positive` |
| `docs/domain-module-enrollment.md` | 78 | `sha-40` | `b45555806e78ea6ce66ad6a8f0fcc5f7c70b691d` | `true-positive` |
| `docs/domain-module-enrollment.md` | 83 | `sha-40` | `8984471f75657cd24236cf2d04f470f8e2545ace` | `true-positive` |
| `docs/domain-module-enrollment.md` | 97 | `sha-40` | `d88aef6b52d7e8a2e2d81132b1d76b7e1d1f0f35` | `true-positive` |
| `docs/domain-module-enrollment.md` | 98 | `action-run` | `actions/runs/42245346373` | `true-positive` |
| `docs/domain-module-enrollment.md` | 99 | `action-run` | `actions/runs/42239774184` | `true-positive` |
| `docs/domain-module-enrollment.md` | 112 | `sha-40` | `567604b616613ba429be0609636d805db776a709` | `true-positive` |
| `docs/domain-module-enrollment.md` | 113 | `action-run` | `actions/runs/42252030945` | `true-positive` |
| `docs/domain-module-enrollment.md` | 114 | `action-run` | `actions/runs/42249566014` | `true-positive` |
| `docs/domain-module-enrollment.md` | 119 | `sha-40` | `e47b3ff72c2d7adac0c100b38279ba069501cdc1` | `true-positive` |
| `docs/domain-module-enrollment.md` | 132 | `action-run` | `actions/runs/42134622308` | `true-positive` |
| `docs/domain-module-enrollment.md` | 132 | `sha-40` | `246157a7ff8e2dcd8d356c833a77a02514490d2f` | `true-positive` |
| `docs/domain-module-enrollment.md` | 134 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/domain-module-enrollment.md` | 153 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/domain-module-enrollment.md` | 155 | `req-id` | `SM-2` | `true-positive` |
| `docs/domain-module-enrollment.md` | 161 | `sha-40` | `f4e908206f2d6481c0ced6b7d4e62e28dcf3b330` | `true-positive` |
| `docs/domain-module-enrollment.md` | 162 | `action-run` | `actions/runs/42223647770` | `true-positive` |
| `docs/domain-module-enrollment.md` | 163 | `action-run` | `actions/runs/42221243284` | `true-positive` |
| `docs/domain-module-enrollment.md` | 338 | `req-id` | `SM-2` | `true-positive` |
| `docs/domain-module-enrollment.md` | 456 | `req-id` | `SM-2` | `true-positive` |
| `docs/domain-module-enrollment.md` | 499 | `req-id` | `SM-2` | `true-positive` |
| `docs/domain-module-enrollment.md` | 507 | `story-id` | `Story 3.11` | `true-positive` |
| `docs/domain-module-enrollment.md` | 507 | `req-id` | `SM-2` | `true-positive` |
| `docs/ext-host-1-agents-composition.md` | 3 | `sha-40` | `abbec4093715c1db854433119b32d4e16df20d08` | `true-positive` |
| `docs/ext-host-1-agents-composition.md` | 5 | `req-id` | `FR-34` | `true-positive` |
| `docs/ext-host-1-agents-composition.md` | 11 | `req-id` | `FR-34` | `true-positive` |
| `docs/ext-host-1-agents-composition.md` | 23 | `req-id` | `FR-34` | `true-positive` |
| `docs/package-catalog-qualification.md` | 77 | `sha-40` | `d88aef6b52d7e8a2e2d81132b1d76b7e1d1f0f35` | `true-positive` |
| `docs/package-catalog-qualification.md` | 78 | `action-run` | `actions/runs/42245346373` | `true-positive` |
| `docs/package-catalog-qualification.md` | 79 | `action-run` | `actions/runs/42239774184` | `true-positive` |
| `docs/package-catalog-qualification.md` | 92 | `sha-40` | `567604b616613ba429be0609636d805db776a709` | `true-positive` |
| `docs/package-catalog-qualification.md` | 93 | `action-run` | `actions/runs/42252030945` | `true-positive` |
| `docs/package-catalog-qualification.md` | 94 | `action-run` | `actions/runs/42249566014` | `true-positive` |
| `docs/package-catalog-qualification.md` | 99 | `sha-40` | `e47b3ff72c2d7adac0c100b38279ba069501cdc1` | `true-positive` |
| `docs/package-catalog-qualification.md` | 135 | `action-run` | `actions/runs/42134622308` | `true-positive` |
| `docs/package-catalog-qualification.md` | 135 | `sha-40` | `246157a7ff8e2dcd8d356c833a77a02514490d2f` | `true-positive` |
| `docs/package-catalog-qualification.md` | 137 | `sha-40` | `aa2845edbea23444a1d362060b8d0f5dc05a132e` | `true-positive` |
| `docs/package-catalog-qualification.md` | 156 | `sha-40` | `f4e908206f2d6481c0ced6b7d4e62e28dcf3b330` | `true-positive` |
| `docs/package-catalog-qualification.md` | 157 | `action-run` | `actions/runs/42223647770` | `true-positive` |
| `docs/package-catalog-qualification.md` | 158 | `action-run` | `actions/runs/42221243284` | `true-positive` |
| `docs/package-catalog-qualification.md` | 160 | `sha-40` | `2eccd7598d0e243b308fa504ef6f23724125d542` | `true-positive` |
| `docs/package-catalog-qualification.md` | 186 | `sha-40` | `fc2122240a39f03628c04fa8433e5eece90b8b4c` | `true-positive` |
| `docs/package-catalog-qualification.md` | 187 | `action-run` | `actions/runs/41998213500` | `true-positive` |
| `docs/package-catalog-qualification.md` | 203 | `sha-40` | `dbc6e7e08d605ba6c6c790e3e08a15dc8bbdec8a` | `true-positive` |
| `docs/package-catalog-qualification.md` | 204 | `sha-40` | `143cec60a3f5bb1831fa57f35c510880ceb788d8` | `true-positive` |
| `docs/package-catalog-qualification.md` | 206 | `sha-40` | `bb2783120c0eed620e3d4f52a2ebaf6aa510126f` | `true-positive` |
| `docs/package-catalog-qualification.md` | 272 | `sha-40` | `1b2c71b0e3cc5b16745f87aa7f1bc2c0ac8ffc27` | `true-positive` |
| `docs/package-catalog-qualification.md` | 288 | `sha-40` | `ae68c59bd2f4145a23ccf68c3711f98eaf62195f` | `true-positive` |
| `docs/package-catalog-qualification.md` | 289 | `action-run` | `actions/runs/41798378661` | `true-positive` |
| `docs/package-catalog-qualification.md` | 348 | `sha-40` | `639d6e98b496429eb0490d1f8feeec97bd1a3280` | `true-positive` |
| `docs/package-catalog-qualification.md` | 349 | `sha-40` | `82c0aa0a7046d7bd91569ac1c9a38a3ed0386d0f` | `true-positive` |
| `docs/package-catalog-qualification.md` | 403 | `sha-40` | `f1bf359383b225df14ac2b98bcc6f8a8479c9437` | `true-positive` |
| `docs/package-catalog-qualification.md` | 406 | `sha-40` | `f1f33f8de655d9aa9307bafba128b0c7ea5c2570` | `true-positive` |
| `docs/platform-apphost-form.md` | 179 | `story-id` | `Story 2.9` | `true-positive` |
| `docs/platform-apphost-form.md` | 199 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/platform-apphost-form.md` | 217 | `bmad-output` | `_bmad-output` | `true-positive` |

### Hexalith.Projects (`fa955a459197`)

Checked pages (1): `README.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 7 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 7 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 8 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 8 | `bmad-output` | `_bmad-output` | `true-positive` |

### Hexalith.Tenants (`2869dcfea890`)

Checked pages (8): `README.md`, `docs/compensating-commands.md`, `docs/cross-aggregate-timing.md`, `docs/demo.md`, `docs/deployment-readiness.md`, `docs/development-route-catalog.md`, `docs/quickstart.md`, `docs/sample-consuming-service-walkthrough.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `docs/deployment-readiness.md` | 7 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/deployment-readiness.md` | 7 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/deployment-readiness.md` | 7 | `story-id` | `Story 7` | `true-positive` |
| `docs/deployment-readiness.md` | 13 | `story-id` | `Story 7` | `true-positive` |
| `docs/deployment-readiness.md` | 110 | `story-id` | `Story 7` | `true-positive` |
| `docs/deployment-readiness.md` | 143 | `story-id` | `Story 7` | `true-positive` |
| `docs/development-route-catalog.md` | 230 | `sha-40` | `0ace1545c433bf234f54cef3a57ac77d62b4175f` | `true-positive` |

### Hexalith.Timesheets (`6109e1619ea0`)

Checked pages (3): `README.md`, `docs/boundary-decision-record.md`, `docs/ci-cd.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 42 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 122 | `story-id` | `Story 3.6` | `true-positive` |
| `README.md` | 128 | `story-id` | `Story 3.2` | `true-positive` |
| `README.md` | 130 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 130 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 132 | `bmad-output` | `_bmad-output` | `true-positive` |
| `README.md` | 138 | `sha-40` | `da172a8effe484be96c17aaef1c007e1ecb8f27c` | `true-positive` |
| `README.md` | 138 | `sha-40` | `f87affaefef5693fd80452eea02999e46fa1888b` | `true-positive` |
| `README.md` | 138 | `sha-40` | `d72899b4489aaca0b9a9b96d0ac267165920caf8` | `true-positive` |
| `README.md` | 138 | `sha-40` | `6c56c27bc1a8d63c83f9631f7162cf79fdde0a1e` | `true-positive` |
| `docs/boundary-decision-record.md` | 38 | `story-id` | `Story 3.6` | `true-positive` |
| `docs/boundary-decision-record.md` | 45 | `story-id` | `Story 1.10` | `true-positive` |
| `docs/boundary-decision-record.md` | 46 | `story-id` | `Story 4.8` | `true-positive` |
| `docs/boundary-decision-record.md` | 53 | `story-id` | `Story 3.6` | `true-positive` |
| `docs/ci-cd.md` | 5 | `sha-40` | `544fd2e907d62ccdc4b8f24168b8ab5dfcc13eb9` | `true-positive` |
| `docs/ci-cd.md` | 27 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/ci-cd.md` | 28 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/ci-cd.md` | 320 | `sha-40` | `332b2c144defba546fe0a09626a4a72f2340e22f` | `true-positive` |
| `docs/ci-cd.md` | 323 | `sha-40` | `544fd2e907d62ccdc4b8f24168b8ab5dfcc13eb9` | `true-positive` |
| `docs/ci-cd.md` | 324 | `story-id` | `Story 5.2` | `true-positive` |
| `docs/ci-cd.md` | 329 | `story-id` | `Story 5.2` | `true-positive` |
| `docs/ci-cd.md` | 329 | `sha-40` | `929ea22c977385590d77d95f73af86e8b051c4fc` | `true-positive` |
| `docs/ci-cd.md` | 331 | `sha-40` | `6a38cb0f2e74977d7457fc59e6af79457ed8196a` | `true-positive` |
| `docs/ci-cd.md` | 332 | `sha-40` | `64602575b902c0f8d3bfaa41a27565eee5682639` | `true-positive` |
| `docs/ci-cd.md` | 364 | `bmad-output` | `_bmad-output` | `true-positive` |
| `docs/ci-cd.md` | 386 | `sha-40` | `544fd2e907d62ccdc4b8f24168b8ab5dfcc13eb9` | `true-positive` |

### Hexalith.Works (`a6095e4eb9c4`)

Checked pages (2): `README.md`, `docs/development-assurance.md`

| File | Line | Pattern | Match | Disposition |
| --- | ---: | --- | --- | --- |
| `README.md` | 56 | `action-run` | `actions/runs/44049423249` | `true-positive` |
| `docs/development-assurance.md` | 21 | `sha-40` | `dd42b8d09685ad1cc39845e97404a472546d655e` | `true-positive` |
| `docs/development-assurance.md` | 22 | `sha-40` | `ee4051d03097219ea60a8861a71731b7b33464fe` | `pinned-sha` |
| `docs/development-assurance.md` | 31 | `sha-40` | `aa16227bd07f0564a3026d619a5abd973e02656f` | `true-positive` |
| `docs/development-assurance.md` | 40 | `sha-40` | `fe974f485fa2c29d9ea055f5597b41ae38d072f1` | `true-positive` |
| `docs/development-assurance.md` | 41 | `sha-40` | `326bfef884543cdbcaf96de7f4c4ad378dbad6d7` | `true-positive` |
| `docs/development-assurance.md` | 42 | `sha-40` | `bce4eb9f45c6b131b960ab4fa39e50ff01e51960` | `true-positive` |
| `docs/development-assurance.md` | 43 | `sha-40` | `2a66be84ac99753713a077a018ba650134396818` | `true-positive` |
| `docs/development-assurance.md` | 69 | `story-id` | `Story 6.1` | `true-positive` |
| `docs/development-assurance.md` | 70 | `sha-40` | `6a0b6441f6d78a3007678a1d0ec336e9cb8ff961` | `true-positive` |
| `docs/development-assurance.md` | 84 | `bmad-output` | `_bmad-output` | `true-positive` |
