# Documentation launch ledger

**1 January 2027 · No-Go approved by the launch maintainer.** Launch deferred with nine of ten gates open. Both pilots and all 21 migrations remain open. No republish credit for 103 proposed IDs. Three more counts are unknown. Both forecasts are incomplete and the first project creation through McpCli remains unproven. **Zero gates waived.** [Current inventory](#inventory-reconciliation-on-31-december-2026) · [Checkpoint decision](#launch-checkpoints) · [Ten-gate audit](#launch-gates-on-31-december-2026)

The module registry owns the expected package inventory. Record a release version and verified count when a maintainer republishes. The hosted check column tracks passing fail-mode runs. A pending or empty acceptance date leaves the migration open. Keep this planning record out of public documentation.

| Repository | Level 1 date / reviewer role | Readability | Hosted docs check | Owner inventory review | Verified republish count |
| --- | --- | --- | --- | --- | --- |
| Hexalith.AI.Tools | Pending | Pending | Unverified | Pending (0 proposed) | Pending |
| Hexalith.Agents | Pending | Pending | Unverified | Pending (6 proposed) | 0 of 6 verified |
| Hexalith.BmadSkills | Pending | Pending | Unverified | Confirmed (0) | Not applicable |
| Hexalith.Builds | Pending | Pending | Unverified | Pending (2 proposed) | 0 of 2 verified |
| Hexalith.ChatBot | Pending | Pending | Unverified | Pending (3 proposed) | 0 of 3 verified |
| Hexalith.CiCd | Pending | Pending | Unverified | Pending (0 proposed) | Pending |
| Hexalith.Commons | Pending | Pending | Unverified | Pending (12 proposed) | 0 of 12 verified |
| Hexalith.Conversations | Pending | Pending | Unverified | Pending (5 proposed) | 0 of 5 verified |
| Hexalith.Docs | Pending | Pending | Unverified | Pending (0 proposed) | Pending |
| Hexalith.EventStore | Pending | Pending | Unverified | Pending (14 proposed) | 0 of 14 verified |
| Hexalith.Folders | Pending | Pending | Unverified | Pending (6 proposed) | 0 of 6 verified |
| Hexalith.FrontComposer | Pending | Pending | Unverified | Pending (8 proposed) | 0 of 8 verified |
| Hexalith.McpCli | Pending | Pending | Unverified | Pending (2 proposed) | 0 of 2 verified |
| Hexalith.Memories | Pending | Pending | Unverified | Pending (10 proposed) | 0 of 10 verified |
| Hexalith.Parties | Pending | Pending | Unverified | Pending (11 proposed) | 0 of 11 verified |
| Hexalith.Platform | Pending | Pending | Unverified | Pending (0 proposed) | Pending |
| Hexalith.PolymorphicSerializations | Pending | Pending | Unverified | Pending (2 proposed) | 0 of 2 verified |
| Hexalith.Projects | Pending | Pending | Unverified | Pending (6 proposed) | 0 of 6 verified |
| Hexalith.Tenants | Pending | Pending | Unverified | Pending (5 proposed) | 0 of 5 verified |
| Hexalith.Timesheets | Pending | Pending | Unverified | Pending (6 proposed) | 0 of 6 verified |
| Hexalith.Works | Pending | Pending | Unverified | Pending (5 proposed) | 0 of 5 verified |

## Inventory reconciliation on 31 December 2026

At [Docs `0b73abef`](https://github.com/Hexalith/Hexalith.Docs/commit/0b73abefeb433b4d35ce43d1576e302fe280e1e5), the full-history `python3 scripts/validate_registry.py --check-sources --forecast` passed with no preview inputs. All 19 direct pins advanced again on [27 December](https://github.com/Hexalith/Hexalith.Docs/commit/67305a56ce319b74a264184f5aebc5940add6f10) and [31 December](https://github.com/Hexalith/Hexalith.Docs/commit/d631a980aa31c5f4564a852a0fee641f01701df0). The [registry](../../docs/module-registry.json) still lists the earlier owner approvals. None covers its new direct pin. All 21 rows above agree with the forecast.

- **2 confirmed empty sets** — BmadSkills at `c0b2171a` and Docs with unchanged package inputs since `161c398d`. Only these two have package exemptions.
- **19 pending inventories** — 16 publishers with 103 proposed IDs plus AI.Tools, CiCd and Platform with unknown counts. Obtain [owner review](../../docs/development.md#review-inventory-and-forecast-capacity) of each exact source and ID set, including explicit empty sets, starting with the pilots.
- **Final catalog check blocked.** On the same clean inputs, `python3 scripts/validate_registry.py --check-sources --check-catalog --forecast` exited 1 with `catalog requires owner-confirmed inventories`. Repeat on the frozen maintainer commit before launch.

## Inventory reconciliation on 26 December 2026

Commit [`6d73df2d`](https://github.com/Hexalith/Hexalith.Docs/commit/6d73df2d5544a5bfe2e1db52b65e0d488fd491c7) advanced all 19 direct submodule pins past the revisions confirmed on [25 December](#inventory-renewal-on-25-december-2026), returning those 19 rows to pending (`AI.Tools`, `CiCd`, and `Platform` revert to `Pending` package evidence; the 16 publishers revert to `Pending (N proposed)`). Only external `Hexalith.BmadSkills` (`c0b2171aa205ba2743413a7e61732a16762d4b8b`) and `Hexalith.Docs` (package inputs unchanged since `161c398d01c3cbea3b2f5c711e91252863edcf4b`) retain valid owner confirmations. Among the advanced pins, `Hexalith.Builds` moved to withheld `v6.24.2` (`62ebf2f5dee1d18e635d7d32b521728482bdb7f0`, while `.github/workflows/documentation.yml` remains on `v6.23.3` `d9c91e14`) and `Hexalith.CiCd` moved to `963ddc3a77616c1bd678b819c84168771df8ea60`. Renew owner confirmations per the [owner review procedure](../../docs/development.md#review-inventory-and-forecast-capacity) once the target pins stabilize.

## Inventory reconciliation on 25 December 2026

At [Docs `d2f75e10`](https://github.com/Hexalith/Hexalith.Docs/commit/d2f75e102aa76ef5722425cadf7bdd4ef3810ca5), all 19 direct pins differ from the [reviewed revisions](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/maintainer-acceptance.md). The [registry job](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51790031855/job/160109006560) failed on Agents first. Rechecking every row returned 17 stale confirmations to pending. AI.Tools, Builds and Docs were already pending. Docs package inputs changed since its review at `eb79ae9e`. Only the external BmadSkills revision `c0b2171aa205ba2743413a7e61732a16762d4b8b` retains an approved empty set.

The [owner review procedure](../../docs/development.md#review-inventory-and-forecast-capacity) applies separately to each pinned revision and exact ID set, including empty sets. Review the two pilots first. Repeat the check on each pin change. A pending row earns no exemption, release credit or migration acceptance. The [continued visibility approvals](#continued-visibility-on-20-december-2026) cover Docs `ee4044af` only.

The [pinned checker](https://github.com/Hexalith/Hexalith.Docs/actions/runs/51790031855/job/160109006235) passed in warning mode using Builds v6.23.3. The [remaining CiCd work](tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md#rollout-dependencies-on-25-december-2026) distinguishes that run from managed delivery and pilot acceptance.

## Inventory renewal on 25 December 2026

The owner approved all 20 pending sets at the revisions selected by Docs `161c398d01c3cbea3b2f5c711e91252863edcf4b`. The [registry](../../docs/module-registry.json) records the exact IDs and full source SHA for each of the 19 direct pins and for Docs itself. Docs package inputs stayed unchanged through recording. The external BmadSkills approval remains valid at its original revision.

AI.Tools, CiCd, Docs and Platform join BmadSkills with approved empty sets. Only package verification is inapplicable to those five repositories. Commons still needs verification for all 12 IDs and PolymorphicSerializations for both IDs. No release, gallery, exposure or Level 1 credit follows from these approvals. Repeat the [inventory review](../../docs/development.md#review-inventory-and-forecast-capacity) for any changed source or ID set.

## Pilot evidence on 20 November 2026

The following results are for local candidate changes and the current public feed. The hosted mode and completed-release columns above require a delivered version and maintainer acceptance.

| Pilot | Local Release build, package and example | Docs warning baseline | Latest stable NuGet content |
| --- | --- | --- | --- |
| Commons | 357 tests passed in eight projects. All 12 archives contain the selected README. The repository and core-package examples run against the source-built core package. | Six README length findings. Both pilots’ corrected workflow badges return HTTP 200. | Version 3.0.1 matches 2 of 12 expected READMEs. Six packages have no usable README declaration and four have different text. |
| PolymorphicSerializations | 15 tests passed. Both archives contain the intended README. The two displayed fences produce the expected Volvo (Electric) result in a new consumer. | One README length finding. | Version 2.0.0 matches 0 of 2 expected READMEs. |

Recheck published content with `python3 scripts/verify_published_readmes.py`. Pass `--module` and `--version` after a republish to bind the check to the intended release. The gallery rendering still requires review. The candidate shared checker and docs-only release selector must be published and delivered through CiCd before either pilot can claim hosted acceptance.

## First-run results

| Date | Path | Role and environment | Result | Duration and evidence |
| --- | --- | --- | --- | --- |
| 2026-11-20 | Platform Try it preflight | Engineering audit host, existing checkout | Ineligible. VS Code unavailable and SDK/cache warm. | Timing did not start. Docker responded. Recheck with the clean-host kit. |
| 2026-12-17 | Pinned Platform clean-environment preflight | Engineering, disposable clone on an existing WSL/Docker Desktop host | Qualification pending. The candidate has no dev-container configuration. | Untimed. [Pins, observed versions and open checks](#platform-clean-environment-preflight-on-17-december-2026) |

The 20-minute target is unmeasured. Record the revision, role, fresh environment, agent/model/version, public prompt, per-step elapsed time, outcome and issue references for each actual run. Promote the Try it link only in the PRD sequence.

An engineering run on 20 November restored seven projects in **10.60 seconds** of wall time. It used `dotnet restore apphost.cs`, SDK 11.0.100, a fresh Platform `b0159ad` checkout with its pinned sibling dependencies, and empty NuGet package and HTTP caches. The measurement ended at restore. Full build, service readiness and the first create/list operation still need timing on a qualifying host.

### Platform clean-environment preflight on 17 December 2026

**Qualification pending.** Docs revision `0abb26891f47c354808c0b721c726d626a9370e3` pins Platform `7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8`, which pins Builds `16662436318d20a1ab01d7ab6e078b6fa5fdf7ba` and McpCli `2814add1a942589ca5f7fd7283e2b3b756466200`. The Platform-pinned catalog is `Props/Directory.Packages.props`, blob `c1ae004d9c754f7eeccaea5f27843501d311f98c`. The engineering host was an existing Linux x64 WSL environment with Docker Desktop 29.10.2, preinstalled tools and cached images. No launch timing was recorded.

Run it starts in VS Code on a clean local host or in a newly provisioned Codespace and targets the first successful call within 15 minutes. Try it starts on the newcomer’s own machine and targets readiness of all seven MVP modules and a McpCli create/list of the same project in the same tenant within 20 minutes. For each route, record all three independent unaided agent sessions at the same candidate and require two passes. Start at the documented page with empty package and image caches and no previous deployment. Record prerequisite acquisition, the fresh clone, and host changes through the result with synthetic tenant data. The proposed container features are Docker-in-Docker `4.1.3` and Python `1.8.1`. Both feature checks remain pending. [Clean-host trial protocol](../../docs/stranger-test.md)

| Component | Candidate declaration | Engineering observation |
| --- | --- | --- |
| Dev container and .NET SDK | `global.json` selects `11.0.100` with `latestPatch`. The architecture proposes `mcr.microsoft.com/devcontainers/dotnet:3.0.1-11.0-resolute`. The candidate has no committed dev-container configuration. | The proposed base image at `sha256:e1ad6d87ed91afc347d9efd214531268f0f83bace13a9309ccdf162dd2876bf5` returned SDK `11.0.100` on Linux x64. The image’s .NET major matches `global.json`. |
| ASP.NET Core | The Platform README requires runtime major `10`. | The engineering host already had `10.0.15`. The unmodified base image listed `11.0.0` only. In an ephemeral copy of the image, the Microsoft installer added `10.0.16` and a minimal `net10.0` app returned `10.0.16` over loopback HTTP. Candidate container provisioning of this prerequisite remains open. [Microsoft .NET installer](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-install-script) |
| Aspire | `apphost.cs`, `aspire.config.json` and the Builds catalog agree on `17.0.1`. The README still lists `17.0.0` for the CLI and the local orchestration packages. | The engineering host had CLI `17.0.0`. Installing the pinned `Aspire.Cli` `17.0.1` from NuGet into a disposable tool path returned `17.0.1+81f56a6b6c58135826723e0e84426b2c42efcfe6`. |
| Module tool | `.config/dotnet-tools.json` and `eng/builds-tool.lock.json` select `Hexalith.Builds.Module.Cli` `6.17.6`. | `dotnet tool restore` succeeded. The restored package matched the lock hash and `dotnet tool run hexalith-module --version` returned `6.17.6+b29ee6fa6279d52e9b873a539eea546121ec9fc1`. |
| Dapr CLI and runtime | The Platform Builds catalog selects CLI `1.19.1` and runtime `1.19.3`. The README installs the CLI, `daprd`, placement and scheduler under one `HEXALITH_DAPR_HOME`. | MSBuild resolved both pins from the candidate. All four Linux x64 archive checksums passed. `dapr --version` reported CLI `1.19.1` and runtime `1.19.3`, and `daprd --version` reported `1.19.3`. The run inherited the same absolute home used for installation. |
| McpCli | The Platform README identifies the same-run Debug DLL through `HXI010`. | The source pin is confirmed. The run stopped before it reported a McpCli DLL, so the loaded artifact identity and first call remain pending. |

The disposable HTTPS clone matched all 18 direct gitlinks with 191 nested gitlinks uninitialized. It used SDK `11.0.100` and initially empty NuGet package and HTTP caches. `dotnet restore apphost.cs` restored seven projects. The documented full-Platform command, `dotnet tool run hexalith-module -- run --manifest module/hexalith.module-manifest.v2.json`, exited `2` with `HXR015` when using the README’s Aspire CLI `17.0.0`. A retry on a separate disposable checkout of the same pins with Aspire `17.0.1` passed that version check and exited `2` with `HXR016`. The printed `dotnet restore apphost.cs` step had not installed the Linux x64 DCP and dashboard executables at `17.0.1` in the isolated NuGet cache.

`dotnet build apphost.cs -p:TreatWarningsAsErrors=true` succeeded. The two executables required an explicit restore of `Aspire.Hosting.Orchestration.linux-x64` and `Aspire.Dashboard.Sdk.linux-x64` at `17.0.1`. The diagnostic rerun passed prerequisites, then the full-Platform command exited `3` with `HXP020` before starting resources. The candidate’s local profile lacks the binding `eventstore/gateway/EventStore:OperationalStateStoreComponentPath` required by the pinned EventStore gateway declaration. A separate `aspire run --apphost apphost.cs --isolated --non-interactive` returned exit `134` with the same missing binding and reported partial developer-certificate trust. The host user’s NSS certificate database was modified during the direct run. The post-run inventory showed one localhost certificate issued before this trial, and the effective trust change remains unverified. Both routes stopped before the first call. The Platform and EventStore maintainers need to resolve the local binding and reconcile the printed Aspire setup with the pins before the first-call trial.

| Check still open | Owner and required evidence |
| --- | --- |
| VS Code Dev Containers | The candidate lacks `.devcontainer/devcontainer.json` and `.devcontainer.json`. The Dev Containers CLI `0.93.0` `read-configuration` preflight exited `1`. The Platform maintainer supplies the candidate configuration and documents required Docker privileges and developer-certificate trust. On a clean local host, record acquisition of Docker, VS Code and Dev Containers, workspace trust, successful post-create, and any host changes, including certificate-store writes. [VS Code Dev Containers](https://code.visualstudio.com/docs/devcontainers/containers) |
| GitHub Codespaces | Platform maintainer supplies the candidate configuration. A user with Codespaces access provisions a fresh Codespace at that revision and records the image, Docker privileges, dependencies and successful post-create. `gh codespace list --repo Hexalith/Hexalith.Platform --json name,state,repository` returned HTTP 404 and reported that the credential needs the `codespace` scope. [Create a Codespace](https://docs.github.com/en/codespaces/developing-in-a-codespace/creating-a-codespace-for-a-repository) |
| Supported agents and first call | Platform and Docs maintainers approve the agent tools, versions and models and supply the candidate quickstart prompt. Verify each supported agent’s path into the container on both hosts, starting before submodule initialization to confirm the reader can proceed without the contributor baseline. `AGENTS.md` still gives Aspire `17.0.0` and module tool `6.13.1`, Claude imports that file, and the Copilot entry point is absent. The Platform maintainer owns entry-point updates. Check that the prompt opens with `You are running a Hexalith quickstart.`, confines changes to the clone or container, and agrees with the manual setup command and expected first result. The pinned README leaves the newcomer call and prompt unspecified. Verify the first documented call with the same-run McpCli artifact. |
| Try it create/list | The pinned McpCli enrollment exposes four Projects reads and has no Projects write operation. Platform, Projects and McpCli maintainers need a candidate with an enrolled create operation before the trial can exercise the required synthetic create/list identity match. [Pinned McpCli enrollment](https://github.com/Hexalith/Hexalith.McpCli/blob/2814add1a942589ca5f7fd7283e2b3b756466200/README.md#L569) |

## Exposure review on 22 November 2026

**Docs is public.** On 22 November the project owner, acting as security maintainer, signed off on published Docs commit `98f268b5dc331766a39ac25e8c980c45a858a23a`. Its tree matches the head of PR #1, including all 19 gitlinks and 77 Docs planning entries. The overview, documentation standard and registry were accessible signed out. [Published revision](https://github.com/Hexalith/Hexalith.Docs/commit/98f268b5dc331766a39ac25e8c980c45a858a23a)

Engineering verified the public tips during the **12:08–12:09 UTC** check on 22 November. The inventory uses Docs at `6e184b5ef360dfebb242ecb66e4fd36d62897261`, all 19 gitlinks in that commit and the external FR-32 BmadSkills revision. These 21 trees contain **123,683 planning entries**. The fetched public `main` revisions contain **123,709**. At the BmadSkills revision, 53 original state files each have one backup. Those 106 files are counted separately. On 22 November the project owner approved the 106 BmadSkills files and the inventoried planning changes to remain public. The private disposition covers the BmadSkills revision in the table and the planning revisions recorded in Docs `6bf073afae5fb321414922a435bc5d57c852d303`. [Folder counts, changes since baseline and review procedure](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/exposure-review.md)

A 5 November settings snapshot recorded two targets with both controls disabled. On 22 November, engineering checked settings at 11:56 UTC and again after unsuccessful enablement requests at 12:18–12:19 UTC. Both controls remained unverified across all 22 targets.

| Repository | Docs inventory revision | Planning entries | Fetched public `main` | Planning entries on `main` |
| --- | --- | ---: | --- | ---: |
| Hexalith.AI.Tools | `87a738ceeba8975c0b087bc5ecee7dfbc14bf73c` | 0 | `06e486be2ced925b4494760254ac05af76cbb1f2` | 0 |
| Hexalith.Agents | `0d98305f91899a088ddad0b0a23a596453913274` | 11320 | `c586d2d43ed981797b249a73581fd97294073d74` | 11320 |
| Hexalith.BmadSkills | `c0b2171aa205ba2743413a7e61732a16762d4b8b` | 28 | Same revision | 28 |
| Hexalith.Builds | `27fe4d62ca1f3cce07a9f19e1e30b02cbaa51357` | 574 | Same revision | 574 |
| Hexalith.ChatBot | `cbff0bba2d9736f1a68b999c045a86b04013f30c` | 610 | `555183e984db2adca2175aa214f43d8cab53692e` | 610 |
| Hexalith.CiCd | `e3a5af309b5006ad30621e3a713ecb2d0033ea20` | 4757 | `9f7a56fd1e0de05f6b8a8789fba983c072ce3db6` | 4758 |
| Hexalith.Commons | `258f9d20e33bd0ae411cf8b3836a26a131f5b9ae` | 0 | `5f646d4e49279cca0d31ab577e91719c3ed7e434` | 0 |
| Hexalith.Conversations | `a252b7f6cc7f758a7d10bdc745caade0c77cabe1` | 944 | `6f446d536d621c45d13f0057a65e5f8ad6dea471` | 944 |
| Hexalith.EventStore | `2ca76828bf1b9e666b1ed309da4a96f7252290b2` | 847 | `8319318850530d756db5b8b7555d0b9f804361e9` | 850 |
| Hexalith.Folders | `d58d5d7a54f63f7223b972f22f11c58510a94119` | 11450 | `1c8da626f05b25b36dbc5813d68bc44da09a27f4` | 11450 |
| Hexalith.FrontComposer | `4cecae4e44a98ccd379c0327f258217c010046da` | 730 | `8199bcf7def7d9ddb39b1704429ba611d59fc08e` | 730 |
| Hexalith.McpCli | `fac167e6cf1703badf17d2f66780ffa0677d91f9` | 17955 | `91abf6df53a9f415e0c8be06e17aaf7c42ec55ac` | 17966 |
| Hexalith.Memories | `0eb509e87958f2bd27791351a4d262c604677076` | 1084 | `7f8da6e31fa23d1302972ea98f5c283eb3edc9c0` | 1085 |
| Hexalith.Parties | `1783bb2360b08c53276780987b1467c72fb6ba07` | 10028 | `cc691319b8ee622198f7d8d93a87f85a86b9fd8a` | 10029 |
| Hexalith.Platform | `0f6468edbb8efd4e47fb272286cb1bfd5baa3255` | 23165 | `b0124db4976acf354e164148859b59e9d6863e3c` | 23165 |
| Hexalith.PolymorphicSerializations | `c6d0dfce6dc4f9a0699a51f80baf021ba5ef5d60` | 0 | `99c2344f08d3e3560a891f79ab63f8722fa14e60` | 0 |
| Hexalith.Projects | `60747ce2183d5bf4e8df3f76b6a7ac8d179369eb` | 21536 | `8d6b11b12e60762f9bf2c1e7acd8d2d997a94e6d` | 21539 |
| Hexalith.Tenants | `1e6d2aa2be64771a96b0dbe84289e0bf88611311` | 3831 | `1161d9f356f62c9f7044d4c536a4653a37898212` | 3831 |
| Hexalith.Timesheets | `151fd37308eb08f942040c283209e7886ad954a6` | 5303 | Same revision | 5303 |
| Hexalith.Works | `cd617eb1edc6c51a1459eaa8967e8a5acde4745a` | 9444 | `f72c7832bafd5b8d502eafb140248b557a4e6714` | 9450 |
| Hexalith.Docs | `6e184b5ef360dfebb242ecb66e4fd36d62897261` | 77 | Same revision | 77 |
| Hexalith/.github | Controls only | — | — | — |

### GitHub protection verification on 17 December 2026

Engineering ran the automated GitHub settings verification from 18:41:49 to 18:42:53 UTC.

The check covered all 22 targets in the inventory, including `Hexalith/.github`. For each control, explicit values in GitHub’s `security_and_analysis` response verified the status on 21 targets. One result per control remained unverified. [GitHub repository settings API](https://docs.github.com/en/rest/repos/repos#get-a-repository)

| Control | Verified enabled | Verified disabled | Unverified |
| --- | ---: | ---: | ---: |
| Secret scanning | 19 | 2 | 1 |
| Push protection | 19 | 2 | 1 |

**Gate open.** Both controls must be verified enabled on all 22 targets. The dated repository-level evidence is in the private review record.

### Public branches beyond the Docs pins

At 08:59 UTC on 22 November, 16 of the 20 public `main` revisions matched the inventory at Docs `e56c1a9e082d8b97f715811f655d50c420fa2795`, including BmadSkills. The other four tips together added two planning paths and modified 20. At that check, those public changes and their intermediate versions awaited the security maintainer’s disposition. Across the observed public tips and private Docs, the two trees contain 123,683 entries.

| Repository | Observed public main | `_bmad/` | `_bmad-output/` | Added | Changed | Removed | History only |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hexalith.Agents | `0d98305f91899a088ddad0b0a23a596453913274` | 28 | 11292 | 2 | 8 | 0 | 0 |
| Hexalith.CiCd | `e3a5af309b5006ad30621e3a713ecb2d0033ea20` | 28 | 4729 | 0 | 3 | 0 | 0 |
| Hexalith.FrontComposer | `4cecae4e44a98ccd379c0327f258217c010046da` | 41 | 689 | 0 | 4 | 0 | 0 |
| Hexalith.Tenants | `1e6d2aa2be64771a96b0dbe84289e0bf88611311` | 44 | 3787 | 0 | 5 | 0 | 0 |

The 08:59 UTC inventory incorporated the EventStore, Folders and FrontComposer tips from the preceding inventory. At that point Docs contained 77 planning entries. Since Docs `f2061a2585601bebcd92dd5e69d5000c46717f01`, two planning files had been added and two modified. PR #1 then modified the exposure review, launch ledger and story record. The published merge retained all 77 paths and all 19 pins.

### Public revisions at the owner’s sign-off

At 11:35 UTC on 22 November, the published Docs tree and its 19 gitlinks matched the PR head. The BmadSkills revision also matched its earlier observation. Fourteen of the other public repositories advanced beyond the 08:59 UTC check. Across those fourteen, nine planning paths were added and 17 were modified. The comparison found zero removals and zero additional paths touched only in intermediate commits. The 21 public trees then contained 123,692 planning entries. The table compares each new public tip with its previous observation. The owner’s Docs sign-off covers the published Docs SHA and the pins it records.

| Repository | Public revision at 11:35 UTC | `_bmad/` | `_bmad-output/` | Added | Changed |
| --- | --- | ---: | ---: | ---: | ---: |
| Hexalith.AI.Tools | `06e486be2ced925b4494760254ac05af76cbb1f2` | 0 | 0 | 0 | 0 |
| Hexalith.Agents | `c586d2d43ed981797b249a73581fd97294073d74` | 28 | 11292 | 0 | 2 |
| Hexalith.ChatBot | `523dae0f44fded0738d68f019cc5ddedfb8f0456` | 37 | 573 | 0 | 0 |
| Hexalith.CiCd | `9f7a56fd1e0de05f6b8a8789fba983c072ce3db6` | 28 | 4730 | 1 | 0 |
| Hexalith.Commons | `5f646d4e49279cca0d31ab577e91719c3ed7e434` | 0 | 0 | 0 | 0 |
| Hexalith.Conversations | `6f446d536d621c45d13f0057a65e5f8ad6dea471` | 252 | 692 | 0 | 0 |
| Hexalith.EventStore | `10c716a4fa885a0c2a30574373e44944788560c8` | 43 | 806 | 2 | 1 |
| Hexalith.FrontComposer | `a79cc810fafbebcb392a413d24b99ffa70326d58` | 41 | 689 | 0 | 0 |
| Hexalith.McpCli | `4863f413803b8b789e360900f9fcfa6aca9fb024` | 27 | 17932 | 4 | 9 |
| Hexalith.Memories | `719820dbca5fb95e2f16f796b8a1124b2194d210` | 52 | 1033 | 1 | 4 |
| Hexalith.Parties | `382407df93d1b7da40cd624f9fe6c46e53f7ec06` | 44 | 9985 | 1 | 1 |
| Hexalith.PolymorphicSerializations | `99c2344f08d3e3560a891f79ab63f8722fa14e60` | 0 | 0 | 0 | 0 |
| Hexalith.Projects | `baf6fa066d973eb50bfbb2d53168146da01968d6` | 42 | 21494 | 0 | 0 |
| Hexalith.Works | `c7008797038c0967fde81fe3c190a25e9d712241` | 28 | 9416 | 0 | 0 |

### Post-publication reconciliation

Since the signed-off Docs revision, Docs changed three planning files and advanced the Agents, CiCd, FrontComposer and Tenants pins to the four revisions in the 08:59 UTC table. Across those four pin ranges, two planning entries were added and 20 changed. The five ranges had zero removals and zero history-only paths. The security maintainer’s recorded sign-off applies to `98f268b5dc331766a39ac25e8c980c45a858a23a`. The owner’s subsequent approval covers the changes inventoried in `6bf073afae5fb321414922a435bc5d57c852d303`. That commit changed three Docs planning records, retained the same 77 entries and preserved all 19 gitlinks.

At the fetched public tips, 17 repositories were ahead of the current Docs pins. Across those ranges, 26 planning entries were added and 89 changed, with zero removals and zero history-only paths. The following public tips advanced since the 11:35 UTC observation. Their new revisions and counts appear in the inventory above.

| Repository | Public revision in the preceding observation | `_bmad/` on main | `_bmad-output/` on main | Added | Changed | Removed | History only |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hexalith.ChatBot | `523dae0f44fded0738d68f019cc5ddedfb8f0456` | 37 | 573 | 0 | 4 | 0 | 0 |
| Hexalith.Docs | `98f268b5dc331766a39ac25e8c980c45a858a23a` | 29 | 48 | 0 | 3 | 0 | 0 |
| Hexalith.EventStore | `10c716a4fa885a0c2a30574373e44944788560c8` | 43 | 807 | 1 | 5 | 0 | 0 |
| Hexalith.Folders | `d58d5d7a54f63f7223b972f22f11c58510a94119` | 40 | 11410 | 0 | 2 | 0 | 0 |
| Hexalith.FrontComposer | `a79cc810fafbebcb392a413d24b99ffa70326d58` | 41 | 689 | 0 | 4 | 0 | 0 |
| Hexalith.McpCli | `4863f413803b8b789e360900f9fcfa6aca9fb024` | 27 | 17939 | 7 | 45 | 0 | 0 |
| Hexalith.Memories | `719820dbca5fb95e2f16f796b8a1124b2194d210` | 52 | 1033 | 0 | 4 | 0 | 0 |
| Hexalith.Parties | `382407df93d1b7da40cd624f9fe6c46e53f7ec06` | 44 | 9985 | 0 | 0 | 0 | 0 |
| Hexalith.Platform | `0f6468edbb8efd4e47fb272286cb1bfd5baa3255` | 26 | 23139 | 0 | 2 | 0 | 0 |
| Hexalith.Projects | `baf6fa066d973eb50bfbb2d53168146da01968d6` | 42 | 21497 | 3 | 4 | 0 | 0 |
| Hexalith.Tenants | `1e6d2aa2be64771a96b0dbe84289e0bf88611311` | 44 | 3787 | 0 | 1 | 0 | 0 |
| Hexalith.Works | `c7008797038c0967fde81fe3c190a25e9d712241` | 28 | 9422 | 6 | 6 | 0 | 0 |

## Exposure reconciliation on 18 December 2026

**Approved for the exact candidate only.** The [security disposition and final check](#security-disposition-and-final-check) cover the [18:38 UTC inventory](#protection-verification-at-1838-utc).

### Initial check at 12:45 UTC

From 12:45:15 to 12:45:28 UTC, engineering read GitHub settings for all 21 project repositories and the organization community repository. Each control required an explicit status. An unavailable setting counts as unverified.

| Control | Verified enabled | Verified disabled | Unverified |
| --- | ---: | ---: | ---: |
| Secret scanning | 19 | 2 | 1 |
| Push protection | 19 | 2 | 1 |

Engineering compared the owner-approved Docs revision `6bf073afae5fb321414922a435bc5d57c852d303` with committed Docs `ffeade53bf39e1a65408029cb216e7902940ead4`. All 19 gitlinks advanced. Each pinned inventory combines the corresponding Docs commit, its gitlinks and the approved external revision. The public comparison uses the November ledger’s public revisions, starting Docs at the approved commit, and the 21 public `main` tips observed from 12:45:29 to 12:45:38 UTC.

| Inventory | `_bmad` | `_bmad-output` | Total entries |
| --- | ---: | ---: | ---: |
| November approval with pins | 816 | 122,867 | 123,683 |
| December committed baseline with pins | 704 | 128,852 | 129,556 |
| November approval with public revisions | 816 | 122,893 | 123,709 |
| December observed public tips | 689 | 128,914 | 129,603 |

| Comparison | Revisions advanced | Added | Changed | Removed | History only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Approved pins and Docs to committed baseline | 20 | 23,140 | 274 | 17,267 | 457 |
| Approved public revisions to observed tips | 20 | 23,185 | 236 | 17,291 | 448 |
| Committed baseline to observed tips | 19 | 62 | 57 | 15 | 1,713 |

The ranges overlap. The last row isolates changes beyond the current pins. “History only” counts distinct paths touched between revisions that were unchanged or absent at both endpoints. Engineering separately confirmed 53 original state files paired one-to-one with 53 backups at the approved external revision. The November approvals stand for their original scope.

The owner-only December version record outside the checkout binds these totals to the reviewed revisions, folder counts and control evidence. Its SHA-256 over the compressed bytes is `b01daae01f31564e36c3b71f700c92bb80e993896543654745f2b0528b5ae65d`.

### Follow-up at 14:33 UTC

After checking the private record and live settings, engineering applied owner-authorized changes on two targets. From 14:33:05 to 14:33:16 UTC, independent authenticated GitHub reads covered all 22 targets.

| Control | Verified enabled | Verified disabled | Unverified |
| --- | ---: | ---: | ---: |
| Secret scanning | 21 | 0 | 1 |
| Push protection | 21 | 0 | 1 |

Engineering compared the 21 public `main` tips read from 14:33:18 to 14:33:26 UTC with the 12:45 UTC public inventory. Ten revisions advanced. Across 54 commits and 65 parent comparisons, engineering counted 26 added paths, 24 changed, zero removed and zero history-only paths. The two trees now contain **129,629 entries** (689 in `_bmad/` and 128,940 in `_bmad-output/`). The private follow-up record has SHA-256 `9211073901efb87ac99fe4664c8b27a4d271ce1af2e688fb82824d6937a71a16` over the compressed bytes.

### Public inventory cutoff at 14:38 UTC

Engineering rechecked all 21 public tips from 14:38:36 to 14:38:46 UTC. Five advanced since the 14:33 check. Across 11 commits and 14 parent comparisons, 10 paths changed at the endpoints and 23 more changed only in history. No paths were added or removed. The totals remained **689** in `_bmad/` and **128,940** in `_bmad-output/`. The compressed private record for this interval has SHA-256 `0aea28e95ac11d3293cb3d32087eced6c73bac575a00837af5d076b37c6e1d36`.

The local Docs candidate changes three planning records and retains all 19 gitlinks. Its pinned inventory remains **129,556 entries**. The private candidate record binds the final comparison to the exact commit outside the candidate.

The security maintainer must [review intervening versions](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/exposure-review.md#reconciliation-on-18-december-2026) immediately, including already-public material. Recheck all controls and reconcile any changes after the cutoff before sign-off. Once both controls are verified enabled on all 22 targets, the security maintainer records a dated disposition for the exact Docs SHA privately. The Docs maintainer must match that SHA immediately before changing visibility.

### Candidate recheck at 16:37 UTC

On 18 December 2026, engineering rechecked all 22 targets with authenticated GitHub reads from 16:37:05 to 16:37:20 UTC. The results matched the 16:34 UTC check.

| Control | Verified enabled | Verified disabled | Unverified |
| --- | ---: | ---: | ---: |
| Secret scanning | 21 | 0 | 1 |
| Push protection | 21 | 0 | 1 |

Engineering read all 21 public `main` tips from 16:37:20 to 16:37:31 UTC. Since the [14:38 UTC cutoff](#public-inventory-cutoff-at-1438-utc), 17 advanced. Across 83 commits and 100 parent comparisons, 23 planning paths were added, 19 changed and none were removed. Another 21 changed only in history. The public trees contain **129,652 entries** (689 in `_bmad/` and 128,963 in `_bmad-output/`).

Public Docs still matched the candidate’s parent. Engineering verified the candidate’s three changed planning records, all 19 unchanged gitlinks and **129,556 pinned entries**. This follow-up is outside the frozen commit. The private compressed record binds the exact candidate, public revisions, folder counts, versions and control checks to SHA-256 `516a618d7663a1269aa09baffce42a2c7b6dcabe6802d35b0e275e1ac6fb5385`.

The security maintainer must [review the intervening versions](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/exposure-review.md#candidate-recheck-at-1637-utc) and resolve the remaining verification with the organization owner. Refresh settings and public tips before disposition. A commit incorporating this follow-up requires a fresh comparison and its own disposition.

### Sign-off check at 18:27 UTC

On 18 December 2026, engineering rechecked all 22 targets from 18:27:34 to 18:27:46 UTC. For secret scanning and push protection separately, 21 were enabled, zero disabled and one unverified. The security maintainer’s disposition remains pending.

Engineering read all 21 public tips from 18:27:46 to 18:27:54 UTC. Since [16:37 UTC](#candidate-recheck-at-1637-utc), seven advanced across 22 commits and 23 parent comparisons. Six planning paths changed, with no additions, removals or history-only paths. The public total remained 129,652. The frozen Docs candidate and its 19 pins are unchanged. The updated private archive includes the intervening versions and has SHA-256 `14af5b8de97801635c0e8ace5d2861f9de1098c34157b378315b787b790e0a5b` over the compressed bytes.

### Protection verification at 18:38 UTC

On 18 December 2026, after the owner-authorized changes, engineering read each repository’s settings from 18:37:54 to 18:38:08 UTC. A separate paginated organization listing confirmed the same 22 identities and both effective values.

| Control | Verified enabled | Verified disabled | Unverified |
| --- | ---: | ---: | ---: |
| Secret scanning | 22 | 0 | 0 |
| Push protection | 22 | 0 | 0 |

Engineering read all 21 public `main` tips from 18:38:08 to 18:38:17 UTC. Since the [18:27 UTC check](#sign-off-check-at-1827-utc), one branch advanced by four commits. Four parent comparisons yielded one added planning path and four modified paths, with no removals or history-only paths. The public total reached **129,653 entries** (689 in `_bmad/` and 128,964 in `_bmad-output/`).

The frozen candidate still contains **129,556 entries** across the 21 inventoried revisions. Public Docs remained at its parent. The private archive binds the candidate, pins, public revisions, intervening versions and control evidence to SHA-256 `41cb85b3d0612f3bf95d9aba15829aaaa40359e1f543a6d1e7e595032c694a42` over the compressed bytes. These notes are outside the candidate. Follow the [private review procedure](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/exposure-review.md#recheck-and-close) before closing the gate.

### Security disposition and final check

On 18 December 2026 at 18:46:39 UTC, the security maintainer approved continued public visibility of the reviewed material and publication of Docs `51cf747a2f33f9d6f19cf5e180119d8575cb1855` only. The dated private decision binds that commit to the [18:38 UTC inventory digest](#protection-verification-at-1838-utc) and covers all 21 inventories, intervening versions and 53 state-file pairs.

Engineering verified both protections on all 22 repository identities from 18:46:56 to 18:47:11 UTC. All 21 public tips checked from 18:47:11 to 18:47:24 UTC matched the approved inventory. The candidate tree, parent and 19 gitlinks also matched. Public Docs remained at the candidate’s parent.

The Docs maintainer must match the publication SHA to the approved commit immediately before publication. These follow-up notes are outside that commit. Any different commit requires fresh reconciliation and a new disposition.

## Publication and release decisions

### Public catalog on 19 December 2026

The [owner review](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/maintainer-acceptance.md) covers 21 descriptions, all categories and the exact inventories at their recorded revisions. Folders and Projects each include the previously missing `EventStoreExtensions` package. The five confirmed empty sets exempt those revisions from package verification only.

The [committed catalog check and signed-out comparison](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/tickets/story-publish-the-standard-and-inventory-plan.md#committed-candidate-on-19-december-2026) passed for Docs `828438f1c91cfcfff8688b28bcd7dde74b7fe286`. At 07:33 UTC GitHub served that commit on all three Start here links. The registry, overview and standard matched the committed bytes.

**Immediate review required.** The [18 December security disposition](#security-disposition-and-final-check) covered only `51cf747a2f33f9d6f19cf5e180119d8575cb1855`. Across the three subsequent Docs commits through the observed revision, one planning path was added and four changed, with no removals or history-only paths. All 19 gitlinks stayed fixed. These counts cover Docs alone.

### Continued visibility review on 19 December 2026

Engineering verified secret scanning and push protection independently through authenticated GitHub settings reads from 07:52:02 to 07:52:06 UTC. Each control was enabled on 22 of 22 distinct targets, with zero disabled or unverified. All six December archive digests referenced above matched. The unchanged external revision retained 53 original and backup pairs.

From 07:52:06 to 07:52:09 UTC, 13 of the 21 public tips had advanced since the 18 December final check. Across 96 commits and 107 parent comparisons there were 23 added planning paths, 36 changed, one removed and zero additional paths changed only in history. The public trees held 689 entries in `_bmad/` and 128,986 in `_bmad-output/`. The separate comparison from the current pins to public tips overlaps this interval. The compressed private review record has SHA-256 `0fd1a7449a82f06539dc56a19e583aedf39a12e0b423794dca5c3f0abc901695`.

Both decisions were pending on 19 December. See the [subsequent Docs authorization](#continued-visibility-on-20-december-2026).

### Continued visibility on 20 December 2026

**Continued visibility approved for one revision.** The Docs authorization covers [Hexalith.Docs `ee4044af845a4cb8cfb6b44f30dc094c501bfcee`](https://github.com/Hexalith/Hexalith.Docs/commit/ee4044af845a4cb8cfb6b44f30dc094c501bfcee) only. Engineering rechecked public `main` at 18:19:44 UTC and recorded the authorization privately outside that commit. This ledger update and all later changes require separate reconciliation.

Engineering verified secret scanning and push protection independently through authenticated GitHub settings reads from 18:17:34 to 18:17:46 UTC. Each control was enabled on all 22 distinct targets, with zero disabled or unverified. All seven prior archive digests matched.

From 18:17:46 to 18:17:54 UTC, 20 of 21 public tips had advanced since the 19 December check. Across 425 commits and 488 parent comparisons, 139 planning paths were added, 89 changed, 20 removed and 378 changed only in history. Docs accounted for 15 commits and retained all 19 gitlinks. The compressed private inventory has SHA-256 `8f1819e77046792ac961ebe71f5e79730e082af8f8014985a727f2972a8da4da`.

At 18:32 UTC three public tips had advanced by seven commits and eight parent comparisons. Two planning paths were added and one changed. Docs remained at the authorized revision. The supplemental private inventory has SHA-256 `e8282df7f5101f0443b7d7ac7656ba37efbe83d5584e39c39b53f1cd786158e1`.

The security maintainer attested to private review of all 21 repositories and intervening versions through that inventory, completion of all required remediation and approval of the same Docs revision. Engineering independently verified both controls on all 22 targets from 18:32:50 to 18:33:02 UTC. All 21 public tips matched from 18:33:02 to 18:33:10 UTC. The separate private disposition recorded at 18:33:54 UTC covers 603 parent comparisons across the three review intervals. Its SHA-256 is `27d3690ff95ac495d0b7a1941f7fc4840b043af1a9796d94389e484a6cfff342`.

### Pilot checks on 19 December 2026

Both pinned pilot configurations select Builds v6.18.1 in warning mode. A separate local copy of that release's checker at `acefd8f54695ad722e0a339881a90906c9dc173d` reproduced the 14 December hosted findings on 19 December. The [serialization rehearsal](tickets/epic-establish-a-guide-hub-that-maintainers-can-publish/tickets/story-supply-authoring-materials-plan.md#pilot-migration-rehearsal) also verified the two local package READMEs and sample output.

| Pilot and source revision | Hosted warning evidence | Verified republishes |
| --- | --- | --- |
| Commons `43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716` | [Six length findings](https://github.com/Hexalith/Hexalith.Commons/actions/runs/49304737390/job/151706060030) | 0 of 12 |
| PolymorphicSerializations `d00a0423b021ad2999b6c91276d1e3cc4ec37230` | [One length finding](https://github.com/Hexalith/Hexalith.PolymorphicSerializations/actions/runs/49305623979/job/151709162663) | 0 of 2 |

Both pilots remain open under the [common Level 1 criteria](tickets/epic-migrate-the-two-package-pilots-then-the-remaining-repositories/epic-migrate-the-two-package-pilots-then-the-remaining-repositories.md#common-level-1-criteria). Docs and Builds need the 21-source warning calibration and paired link checks. Pilot maintainers must resolve findings or document permitted exceptions, review rendered pages and verify each first action. CiCd must promote each reviewed candidate and supply a passing hosted fail-mode run. Release owners must verify the release path and each stable archive and gallery page. The [November sample and archive results](#pilot-evidence-on-20-november-2026) carry no republish credit. The other 19 migrations wait for both pilots.

### Shared rule enforcement and 21-source calibration on 19 December 2026

Docs split `D-PLANNING` from `D-LOCATION` into a 16-rule catalog in `docs/documentation-standard.md` and extended `scripts/validate_registry.py --check-sources` (NFR-5) to verify every `D-*` ID across the Docs checker scripts, pinned Builds checker and pinned AI.Tools instructions. Docs added:

- `scripts/docs_paired_check.py` for offline paired registry checks, cross-repository link and GitHub heading-slug resolution over the 21 immutable pins (with optional `--org-repo-sha` / `--org-repo-path` for `Hexalith/.github`), JSONL `{repository, file, line, rule, level, hint}` output and exact-SHA `D-PLANNING` suppression enforcement (`D-BADGE` never suppressible).
- `scripts/live_link_check.py` and `.github/workflows/live-links.yml` (Mondays 06:00 UTC, `issues: write`, SHA-256-verified `lychee` v0.24.2) for deduplicated external URL / badge checks and weekly pin-drift reporting into a pinned Docs issue, isolated from per-commit CI.
- `.github/hexalith-docs.json` (`mode: warn`, `profile: hub`, `suppressions: []`) and `.github/workflows/documentation.yml` wired to run `docs_paired_check.py --repo Hexalith.Docs --mode warn` alongside an isolated `docs-check` job pinned to Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`) in warning mode.

The offline [21-repository D-PLANNING calibration](tickets/epic-keep-documentation-accurate-through-ci-and-release/calibration-21-repos.md) scanned all 21 pinned source revisions (111 checked pages) and recorded **812 findings** (`811 true-positive`, `0 false-positive`, `1 pinned-sha`). Five repositories with checked pages were clean (`Hexalith.AI.Tools`, `Hexalith.Agents`, `Hexalith.Commons`, `Hexalith.Docs`, `Hexalith.PolymorphicSerializations`), one repository (`Hexalith.BmadSkills`) had 0 checked pages at its pinned revision, and 15 repositories contained unmigrated planning references or raw prose commit hashes.

PR #2 merged at `eb79ae9e6e65811f2d86b3ed0e6eedf649c79250` with both hosted Docs workflow jobs passing (`Documentation registry` and `Documentation check` in `warn` mode, [run 50471655565](https://github.com/Hexalith/Hexalith.Docs/actions/runs/50471655565)). On 19 December 2026, the project owner re-confirmed `Hexalith.Docs`'s 0-package inventory at `eb79ae9e6e65811f2d86b3ed0e6eedf649c79250`.

| Cross-repository handoff / open gate | Owner | Remaining deliverable |
| --- | --- | --- |
| Checker `level`, page profiles, `D-PLANNING`, suppressions and offline self-link resolver | `Hexalith.Builds` | Extend `Github/lib/docs_check.py` and release a tag beyond `v6.18.1`; Docs then bumps the `documentation.yml` pin from `acefd8f54695ad722e0a339881a90906c9dc173d`. |
| Managed module suppression rendering and Builds pin delivery | `Hexalith.CiCd` | Amend `hexalith-ci.json` schema/renderer for documentation suppressions and deliver the updated Builds tag to the 17 managed modules. |
| Standalone caller configs and `Hexalith/.github` pin | `Hexalith.BmadSkills`, `Hexalith/.github` | Commit `.github/hexalith-docs.json` and caller workflows pinned to the released Builds checker; supply an immutable `Hexalith/.github` SHA once organization community files publish. |
| Hosted CI execution and EventStore ≤ 2-minute CI budget (NFR-7) | Docs / Builds / CiCd / EventStore | Verify hosted Docs workflow runs after merge and measure EventStore hosted docs-check timing after `Builds`/`CiCd` delivery (unmeasured locally). |

**Preserved PRD owner reconciliations (open):** FR-41 (Python stdlib checker without `markdownlint-cli2` and registry checks owned by Docs CI), FR-45 (checkout-only per-commit module checks paired with offline pinned Docs cross-repo checks plus migration/weekly live-link checks versus literal every-run internal links), and FR-46 (managed suppressions in CiCd setup `hexalith-ci.json` and caller suppressions in `.github/hexalith-docs.json`) remain open pending PRD owner ratification.

### Package sample and republish verification on 19 December 2026

Docs delivered its slice of package-sample and republishing verification (Story 2.2) while preserving honest launch status at **0 of 103 packages verified** and **0 of 21 repositories accepted**:

- Generalized `scripts/verify_published_readmes.py` from the two pilots to all 16 confirmed publishers (103 package IDs, 19 `projectReadmes`, rejecting pending inventories and non-publishers). Defaults to offline Git revision reads at each publisher's `ownerConfirmation.sourceRevision`, supports `--revision <tag-or-sha>` for release tags, `--working-tree` opt-in, offline `--local-feed <dir>` `.nupkg` verification without network access, structured `--json` per-ID evidence and candidate ledger receipts with an explicit NFR-2 rendered-page inspection reminder, and advisory route notes for `Hexalith.Builds` (Story 3.5) and `Hexalith.McpCli` (Story 3.14 hold).
- Added `scripts/verify_readme_samples.py` implementing AD-9 sample-fence validation (`"Use the package"`, `## Usage`, `--section`, consecutive `csharp` blocks followed directly by one non-prompt `text` block), shared `.nupkg` nuspec README verification, and isolated temporary-feed `dotnet` pack/restore/build/run (`<clear />` `NuGet.Config`, private `--packages` cache, SDK-major TFM from `global.json`, and line-by-line stdout comparison).
- Registered both `scripts/verify_published_readmes.py` and `scripts/verify_readme_samples.py` in `scripts/registry_sources.py` (`DOCS_CHECKERS`, `CATALOG`) for NFR-5 16-rule catalog parity, added offline `unittest` suites, and updated `docs/development.md`.

| Cross-repository handoff / open gate | Owner | Remaining deliverable |
| --- | --- | --- |
| Stage-3 README-sample CI step and `docs(readme)` release selector | `Hexalith.Builds` | Add the native AD-9 README-sample step to reusable `ci.yml` stage 3 (gated by `readmeSamples`) and ship the AD-11 `docs(readme)` patch release selector. |
| `readmeSamples` knob rendering, commit-lint rule and Builds delivery | `Hexalith.CiCd` | Render `readmeSamples` explicitly in `hexalith-ci.json`, amend commit lint to ban planning IDs in commit subjects/scopes (AD-11), and deliver the updated Builds release tag to the 17 managed modules. |
| Pilot hook cleanup and owner release commit approval | `Hexalith.Commons`, `Hexalith.PolymorphicSerializations` | Retain pilot hook sample scripts until the AD-9 Builds release ships, then remove hook sample steps; obtain owner approval for the single `docs(readme)` release commit after candidate review. |
| Qualifying Builds release and HTTPS receipt (Story 3.5) | `Hexalith.Builds` | Include migrated READMEs for `Hexalith.Builds.Evidence.Cli` and `Hexalith.Builds.Module.Cli` in the next qualifying Builds release and verify the HTTPS publication receipt separately. |
| Paired Platform / McpCli publisher hold (Story 3.14) | `Hexalith.Platform`, `Hexalith.McpCli` | Reconcile the current paired McpCli publisher workflow with Platform AD-11 and identify one authorized publisher and one release receipt per stable ID before authorizing a docs-triggered McpCli republish. |
| Live republish verification and rendered gallery review (NFR-2) | Release owners / maintainers | After each actual republish, run `verify_published_readmes.py --module <name> --revision <tag> --version <ver>`, visually inspect rendered GitHub and NuGet.org package pages and links for every package ID, and only then record verified credit in the ledger table. |

### Trustworthy signals and agent rules on 19 December 2026

Docs delivered its slice of trustworthy signals and agent-rule verification (Story 2.3) while preserving honest launch status at **0 of 21 repositories accepted**, **0 of 103 packages verified**, **FR-40 open**, and **Gate 7 open**:

- Extended `scripts/docs_paired_check.py` to enforce the 5-badge root README limit, allowed badge hosts/types (ignoring non-badge diagrams/demos), GitHub `badge.svg` and `img.shields.io` CI workflow default-branch `push` traceability (requiring `ci.yml` for `CiCd`-managed modules), stable NuGet version and license traceability, SonarQube Cloud metric (`alert_status`, `coverage`) plus admitted workflow gating (`sonarsource/` or `sonarscanner`/`sonar-scanner`), non-suppressible `D-BADGE`, `D-IDENTITY` `"business module"` ↔ `"domain module"` vocabulary mapping (`report`), and `D-PROMPT`/`D-QUICKSTART` quickstart prompt and `Run it` checks (`Hexalith.Docs` passes with 0 findings).
- Added standalone `scripts/verify_agent_rules.py` (registered in `scripts/registry_sources.py` `DOCS_CHECKERS` and `CATALOG` for NFR-5 16-rule parity) for offline 3-way normalized entry-point parity (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`), `hexalith-cicd` marker stripping, identical vs divergent `bmad:context` handling, canonical `Hexalith.AI.Tools` baseline comparison, AD-12 quickstart-exception verification, pinned `Hexalith.AI.Tools` `<= 100`-line documentation-rules checks, and 21-repository Markdown audit generation.
- Updated `docs/overview.md` and `docs/documentation-standard.md` with the explicit `"business module"` ↔ `"domain module"` mapping and all three synchronized agent entry points, aligned `templates/quickstart-prompts.md` fence prose (`text` fence) with `scripts/verify_readme_samples.py`, and documented the new CLI commands in `docs/development.md`.

The offline [21-repository signals and agent-rules baseline audit](tickets/epic-keep-documentation-accurate-through-ci-and-release/signals-and-agents-audit-21-repos.md) at Docs `c31a2a0a20b029eb7ccaefb4fb021051cbdcf872` (pinned `Hexalith.AI.Tools` `7a3614d04561da0da044d9b26eff6011333880e7`, 16-rule catalog) recorded:

- **Badges & Sonar (FR-38, FR-39, FR-40, AD-17):** 36 badge images across 5 repositories yielding **42 `D-BADGE` fail findings** across 4 repositories (`Hexalith.Builds`: 1, `Hexalith.Commons`: 13, `Hexalith.EventStore`: 2, `Hexalith.PolymorphicSerializations`: 26; `Hexalith.Tenants`: 0). **0 of 21** repositories run an admitted Sonar workflow step (including legacy `sonarKey` holders `Hexalith.Commons` and `Hexalith.PolymorphicSerializations`), so **FR-40 remains open**.
- **Public vocabulary & prompts (FR-50, FR-63, NFR-9):** **17 `D-IDENTITY` report findings** for unmapped `"domain module"` phrasing on checked pages across 7 repositories; **0 `D-PROMPT` / `Run it` findings** across the 21 pins (`Hexalith.Docs`: 0 findings).
- **Agent entry points & AI.Tools rules (FR-47, FR-48, FR-49, AD-12):** **18 of 21** repositories have all 3 entry-point files (`Hexalith.BmadSkills` 0/3, `Hexalith.CiCd` 1/3, `Hexalith.Platform` 2/3), **11 of 21** achieve 3-way normalized parity, **8 of 21** carry identical 3-way `bmad:context` blocks (report-only; 9 divergent), **1 of 21** (`Hexalith.AI.Tools`) matches its canonical baseline, **0 of 21** include the AD-12 quickstart exception, and pinned `Hexalith.AI.Tools` has no documentation-rules file yet (**136 total findings**: 127 fail, 9 report; `Hexalith.Docs`: 4 fail, 1 report; **Gate 7 remains open**).

| Cross-repository handoff / open gate | Owner | Remaining deliverable |
| --- | --- | --- |
| Shared documentation rules and quickstart exception | `Hexalith.Docs` maintainer | On 24 December 2026 the Docs maintainer authorized pinning [AI.Tools PR #6](https://github.com/Hexalith/Hexalith.AI.Tools/pull/6) at `37d6c3dcd2ee7a4fdb60f5e6fc214cd920c8c361`. The 87-line file covers all 16 rules and the terminology mapping. The shared entry points include the quickstart exception. The pin change resets the AI.Tools inventory to pending. [Clean verification](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-publish-shared-documentation-rules-and-quickstart-exception-plan.md#committed-verification-on-24-december-2026) at Docs `de617171dd387fd112b413ffc7fdb303c1cf1496` passed both checks with one identical-context advisory in Docs. |
| Shared Sonar analysis and guard protection | `Hexalith.CiCd` | **25 December 2026 · Scope decided, delivery pending.** The [owner retained FR-40](tickets/epic-keep-documentation-accurate-through-ci-and-release/epic-keep-documentation-accurate-through-ci-and-release.md#notes). Amend CiCd AD-7, AD-12, AD-14 and AD-21. Verify live quality gate and coverage on `main` for each in-scope .NET repository. Neither legacy key proves analysis. Protect agent entry points and dev container files. |
| Synchronized 3-way entry points and legacy badge cleanup | Module owners / maintainers (`Hexalith.Docs`, `Hexalith.Builds`, `Hexalith.BmadSkills`, `Hexalith.CiCd`, `Hexalith.Platform`, and managed modules) | Install the updated canonical text across `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md` (reconciling `bmad:context` under AD-12 before enabling fail-mode parity CI) and clean up legacy disallowed/Sonar badges during Epic 3 migrations. |

### Shared CI and pilots on 31 December 2026

**Track A delivered.** The Builds patch (2.13), [guard requalification (2.10)](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md) and [Story 2.14 receipts](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-add-pr-title-edit-trigger-and-deliver-qualified-builds-guard-in-cicd-result.md) supersede the 26 December guard hold. On 27 December [CiCd #47](https://github.com/Hexalith/Hexalith.CiCd/pull/47) merged at `1aaebf1e`. [Delivery 52100711777](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52100711777) replaced withheld Builds v6.24.1–v6.24.3 with qualified v6.24.5 (`0818c1c0`) across 13/13 registered modules. All passed Stage 1 with matching local and hosted warnings. The [edited-title probe](https://github.com/Hexalith/Hexalith.AI.Tools/actions/runs/52104094487) rejected the invalid title before restore. Later product failures remain separate.

**Current pins.** The 13 delivered refs now point to [CiCd `9e144d5b`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52948569195). The pinned CI workflows and configurations match all 13 renders at that revision. They retain the edited trigger and select Builds v6.27.1 (`2d3665a6`), `docs: warn`, `readmeSamples: false` and no suppressions. Docs directly pins CiCd `33d284fc` and Builds `7aba23eb`. The standalone documentation workflows select [v6.25.0 in CiCd](https://github.com/Hexalith/Hexalith.CiCd/blob/33d284fc629d55a2d4e1b0f397afad559a03a40d/.github/workflows/documentation.yml) and [v6.23.3 in Docs](../../.github/workflows/documentation.yml). Guard delivery gives no fail-mode, package or Sonar credit.

**Next engineering priority — [Story 2.11](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-prove-shared-sonar-analysis-in-builds-result.md).** On 31 December the maintainer approved CiCd AD-7, AD-12, AD-14 and AD-21 and authorized isolated Sonar access for Builds qualification only. The [CiCd policy commit](https://github.com/Hexalith/Hexalith.CiCd/commit/ff5c6608540294088950095d6ddd189cf745fcb6) is on `docs/builds-sonar-qualification` pending integration. Hold scanner work until the organization maintainer verifies the single Builds project, rules out competing automatic analysis and confirms the isolated access path. The pinned audit detects no admitted Sonar step in 21 repositories. Require one trusted Builds main analysis with matching commit, CI run, analysis URL, quality gate and coverage, then release the caller for [Docs verification (2.12)](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-verify-reusable-sonar-callers-in-docs.md).

[Story 2.7](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md) remains blocked on that work. Recheck the guard on the selected scanner release, complete managed enrollment and delivery, register ChatBot, Platform, Projects and Timesheets (13 of 17 registered), coordinate the native sample transition with pilot owners, admit the `docs(readme)` release policy and verify authorized Docs adoption.

**Neither pilot is accepted.** [Commons `432ecf52`](https://github.com/Hexalith/Hexalith.Commons/actions/runs/52951516509) (0 of 12) and [PolymorphicSerializations `83799d3b`](https://github.com/Hexalith/Hexalith.PolymorphicSerializations/actions/runs/52952196709) (0 of 2) passed push CI in warning mode. Both await 2.7, renewed inventories, [Level 1 review](#pilot-checks-on-19-december-2026), hosted fail-mode passes and verified republishes. The other 19 migrations wait for both pilots.

### Shared Builds Sonar qualification on 2 January 2027

**Track B · Step 1 qualified ([Story 2.11](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-prove-shared-sonar-analysis-in-builds-result.md)).** After the maintainer adopted [Secretless OIDC via reusable `sonar.yml`](tickets/epic-keep-documentation-accurate-through-ci-and-release/decision-record-sonar-free-plan-auth/decision-record-sonar-free-plan-auth.md), `Hexalith.CiCd` merged the six Builds-only policy amendments (AD-7, AD-10, AD-12, AD-14, AD-20, AD-21) on `main` at [`25d77a05`](https://github.com/Hexalith/Hexalith.CiCd/commit/25d77a05a892fe0776863536dadb6c022cafc573) (Delivery [`53269670006`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/53269670006), Evidence [`53269669990`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/53269669990), and Documentation [`53269670038`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/53269670038) passed; managed enrollment unchanged), and the organization maintainer confirmed all five non-secret AD-21 admin preconditions in `hexalith-a` (unique `Hexalith_Hexalith.Builds` `main` binding, Automatic Analysis disabled, Secretless analysis for GitHub Actions enabled, 90-minute ephemeral token lifetime observed live in `165018055241`, and legacy pilot projects held; legacy org secret `SONAR_TOKEN` excludes Builds and CiCd).

`Hexalith.Builds` released [`v6.28.1`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.28.1) at [`53d21932`](https://github.com/Hexalith/Hexalith.Builds/commit/53d21932f6253cf6ce6c85e779bed23add91091d) ([Release run 53290850490](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53290850490), `success`). Trusted `main` push [CI run 53283741040](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040) (`run_attempt: 1`, `success`, `0` artifacts, `ci.yml` unchanged) ran the isolated Sonar job [165018055241](https://github.com/Hexalith/Hexalith.Builds/actions/runs/53283741040/job/165018055241) once (26m 27s) and recorded sole matching analysis `efde630e-4909-48ce-91b0-196fc759f0a2` at [`Hexalith_Hexalith.Builds`](https://sonarcloud.io/dashboard?id=Hexalith_Hexalith.Builds&branch=main) with Quality Gate `ERROR` (red gate, exit `0`) and Coverage `25.0%`. Builds' `Github/lib/tests/test_ci_sonar.py` suite passed `15/15` tests covering fork/un-enabled non-credit skip, identity mismatch, red-gate exit `0`, scanner/CE error and timeout fail-closed behavior, same-SHA retry deduplication, and token-free config/env scrubbing.

- **Handoff to [Story 2.12](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-verify-reusable-sonar-callers-in-docs.md):** `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml@v6.28.1` (`53d21932`), required inputs `organization`, `project-key`, `solution`, optional `sonar-region`, `job-timeout-minutes`, `enabled`, zero outputs/secrets, caller permissions `contents: read` and `id-token: write`.
- **Open gates unchanged:** **0 of 21** repositories accepted for Level 1, **0 of 103** packages verified, `Hexalith.Builds` `sonarKey` remains `null` in `docs/module-registry.json`, Builds README shows no Sonar badges, **FR-40 remains open** for managed modules pending Story 2.12 and [Story 2.7](tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-docs-knobs-suppressions-commit-lint-ban-and-sonar-de.md), and Docs submodule pins remain unchanged.

### Organization checks on 31 December 2026

**Local candidate only.** The [community page review](tickets/epic-publish-the-organization-entry-point/tickets/story-publish-community-and-organization-pages-result.md) covers 21 confirmed descriptions and categories, one registered development guide and the shared files. The links use only the [approved Docs revision](#continued-visibility-on-20-december-2026). Signed out, the organization still showed popular repositories and the community repository remained empty. The private reporting check across 63 public repositories did not pass. No settings, archive decisions, launch gates or visibility approvals changed.

### Launch checkpoints

**1 January 2027 · No-Go.** The launch maintainer approved deferral under [PRD §8.4](prd-docs-2026-11-09/prd-docs-2026-11-09.md#84-rollout-sequence-and-decision-points) at the [rescheduled review](initiative-docs.md#notes). Move the December launch target to January 2027 at the earliest. No replacement date is confirmed. [Nine of ten gates remain open](#launch-gates-on-31-december-2026). **Zero gates waived.** Final launch acceptance remains withheld. Keep the Try it link, outside trial and announcement on hold.

**Checkpoint evidence.** The [1 January recheck](#checkpoint-verification) confirmed that neither pilot has acceptance evidence and both forecasts remain incomplete. The current [Platform revision](https://github.com/Hexalith/Hexalith.Platform/tree/f82b0a1c53e9224183223114d0c526cfff5d5687) still lacks a dev container. Its [McpCli pin](https://github.com/Hexalith/Hexalith.McpCli/blob/8d809ab4d20ee57191063f199406d223d37145f1/tools/inventory-coverage/v1/projects-approved.json) and [McpCli main at recheck](https://github.com/Hexalith/Hexalith.McpCli/blob/93ec72a2ccff20fe032502a209d750bced1c43af/tools/inventory-coverage/v1/projects-approved.json) both list four Projects queries and no create operation. The seven-module, same-tenant create/list journey remains unproven.

**15 December 2026 · Try it qualification missed.** No passing agent set by the checkpoint. The [17 December preflight](#platform-clean-environment-preflight-on-17-december-2026) stopped before the first call. The fixed 20-minute target stands.

**D-2 at the Docs pins.** [Platform `39bd1513`](https://github.com/Hexalith/Hexalith.Platform/tree/39bd15134c42c078ceacfea55f05c0286c969fee) still lacks a dev container. Its [Projects pin](https://github.com/Hexalith/Hexalith.Projects/blob/16f07307fe64ba6f1ac37169c188a3d108575aa9/src/Hexalith.Projects.Contracts/Commands/CreateProject.cs) defines a create command, but its [McpCli pin](https://github.com/Hexalith/Hexalith.McpCli/blob/7409a8b5b95130b6cad9e9f80235da65495c8be8/tools/inventory-coverage/v1/projects-approved.json) approves four queries including list and no create. The corresponding files match Docs’ direct pins (`120b6b6e`, `8d809ab4`). The three owners still owe one clean candidate demonstrating seven healthy modules, approved tenant-scoped creation through McpCli and retrieval of that project in the same tenant by command and prompt.

| Capacity forecast | Outstanding at 1 January | Deadline comparison |
| --- | --- | --- |
| Publisher releases and per-ID verification | **Incomplete.** 16 known publishers, 0 of 103 proposed IDs verified, plus three unknown counts. Include the two Builds tools in a qualifying release. Resolve [paired McpCli publication](#package-sample-and-republish-verification-on-19-december-2026) before republishing. | No finish date. All releases and verifications must finish **before** the Platform maintainer’s confirmed stabilization start. |
| Level 1 migrations | **Incomplete.** 0 of 21 accepted, including [both pilots](#shared-ci-and-pilots-on-31-december-2026). | No finish date. All 21 must finish **by** the launch maintainer’s confirmed launch date. |

The 10 December stabilization assumption and December launch target are historical. Neither replacement deadline is confirmed. Both forecasts lack complete inventories, measured pilot review, release and per-ID verification rates, and owner working days adjusted for holidays and shared reviewers. CI durations cannot substitute for throughput.

**Next review trigger.** Reconvene when both pilots have acceptance receipts, the Platform, Projects and McpCli owners demonstrate D-2, and all 21 inventories, rates, calendars and confirmed deadlines support both comparisons. Re-run the forecast on the then-current pins and reassess every gate. If evidence still falls short, move the target again. Waive no gates.

### Launch gates on 19 December 2026

The [earlier audit](https://github.com/Hexalith/Hexalith.Docs/blob/0b73abefeb433b4d35ce43d1576e302fe280e1e5/_bmad-output/initiative-docs/launch-ledger.md#launch-gates-on-19-december-2026) retains the historical evidence. Use the current audit below for the checkpoint.

### Launch gates on 31 December 2026

[PRD §8.3](prd-docs-2026-11-09/prd-docs-2026-11-09.md#83-launch-gate) requires all ten conditions. Nine remain open. Gate 8 has current access evidence. No gate is waived and no launch approval follows.

| Gate | Evidence and remaining check |
| --- | --- |
| 1. Outside Try it trial | **Open.** No eligible tester, backup, predeclared path or pass recorded. Hold the [outside trial](#outside-trial-and-announcement) until both agent sets pass and the link is live. |
| 2. Level 1 | **Open.** [0 of 21 accepted](#documentation-launch-ledger). Require current inventory, dated reviewer, readability and mandatory rule review, applicable first results and release evidence, passing pinned Docs and hosted fail-mode runs for each accepted source. [Current CI and pilots](#shared-ci-and-pilots-on-31-december-2026). |
| 3. Timed quickstarts | **Open.** [No qualifying timings](#first-run-results). Record calibration and latest [clean agent sets](../../docs/stranger-test.md) for every published block. Require 2 of 3 unaided passes per route, including prerequisites. Package and tool targets are 5 minutes, Run it 15. Platform also needs its separate 20-minute Try it set. |
| 4. Republished packages | **Open.** [0 of 103 proposed IDs verified](#inventory-reconciliation-on-31-december-2026). Confirm all inventories. For every approved ID record the intended latest listed stable release, tagged source, nuspec-selected README match and rendered NuGet page and link review. |
| 5. Organization front door | **Open.** Signed out, [the organization page](https://github.com/Hexalith) showed popular repositories and no Try it link. The [local profile](#organization-checks-on-31-december-2026) awaits publication and maintainer selection of in-scope pins. Verify signed out again with the qualified link. |
| 6. Community and reporting | **Open.** Signed out, [Hexalith/.github](https://github.com/Hexalith/.github) was public and empty. Publish the community files and templates, verify inheritance without overrides across all 21 and enable and verify private vulnerability reporting on every public repository. The organization-wide check did not pass. |
| 7. Agent rules | **Open.** [AI.Tools rules](https://github.com/Hexalith/Hexalith.AI.Tools/blob/89df993206bf4894d29a8f92754ded94b46b474e/hexalith-docs-instructions.md) exist. The [pinned audit](#checkpoint-verification) found all three entry points in 18 of 21, parity in 11, canonical text and quickstart exception only in AI.Tools and Docs. Verify reachability through every entry point in fresh clones. |
| 8. Public Docs and overview | **Access verified.** Signed out, [Docs](https://github.com/Hexalith/Hexalith.Docs) and all three Start here destinations returned HTTP 200 at `0b73abef`. README, [overview](https://github.com/Hexalith/Hexalith.Docs/blob/main/docs/overview.md), registry and standard matched local bytes. [Continued visibility approval](#continued-visibility-on-20-december-2026) covers only `ee4044af`. See gate 10. |
| 9. Kubernetes | **Open.** No [Story 4.2](tickets/epic-prove-that-a-newcomer-can-use-hexalith/tickets/tickets.toml) receipt for one fresh independent agent following only the local-cluster how-to unaided and obtaining the documented McpCli result. Untimed. |
| 10. Exposure and archives | **Open.** [Prior sign-off](#continued-visibility-on-20-december-2026) excludes later changes. Secret scanning and push protection were enabled on all 22 targets at recheck. Reconcile all intervening revisions privately, including the [BmadSkills review scope](#exposure-review-on-22-november-2026), and obtain fresh security disposition. The organization maintainer must record and apply every archive decision, including explicit keeps. |

### Checkpoint verification

On 1 January 2027, `python3 scripts/validate_registry.py --check-sources --forecast` in the full-history Docs checkout at `6b0e50f7` with local community work returned 19 pending inventories, three unknown package counts, 16 publishers and 103 known IDs awaiting verification, and 21 open migrations. [Commons](https://github.com/Hexalith/Hexalith.Commons/blob/21f410e9a4f42d2c23f5a3c51412e7beae6deae8/.github/hexalith-ci.json) and [PolymorphicSerializations](https://github.com/Hexalith/Hexalith.PolymorphicSerializations/blob/e400ea60cd052f3516be4fe8838a8a53a0349d51/.github/hexalith-ci.json) still selected warning mode. Signed out, Docs and its three Start here destinations returned HTTP 200. The organization still showed popular repositories without a Try it link, and the community repository remained empty. The [31 December audit](#launch-gates-on-31-december-2026) stands. No new approval for exposure, publication or launch follows.

On 31 December at `0b73abef`, `python3 scripts/verify_agent_rules.py --mode warn --audit-report <report-path>` found 121 fail-level and 8 report findings across 21 pins. Warning mode exits successfully with these findings. Signed-out HTTP and Chrome checks covered the organization, community repository, Docs and its three Start here destinations. The rendered Docs README, overview and standard had descriptive links and no embedded images or video. Read-only GitHub checks covered delivery refs, hosted runs, private reporting and both secret scanning and push protection. Keep repository-specific security findings private.

### Outside trial and announcement

1. Keep Platform’s Run it block, the Try it link and “deploys in minutes” claims withheld. In [Story 4.2](tickets/epic-prove-that-a-newcomer-can-use-hexalith/tickets/tickets.toml), use the same immutable Platform README for both sets. Predeclare tool, version and model, run each exact prompt in three fresh sessions and require two passes each. Time the first call at ≤15 minutes and the seven-module same-tenant create/list at ≤20 minutes. Requalify changed instructions before publication.
2. After both passes and the live link, confirm two outside testers who have never run Hexalith or worked on its code. Declare command or prompt before the run. Time the primary tester unaided from the live organization page on their own clean machine through the same create/list result in ≤20 minutes. [Record by role](../../docs/stranger-test.md#record-the-outcome) with no secrets and an issue for every friction item. On failure, fix issues, requalify the agent route and run the backup tester afresh.
3. No profile demo was present. A demo is optional. Remove or repair any demo over 30 seconds, showing outdated UI or missing a text alternative. Full signed-out accessibility review remains open across launch surfaces. Verify descriptive links, alt text and text equivalents for informational images.
4. Immediately before announcement, spot-check the organization, live Try it link, Docs Start here links and one republished NuGet page signed out. Only the launch maintainer may record dated final acceptance after all ten linked receipts and accessibility checks pass. Withhold announcement until then.
