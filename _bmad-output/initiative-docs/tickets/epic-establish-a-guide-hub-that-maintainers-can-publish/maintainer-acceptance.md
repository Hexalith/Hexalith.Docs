# Story 1.2 · Maintainer review of the 21 repositories

**18 December 2026 · Owner review complete for all 21 repositories.** The maintainer approved the descriptions, categories and package scope without exceptions, then explicitly affirmed authority and approval for all 21 inventories, including the five empty sets and the external BmadSkills revision. The approval applies to the [exact IDs and source revisions below](#exact-package-ids-and-readmes). It grants no release or publication authority.

The maintainer confirmed the reviewed values after Docs proposal commit `e1e621340fb80cdd38761f0910e87db2f8822a9b`. Under AD-16, only a maintainer commit records these confirmations. The [publication gate](#maintainer-recording-steps) remains open.

The reviewed [registry](../../../../docs/module-registry.json) with the agreed wording and categories had SHA-256 `2224dde69eb6b3edfd0f72412f407d0f58a9eb83986ec261201dd78944fe1c01`. Adding the 21 proposed `packages.ownerConfirmation` records gives SHA-256 `f245475d3302c4887b3214f2c264bdab91172b2fde246d5d9181d9118b0033bf`. The registry with only the 59 status changes below has SHA-256 `013f0e7dd6e35bec18d56b68728c01a6644febca66f9bb30a3b0116ed42bfca2`. All package IDs, source revisions, descriptions, categories and badge keys match the proposal.

| Decision | Owner-approved scope | Prepared for the maintainer commit |
| --- | --- | --- |
| 21 descriptions | Retain 13 sentences and use the eight [wording changes](#wording-changes) below. | 21 descriptions confirmed. |
| 17 categories | Retain 12 proposals and fill five blanks. With the four existing classifications, the split is 9 business and 12 technical. | 17 category confirmations added. |
| 16 nonempty inventories | Keep **103 exact IDs**, up from 101 at the Docs baseline. Prioritize [Commons](#commons) (12) and [PolymorphicSerializations](#polymorphicserializations) (2). | 16 sets confirmed, zero verified republishes. |
| Five empty inventories | AI.Tools, BmadSkills, CiCd, Docs and Platform each have an approved `[]` at the revision listed below. | Five package exemptions recorded. |
| Acceptance and publication | The owner approved the inventory and catalog. | Security review and publication authorization remain separate. |

## Consolidated review

Category labels describe the registry **before this review**. **Selected** marks a formerly blank category, **proposed** marks an existing proposal and **existing** marks a prior confirmation. The table preserves the recommendations as reviewed. Each **edit** links to the comparison. Repository links lead to the evidence for that row.

Package names use the repository as a prefix. **Base** means the exact repository name. For example, **Base, Client** for Agents means `Hexalith.Agents` and `Hexalith.Agents.Client`. The [package list](#exact-package-ids-and-readmes) gives every full ID. **0** denotes an owner-approved empty set at the listed revision.

| Repository | Approved description | Category · review status | Approved NuGet inventory | Decision or follow-up |
| --- | --- | --- | --- | --- |
| [Hexalith.AI.Tools](#aitools) | Shared instructions and workflows guide AI coding agents working on Hexalith repositories. | technical · proposed | **0** | Shared instructions and automation have no NuGet IDs. |
| [Hexalith.Agents](#agents) | Agents lets teams configure AI agents, control access to models and review proposed replies. [Edit](#wording-changes) | business · **selected** | **6** · Base, Client, Contracts, EventStore, Testing, UI | The module owns agent setup, model access and reply approval. |
| [Hexalith.BmadSkills](#bmadskills) | BmadSkills provides BMAD workflows for creating, extending and migrating Hexalith modules. [Edit](#wording-changes) | technical · proposed | **0** | External revision and empty set approved. Evaluation fixtures are excluded. |
| [Hexalith.Builds](#builds) | Builds supplies shared build tools, package configuration and release workflows for Hexalith modules. | technical · proposed | **2** · Evidence.Cli, Module.Cli | Check both tool IDs against the release receipt. Keep the module tool as primary. |
| [Hexalith.ChatBot](#chatbot) | ChatBot links incoming email to projects and lets reviewers correct those links. [Edit](#wording-changes) | business · **selected** | **3** · Client, Contracts, Testing | Review the email workflow and the three IDs separately from release readiness. |
| [Hexalith.CiCd](#cicd) | CiCd delivers and maintains CI and release policy for participating Hexalith repositories. | technical · existing | **0** | Workflow delivery has no NuGet IDs. Downstream packages belong to their modules. |
| [Hexalith.Commons](#commons) | Commons provides reusable .NET utilities for strings, identifiers, configuration and other shared concerns. | technical · proposed | **12** · Base, Aspire, Configurations, Diagnostics, Http, Metadatas, Publication, Serialization, ServiceDefaults, StringEncoders, TenantAccess, UniqueIds | Review all 12 pilot IDs, including six project README overrides. |
| [Hexalith.Conversations](#conversations) | Conversations manages messages, participants and retention rules for each tenant. [Edit](#wording-changes) | business · **selected** | **5** · Base, Client, Contracts, EventStoreExtensions, Testing | The module owns conversation records and governance. Contracts has its own README. |
| [Hexalith.Docs](#docs) | Hexalith Docs explains how the modules fit together and how to write and check their documentation. | technical · existing | **0** | The guide hub has no NuGet IDs. Record the reviewed revision later if package inputs stay unchanged. |
| [Hexalith.EventStore](#eventstore) | EventStore provides the event-sourced runtime and SDK used by Hexalith modules. | technical · proposed | **14** · Admin.Abstractions, Admin.Cli, Admin.Server, Aspire, Client, Contracts, DomainService, Gateway, RestApi.Generators, Server, ServiceDefaults, SignalR, Testing, Testing.Integration | Keep Admin.Cli in the 14. Check legacy notice coverage before republishing. |
| [Hexalith.Folders](#folders) | Folders lets teams organize files, link repositories and control access within a tenant. [Edit](#wording-changes) | business · **selected** | **6** · Base, Aspire, Client, Contracts, EventStoreExtensions, Testing | Include EventStoreExtensions. Exclude Cli and ServiceDefaults from this release set. |
| [Hexalith.FrontComposer](#frontcomposer) | FrontComposer generates Blazor forms and views from annotated .NET types. [Edit](#wording-changes) | technical · proposed | **8** · Cli, Contracts, Contracts.UI, Mcp, Schema, Shell, SourceTools, Testing | Keep all eight, including Cli and Mcp. Distinguish local developer tooling from legacy operations during migration. |
| [Hexalith.McpCli](#mcpcli) | McpCli exposes registered Hexalith operations to command-line users and MCP clients. | technical · existing | **2** · Base, Abstractions | Keep the shared tool and Abstractions. The tool is the primary package. |
| [Hexalith.Memories](#memories) | Memories stores and retrieves tenant-scoped knowledge for Hexalith applications. | technical · existing | **10** · Aspire, Cli, Client.Rest, Contracts, EventStore, EventStoreExtensions, Mcp, Redis, ServiceDefaults, Telemetry | Keep Cli and Mcp in the ten. All ten have project READMEs. |
| [Hexalith.Parties](#parties) | Parties manages the people and organizations represented in a tenant. | business · proposed | **11** · AdminPortal, Aspire, Authentication, Client, ConsumerPortal, Contracts, EventStoreExtensions, Picker, Projections, Security, Testing | Retain the eleven release targets. Exclude the separate UI project. |
| [Hexalith.Platform](#platform) | Platform composes Hexalith modules and their infrastructure into local environments. | technical · **selected** | **0** | The approved empty set excludes Custody and Identity. |
| [Hexalith.PolymorphicSerializations](#polymorphicserializations) | PolymorphicSerializations adds type-aware JSON serialization and source generation to .NET applications. | technical · proposed | **2** · Base, CodeGenerators | Review both pilot IDs. Both use the root README. |
| [Hexalith.Projects](#projects) | Projects provides tenant-scoped project workspaces for Hexalith applications. | business · proposed | **6** · Base, Client, Contracts, EventStoreExtensions, ServiceDefaults, Testing | Include EventStoreExtensions as the sixth ID. Both new extension packages use root READMEs. |
| [Hexalith.Tenants](#tenants) | Tenants manages tenant identities and tenant lifecycle operations. | business · proposed | **5** · Aspire, Client, Contracts, Server, Testing | Review the five release targets, including Server. Tenant roles and lifecycle drive the category. |
| [Hexalith.Timesheets](#timesheets) | Timesheets helps teams record, submit and approve time entries. [Edit](#wording-changes) | business · proposed | **6** · Client, Contracts, Projections, ReadModels, Server, Testing | Review the six targets, including separate ReadModels and Projections packages. |
| [Hexalith.Works](#works) | Works tracks work items from creation through completion within a tenant. [Edit](#wording-changes) | business · proposed | **5** · Contracts, Projections, Reactor, Server, Testing | Include Testing from the tests directory. Its project is in the manifest. |

## Wording changes

The other 13 sentences are unchanged. Each proposed sentence fits the [identity rule](../../../../docs/documentation-standard.md) of one sentence and at most 120 characters. After formal confirmation, use the same sentence in the README, About and profile.

| Repository | Previous proposal | Agreed replacement | Reason |
| --- | --- | --- | --- |
| Agents | Agents manages AI provider catalogs and tenant access to providers. | Agents lets teams configure AI agents, control access to models and review proposed replies. | The contracts cover agent configuration and reply approval as well as providers. |
| BmadSkills | BmadSkills distributes authoring workflows for BMAD users. | BmadSkills provides BMAD workflows for creating, extending and migrating Hexalith modules. | The external tree contains module creation, extension and migration workflows. |
| ChatBot | ChatBot provides contracts and clients for conversational access to Hexalith. | ChatBot links incoming email to projects and lets reviewers correct those links. | The README describes mailbox intake, association review and corrections. Generic conversational access misses the main task. |
| Conversations | Conversations provides contracts and services for managing conversations within a tenant. | Conversations manages messages, participants and retention rules for each tenant. | The project context assigns records and governance to this module. |
| Folders | Folders organizes tenant content into a hierarchy of folders. | Folders lets teams organize files, link repositories and control access within a tenant. | The contracts show folder permissions and repository bindings. They give stronger evidence than the hierarchy claim. |
| FrontComposer | FrontComposer combines module interfaces into a shared Blazor application. | FrontComposer generates Blazor forms and views from annotated .NET types. | The README leads with form and view generation. The original describes only the shared shell. |
| Timesheets | Timesheets records time entries within a tenant. | Timesheets helps teams record, submit and approve time entries. | Submission and approval distinguish this workflow from time capture alone. |
| Works | Works manages work records and their lifecycle within a tenant. | Works tracks work items from creation through completion within a tenant. | The contracts name work items and define creation and completion. |

## Five category choices

The [overview](../../../../docs/overview.md) distinguishes ownership of business rules from shared technical capabilities. The following sources support the agreed choices.

- **Agents → business.** The [Platform guide][src1] groups Agents with the business services it hosts. Agents owns [creation][src2], [tenant model access][src3] and [reply approval][src4]. Provider integration alone would understate that role.
- **ChatBot → business.** The [mailbox workflow][src5] and [email association command][src6] assign project decisions to ChatBot. The [release metadata][src7] lists three packages and still reports open release gates.
- **Conversations → business.** Its [ownership statement][src8] assigns conversation records, retention and redaction evidence to the module. It defines [participant][src9] and [message][src10] operations.
- **Folders → business.** Its contracts define commands to [grant access][src11], [bind a folder to a repository][src12] and [archive a folder][src13]. Those rules support the business classification.
- **Platform → technical.** The [Aspire AppHost][src14] composes services and infrastructure for several modules. That is the shared hosting role described in its [README][src1].

## Inventory decisions

1. **Start with the pilots.** Review the 12 Commons and two PolymorphicSerializations IDs below against their pinned sources. Keep both at zero verified republishes. Earlier pilot runs in the ledger are separate from release and gallery evidence.
2. **Include both approved additions.** The Folders and Projects release manifests each list six packages. The Docs baseline listed five each. The proposal commit added both `EventStoreExtensions` IDs with no removals. Both projects use the repository README.
3. **Use the approved release boundaries.** The [Folders packer][src15] follows its [manifest contract][src16]. [Hexalith.Folders.Cli][src17] and [Hexalith.Folders.ServiceDefaults][src18] declare packability outside that list. [Hexalith.Parties.UI][src19] also declares packability, while the [Parties packer][src20] and manifest agree on eleven other IDs. The approved sets contain six and eleven IDs respectively. If separate publishing evidence changes either set, renew the approval.
4. **Preserve legacy coverage.** Keep manifest-listed compatibility IDs in scope, including EventStore.Admin.Cli, FrontComposer.Mcp, Memories.Cli and Memories.Mcp. Use an obsolescence notice for frozen surfaces and direct readers to McpCli. Check the named local developer-tool exception for FrontComposer.Cli separately. Do not infer publication from a CLI or MCP project name.
5. **Preserve the five approved empty sets.** AI.Tools supplies contributor instructions, CiCd manages workflows and Docs supplies the guide hub. Platform hosts modules. Its [Hexalith.Platform.Custody][src21] and [Hexalith.Platform.Identity][src22] project files omit an explicit `IsPackable` setting. Neither appears in the approved inventory. The owner explicitly approved BmadSkills external source `c0b2171aa205ba2743413a7e61732a16762d4b8b` **and** the exact set `[]`. Repeat the source audit and obtain fresh approval for any replacement revision.
6. **Record only actual owner decisions.** Each inventory needs a full source revision and the exact IDs, including an explicit empty array where applicable. Renew approval if the set or source changes, even when the count stays the same. For Docs, record the reviewed commit in a later revision with unchanged package inputs. Only an owner-approved empty set makes package verification inapplicable. A pending set keeps the migration and forecast open.

## Exact package IDs and READMEs

The Docs baseline is `51cf747a2f33f9d6f19cf5e180119d8575cb1855`. The registry snapshot presented for review had SHA-256 `a86a9d786635650d642fca7f4d8f405b018e261286ee2befe0a199d2e079b70d`. The sources below are the 19 direct gitlinks at that baseline, its own tree and the approved external BmadSkills revision. The source links identify Git objects checked locally. Remote availability of these links was outside this review.

The 103 package links point to project files. **19** use a project README and **84** fall back to a root README. Primary package choices are the registry proposals. No package is credited as republished. The owner approved each complete set at the revision shown.

### AI.Tools

[Source tree][src23] `7a3614d04561da0da044d9b26eff6011333880e7` · [README][src24] · [Contributor guidance][src25]

Owner approved `[]` at this revision. Package verification is inapplicable at this revision.

### Agents

[Source tree][src26] `423076ab60bd143cff32272e155f016274e75b1c` · [README][src27] · [eng/release-packages.json][src28]

| Package ID (6) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Agents][src29] | [Root][src27] | Primary proposal |
| [Hexalith.Agents.Client][src30] | [Root][src27] | — |
| [Hexalith.Agents.Contracts][src31] | [Root][src27] | — |
| [Hexalith.Agents.EventStore][src32] | [Root][src27] | — |
| [Hexalith.Agents.Testing][src33] | [Root][src27] | — |
| [Hexalith.Agents.UI][src34] | [Root][src27] | — |

### BmadSkills

[Source tree][src35] `c0b2171aa205ba2743413a7e61732a16762d4b8b` · [Workflow directories][src36]

Owner approved `[]` at this revision. Package verification is inapplicable at this revision.

### Builds

[Source tree][src37] `94e0d13a358b8e945fd20245eb46043a36fbde36` · [README][src38] · [Builds 6.3.1 receipt](https://github.com/Hexalith/Hexalith.Builds/releases/download/v6.3.1/hexalith-package-publication.v1.json) · [Tool projects][src39]

| Package ID (2) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Builds.Evidence.Cli][src40] | [Root][src38] | — |
| [Hexalith.Builds.Module.Cli][src41] | [Root][src38] | Primary proposal |

### ChatBot

[Source tree][src42] `a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1` · [README][src5] · [src][src43]

| Package ID (3) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.ChatBot.Client][src44] | [Root][src5] | — |
| [Hexalith.ChatBot.Contracts][src45] | [Root][src5] | Primary proposal |
| [Hexalith.ChatBot.Testing][src46] | [Root][src5] | — |

### CiCd

[Source tree][src47] `e559db1ac9fe8cc275b3c85261497257fd8ac8e4` · [README][src48] · [Workflows][src49]

Owner approved `[]` at this revision. Package verification is inapplicable at this revision.

### Commons

[Source tree][src50] `43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716` · [README][src51] · [src/libraries][src52]

| Package ID (12) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Commons][src54] | [Project][src53] | Primary proposal |
| [Hexalith.Commons.Aspire][src55] | [Root][src51] | — |
| [Hexalith.Commons.Configurations][src57] | [Project][src56] | — |
| [Hexalith.Commons.Diagnostics][src58] | [Root][src51] | — |
| [Hexalith.Commons.Http][src60] | [Project][src59] | — |
| [Hexalith.Commons.Metadatas][src62] | [Project][src61] | — |
| [Hexalith.Commons.Publication][src63] | [Root][src51] | — |
| [Hexalith.Commons.Serialization][src64] | [Root][src51] | — |
| [Hexalith.Commons.ServiceDefaults][src65] | [Root][src51] | — |
| [Hexalith.Commons.StringEncoders][src67] | [Project][src66] | — |
| [Hexalith.Commons.TenantAccess][src68] | [Root][src51] | — |
| [Hexalith.Commons.UniqueIds][src70] | [Project][src69] | — |

### Conversations

[Source tree][src71] `cb6e54665b737b36cc07a91fda9cdadc1dfa135e` · [README][src72] · [tools/release-packages.json][src73]

| Package ID (5) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Conversations][src74] | [Root][src72] | Primary proposal |
| [Hexalith.Conversations.Client][src75] | [Root][src72] | — |
| [Hexalith.Conversations.Contracts][src77] | [Project][src76] | — |
| [Hexalith.Conversations.EventStoreExtensions][src78] | [Root][src72] | — |
| [Hexalith.Conversations.Testing][src79] | [Root][src72] | — |

### Docs

[Source tree][src80] `51cf747a2f33f9d6f19cf5e180119d8575cb1855` · [README][src81] · [Documentation checks][src82]

Owner approved `[]` at this revision. Package verification is inapplicable at this revision.

### EventStore

[Source tree][src83] `a4790079368b969986f846cf5bb7742aa775b676` · [README][src84] · [tools/release-packages.json][src85]

| Package ID (14) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.EventStore.Admin.Abstractions][src86] | [Root][src84] | — |
| [Hexalith.EventStore.Admin.Cli][src87] | [Root][src84] | — |
| [Hexalith.EventStore.Admin.Server][src88] | [Root][src84] | — |
| [Hexalith.EventStore.Aspire][src89] | [Root][src84] | — |
| [Hexalith.EventStore.Client][src90] | [Root][src84] | — |
| [Hexalith.EventStore.Contracts][src91] | [Root][src84] | Primary proposal |
| [Hexalith.EventStore.DomainService][src92] | [Root][src84] | — |
| [Hexalith.EventStore.Gateway][src93] | [Root][src84] | — |
| [Hexalith.EventStore.RestApi.Generators][src94] | [Root][src84] | — |
| [Hexalith.EventStore.Server][src95] | [Root][src84] | — |
| [Hexalith.EventStore.ServiceDefaults][src96] | [Root][src84] | — |
| [Hexalith.EventStore.SignalR][src97] | [Root][src84] | — |
| [Hexalith.EventStore.Testing][src98] | [Root][src84] | — |
| [Hexalith.EventStore.Testing.Integration][src99] | [Root][src84] | — |

### Folders

[Source tree][src100] `6c01fad3700336f55f53cb979e557488dc4a2079` · [README][src101] · [tools/release-packages.json][src102]

| Package ID (6) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Folders][src103] | [Root][src101] | Primary proposal |
| [Hexalith.Folders.Aspire][src104] | [Root][src101] | — |
| [Hexalith.Folders.Client][src105] | [Root][src101] | — |
| [Hexalith.Folders.Contracts][src106] | [Root][src101] | — |
| [Hexalith.Folders.EventStoreExtensions][src107] | [Root][src101] | **Addition** |
| [Hexalith.Folders.Testing][src108] | [Root][src101] | — |

### FrontComposer

[Source tree][src109] `bd07c121e3f8e97a8a600ddbd600132ed340a5a2` · [README][src110] · [tools/release-packages.json][src111]

| Package ID (8) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.FrontComposer.Cli][src113] | [Project][src112] | — |
| [Hexalith.FrontComposer.Contracts][src114] | [Root][src110] | Primary proposal |
| [Hexalith.FrontComposer.Contracts.UI][src115] | [Root][src110] | — |
| [Hexalith.FrontComposer.Mcp][src116] | [Root][src110] | — |
| [Hexalith.FrontComposer.Schema][src117] | [Root][src110] | — |
| [Hexalith.FrontComposer.Shell][src118] | [Root][src110] | — |
| [Hexalith.FrontComposer.SourceTools][src119] | [Root][src110] | — |
| [Hexalith.FrontComposer.Testing][src121] | [Project][src120] | — |

### McpCli

[Source tree][src122] `881daa6fd9e1a5262f64569c3cf18f0b8aa475bd` · [README][src123] · [tools/release-packages.json][src124]

| Package ID (2) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.McpCli][src125] | [Root][src123] | Primary proposal |
| [Hexalith.McpCli.Abstractions][src126] | [Root][src123] | — |

### Memories

[Source tree][src127] `ec5e505b574b55356d3a66bf34e29c38ab5a8ee9` · [README][src128] · [tools/release-packages.json][src129]

| Package ID (10) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Memories.Aspire][src131] | [Project][src130] | — |
| [Hexalith.Memories.Cli][src133] | [Project][src132] | — |
| [Hexalith.Memories.Client.Rest][src135] | [Project][src134] | — |
| [Hexalith.Memories.Contracts][src137] | [Project][src136] | Primary proposal |
| [Hexalith.Memories.EventStore][src139] | [Project][src138] | — |
| [Hexalith.Memories.EventStoreExtensions][src141] | [Project][src140] | — |
| [Hexalith.Memories.Mcp][src143] | [Project][src142] | — |
| [Hexalith.Memories.Redis][src145] | [Project][src144] | — |
| [Hexalith.Memories.ServiceDefaults][src147] | [Project][src146] | — |
| [Hexalith.Memories.Telemetry][src149] | [Project][src148] | — |

### Parties

[Source tree][src150] `4bc70be73b57ff629cdcb706697cf618de2bfba5` · [README][src151] · [tools/release-packages.json][src152]

| Package ID (11) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Parties.AdminPortal][src153] | [Root][src151] | — |
| [Hexalith.Parties.Aspire][src154] | [Root][src151] | — |
| [Hexalith.Parties.Authentication][src155] | [Root][src151] | — |
| [Hexalith.Parties.Client][src156] | [Root][src151] | — |
| [Hexalith.Parties.ConsumerPortal][src157] | [Root][src151] | — |
| [Hexalith.Parties.Contracts][src158] | [Root][src151] | Primary proposal |
| [Hexalith.Parties.EventStoreExtensions][src159] | [Root][src151] | — |
| [Hexalith.Parties.Picker][src160] | [Root][src151] | — |
| [Hexalith.Parties.Projections][src161] | [Root][src151] | — |
| [Hexalith.Parties.Security][src162] | [Root][src151] | — |
| [Hexalith.Parties.Testing][src163] | [Root][src151] | — |

### Platform

[Source tree][src164] `7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8` · [README][src1] · [Host projects][src165]

Owner approved `[]` at this revision. Package verification is inapplicable at this revision.

### PolymorphicSerializations

[Source tree][src166] `d00a0423b021ad2999b6c91276d1e3cc4ec37230` · [README][src167] · [src/libraries][src168]

| Package ID (2) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.PolymorphicSerializations][src169] | [Root][src167] | Primary proposal |
| [Hexalith.PolymorphicSerializations.CodeGenerators][src170] | [Root][src167] | — |

### Projects

[Source tree][src171] `fa955a4591973150a86a8727ed65249548a4a2cb` · [README][src172] · [tools/release-packages.json][src173]

| Package ID (6) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Projects][src174] | [Root][src172] | Primary proposal |
| [Hexalith.Projects.Client][src175] | [Root][src172] | — |
| [Hexalith.Projects.Contracts][src176] | [Root][src172] | — |
| [Hexalith.Projects.EventStoreExtensions][src177] | [Root][src172] | **Addition** |
| [Hexalith.Projects.ServiceDefaults][src178] | [Root][src172] | — |
| [Hexalith.Projects.Testing][src179] | [Root][src172] | — |

### Tenants

[Source tree][src180] `2869dcfea89010304ff77849d8c0820fed9d552e` · [README][src181] · [tools/release-packages.json][src182]

| Package ID (5) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Tenants.Aspire][src183] | [Root][src181] | — |
| [Hexalith.Tenants.Client][src184] | [Root][src181] | — |
| [Hexalith.Tenants.Contracts][src185] | [Root][src181] | Primary proposal |
| [Hexalith.Tenants.Server][src186] | [Root][src181] | — |
| [Hexalith.Tenants.Testing][src187] | [Root][src181] | — |

### Timesheets

[Source tree][src188] `6109e1619ea0dde2af65853b4ed5c95da8299713` · [README][src189] · [tools/release-packages.json][src190] · [Time approval][src191]

| Package ID (6) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Timesheets.Client][src192] | [Root][src189] | — |
| [Hexalith.Timesheets.Contracts][src193] | [Root][src189] | Primary proposal |
| [Hexalith.Timesheets.Projections][src194] | [Root][src189] | — |
| [Hexalith.Timesheets.ReadModels][src195] | [Root][src189] | — |
| [Hexalith.Timesheets.Server][src196] | [Root][src189] | — |
| [Hexalith.Timesheets.Testing][src197] | [Root][src189] | — |

### Works

[Source tree][src198] `a6095e4eb9c459729a55b3a1724bddd18c4f3481` · [README][src199] · [tools/release-packages.json][src200] · [Work completion][src201]

| Package ID (5) | Selected README | Review note |
| --- | --- | --- |
| [Hexalith.Works.Contracts][src202] | [Root][src199] | Primary proposal |
| [Hexalith.Works.Projections][src203] | [Root][src199] | — |
| [Hexalith.Works.Reactor][src204] | [Root][src199] | — |
| [Hexalith.Works.Server][src205] | [Root][src199] | — |
| [Hexalith.Works.Testing][src206] | [Root][src199] | — |

## Checks and remaining gates

The results and validator limits below describe the 18 December review. The [follow-up verification](tickets/story-publish-the-standard-and-inventory-plan.md#follow-up-verification-on-19-december-2026) covers the revised validator. It treats this working tree as a preview and requires a committed candidate for the catalog check.

The [decision rules](../../architecture-docs-2026-11-11/architecture-docs-2026-11-11.md) and [maintainer instructions](../../../../docs/development.md) govern the registry and ledger. The catalog gate reads recorded confirmations from the registry.

- Offline, pinned-source and catalog checks passed for all 21 rows in the working tree. All 35 tests and `git diff --check` passed. The visible rule table contains 15 unique IDs.
- The approved scope contains five exemptions, 103 IDs awaiting verification across 16 repositories and 21 open migrations. All 21 inventories are resolved at their recorded source revisions.
- The [signed-out recheck](tickets/story-publish-the-standard-and-inventory-plan.md#acceptance-evidence-on-18-december-2026) found the 103-ID proposal on public main. The security maintainer must review continued visibility of that revision now. The confirmed registry still needs its own security disposition and signed-out verification.

### Validator limits found during review

The additional checks below support this specific inventory. Address the validator limits before relying on automated acceptance for later revisions.

| Check | Finding | Evidence for this snapshot |
| --- | --- | --- |
| Docs approval history | [Offline validation](../../../../scripts/validate_registry.py#L161) trusts the recorded Docs revision. If package inputs change while an old approval remains, a history-aware check can disagree. | Docs approval covers the baseline listed above. Use the source and forecast checks with history and remove stale evidence when inputs change. |
| Instruction coverage | [Instruction discovery](../../../../scripts/registry_sources.py#L182) scans the AI.Tools root and misses `.github/copilot-instructions.md`. | The five root instruction files and the separately inspected Copilot entry contain no documentation rule IDs. |
| Package ownership | [Path comparison](../../../../scripts/registry_sources.py#L148) accepted a synthetic pair of swapped package directories. | Checked each of the 19 project README parent names against the package ID of its actual project. All matched. |
| Visible rule table | [Rule parsing](../../../../scripts/validate_registry.py#L23) accepted a sample table inside a fence or HTML comment. | The current standard places its table in ordinary Markdown. |

### Maintainer recording steps

1. **Docs maintainer.** Commit only the [registry](../../../../docs/module-registry.json), [launch ledger](../../launch-ledger.md), this review and the [open story](tickets/story-publish-the-standard-and-inventory-plan.md). Freeze that commit. Run `run-with-temp python3 scripts/validate_registry.py --check-sources --check-catalog --forecast` again on it. The 19 gitlinks and Docs package inputs are unchanged since the baseline. Renew inventory approval if an approved source or package set changes.
2. **Security maintainer.** The [previous disposition](../../launch-ledger.md#security-disposition-and-final-check) covers only `51cf747a2f33f9d6f19cf5e180119d8575cb1855`. Follow the [private review procedure](exposure-review.md#recheck-and-close) for the proposal and the frozen commit. Reconcile both planning folders through every intervening revision and parent, all 19 pins and all 21 public tips. Verify secret scanning and push protection independently on all 22 targets. Record the review, any remediation and the dated disposition for the exact SHA privately outside the candidate.
3. **Docs maintainer.** Obtain separate publication authorization. Immediately before publication, recheck the approved inventory, protections and public tips and match the publication SHA to the signed-off SHA. A different commit requires fresh reconciliation and disposition. After publication, follow all three Start here links signed out and verify the overview, standard and 103-ID registry against that commit. Record the served revision and results in later evidence.

[src1]: https://github.com/Hexalith/Hexalith.Platform/blob/7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8/README.md
[src2]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.Contracts/Agent/Commands/CreateAgent.cs
[src3]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.Contracts/ProviderCatalog/Commands/SetTenantProviderModelEnablement.cs
[src4]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.Contracts/AgentInteraction/Commands/ApproveProposedAgentReply.cs
[src5]: https://github.com/Hexalith/Hexalith.ChatBot/blob/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/README.md
[src6]: https://github.com/Hexalith/Hexalith.ChatBot/blob/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/src/Hexalith.ChatBot.Contracts/Commands/AssociateEmailToProject.cs
[src7]: https://github.com/Hexalith/Hexalith.ChatBot/blob/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/release-metadata.json
[src8]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/PROJECT_CONTEXT.md
[src9]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.Contracts/Commands/AddParticipantCommand.cs
[src10]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.Contracts/Commands/AppendMessageCommand.cs
[src11]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Contracts/Commands/GrantFolderAccess.cs
[src12]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Contracts/Commands/CreateRepositoryBackedFolder.cs
[src13]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Contracts/Commands/ArchiveFolder.cs
[src14]: https://github.com/Hexalith/Hexalith.Platform/blob/7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8/apphost.cs
[src15]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/scripts/pack-release-packages.py
[src16]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/scripts/release_package_contract.py
[src17]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Cli/Hexalith.Folders.Cli.csproj
[src18]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.ServiceDefaults/Hexalith.Folders.ServiceDefaults.csproj
[src19]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.UI/Hexalith.Parties.UI.csproj
[src20]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/scripts/pack-release-packages.py
[src21]: https://github.com/Hexalith/Hexalith.Platform/blob/7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8/src/Hexalith.Platform.Custody/Hexalith.Platform.Custody.csproj
[src22]: https://github.com/Hexalith/Hexalith.Platform/blob/7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8/src/Hexalith.Platform.Identity/Hexalith.Platform.Identity.csproj
[src23]: https://github.com/Hexalith/Hexalith.AI.Tools/tree/7a3614d04561da0da044d9b26eff6011333880e7
[src24]: https://github.com/Hexalith/Hexalith.AI.Tools/blob/7a3614d04561da0da044d9b26eff6011333880e7/README.md
[src25]: https://github.com/Hexalith/Hexalith.AI.Tools/blob/7a3614d04561da0da044d9b26eff6011333880e7/hexalith-llm-instructions.md
[src26]: https://github.com/Hexalith/Hexalith.Agents/tree/423076ab60bd143cff32272e155f016274e75b1c
[src27]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/README.md
[src28]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/eng/release-packages.json
[src29]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents/Hexalith.Agents.csproj
[src30]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.Client/Hexalith.Agents.Client.csproj
[src31]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.Contracts/Hexalith.Agents.Contracts.csproj
[src32]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.EventStore/Hexalith.Agents.EventStore.csproj
[src33]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.Testing/Hexalith.Agents.Testing.csproj
[src34]: https://github.com/Hexalith/Hexalith.Agents/blob/423076ab60bd143cff32272e155f016274e75b1c/src/Hexalith.Agents.UI/Hexalith.Agents.UI.csproj
[src35]: https://github.com/Hexalith/Hexalith.BmadSkills/tree/c0b2171aa205ba2743413a7e61732a16762d4b8b
[src36]: https://github.com/Hexalith/Hexalith.BmadSkills/tree/c0b2171aa205ba2743413a7e61732a16762d4b8b/skills
[src37]: https://github.com/Hexalith/Hexalith.Builds/tree/94e0d13a358b8e945fd20245eb46043a36fbde36
[src38]: https://github.com/Hexalith/Hexalith.Builds/blob/94e0d13a358b8e945fd20245eb46043a36fbde36/README.md
[src39]: https://github.com/Hexalith/Hexalith.Builds/tree/94e0d13a358b8e945fd20245eb46043a36fbde36/src/libraries
[src40]: https://github.com/Hexalith/Hexalith.Builds/blob/94e0d13a358b8e945fd20245eb46043a36fbde36/src/libraries/Hexalith.Builds.Evidence.Cli/Hexalith.Builds.Evidence.Cli.csproj
[src41]: https://github.com/Hexalith/Hexalith.Builds/blob/94e0d13a358b8e945fd20245eb46043a36fbde36/src/libraries/Hexalith.Builds.Module.Cli/Hexalith.Builds.Module.Cli.csproj
[src42]: https://github.com/Hexalith/Hexalith.ChatBot/tree/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1
[src43]: https://github.com/Hexalith/Hexalith.ChatBot/tree/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/src
[src44]: https://github.com/Hexalith/Hexalith.ChatBot/blob/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/src/Hexalith.ChatBot.Client/Hexalith.ChatBot.Client.csproj
[src45]: https://github.com/Hexalith/Hexalith.ChatBot/blob/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/src/Hexalith.ChatBot.Contracts/Hexalith.ChatBot.Contracts.csproj
[src46]: https://github.com/Hexalith/Hexalith.ChatBot/blob/a0a1f6d5ce9cf15e89bfc049a94021e1d9e610d1/src/Hexalith.ChatBot.Testing/Hexalith.ChatBot.Testing.csproj
[src47]: https://github.com/Hexalith/Hexalith.CiCd/tree/e559db1ac9fe8cc275b3c85261497257fd8ac8e4
[src48]: https://github.com/Hexalith/Hexalith.CiCd/blob/e559db1ac9fe8cc275b3c85261497257fd8ac8e4/README.md
[src49]: https://github.com/Hexalith/Hexalith.CiCd/tree/e559db1ac9fe8cc275b3c85261497257fd8ac8e4/.github/workflows
[src50]: https://github.com/Hexalith/Hexalith.Commons/tree/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716
[src51]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/README.md
[src52]: https://github.com/Hexalith/Hexalith.Commons/tree/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries
[src53]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons/README.md
[src54]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons/Hexalith.Commons.csproj
[src55]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Aspire/Hexalith.Commons.Aspire.csproj
[src56]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Configurations/README.md
[src57]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Configurations/Hexalith.Commons.Configurations.csproj
[src58]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Diagnostics/Hexalith.Commons.Diagnostics.csproj
[src59]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Http/README.md
[src60]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Http/Hexalith.Commons.Http.csproj
[src61]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Metadatas/README.md
[src62]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Metadatas/Hexalith.Commons.Metadatas.csproj
[src63]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Publication/Hexalith.Commons.Publication.csproj
[src64]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.Serialization/Hexalith.Commons.Serialization.csproj
[src65]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.ServiceDefaults/Hexalith.Commons.ServiceDefaults.csproj
[src66]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.StringEncoders/README.md
[src67]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.StringEncoders/Hexalith.Commons.StringEncoders.csproj
[src68]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.TenantAccess/Hexalith.Commons.TenantAccess.csproj
[src69]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.UniqueIds/README.md
[src70]: https://github.com/Hexalith/Hexalith.Commons/blob/43c6a4dbf274f9ac2e7e1a292eeb3e01a3775716/src/libraries/Hexalith.Commons.UniqueIds/Hexalith.Commons.UniqueIds.csproj
[src71]: https://github.com/Hexalith/Hexalith.Conversations/tree/cb6e54665b737b36cc07a91fda9cdadc1dfa135e
[src72]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/README.md
[src73]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/tools/release-packages.json
[src74]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations/Hexalith.Conversations.csproj
[src75]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.Client/Hexalith.Conversations.Client.csproj
[src76]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.Contracts/README.md
[src77]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.Contracts/Hexalith.Conversations.Contracts.csproj
[src78]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.EventStoreExtensions/Hexalith.Conversations.EventStoreExtensions.csproj
[src79]: https://github.com/Hexalith/Hexalith.Conversations/blob/cb6e54665b737b36cc07a91fda9cdadc1dfa135e/src/Hexalith.Conversations.Testing/Hexalith.Conversations.Testing.csproj
[src80]: https://github.com/Hexalith/Hexalith.Docs/tree/51cf747a2f33f9d6f19cf5e180119d8575cb1855
[src81]: https://github.com/Hexalith/Hexalith.Docs/blob/51cf747a2f33f9d6f19cf5e180119d8575cb1855/README.md
[src82]: https://github.com/Hexalith/Hexalith.Docs/blob/51cf747a2f33f9d6f19cf5e180119d8575cb1855/.github/workflows/documentation.yml
[src83]: https://github.com/Hexalith/Hexalith.EventStore/tree/a4790079368b969986f846cf5bb7742aa775b676
[src84]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/README.md
[src85]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/tools/release-packages.json
[src86]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Admin.Abstractions/Hexalith.EventStore.Admin.Abstractions.csproj
[src87]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Admin.Cli/Hexalith.EventStore.Admin.Cli.csproj
[src88]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Admin.Server/Hexalith.EventStore.Admin.Server.csproj
[src89]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Aspire/Hexalith.EventStore.Aspire.csproj
[src90]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Client/Hexalith.EventStore.Client.csproj
[src91]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Contracts/Hexalith.EventStore.Contracts.csproj
[src92]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.DomainService/Hexalith.EventStore.DomainService.csproj
[src93]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Gateway/Hexalith.EventStore.Gateway.csproj
[src94]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.RestApi.Generators/Hexalith.EventStore.RestApi.Generators.csproj
[src95]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Server/Hexalith.EventStore.Server.csproj
[src96]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.ServiceDefaults/Hexalith.EventStore.ServiceDefaults.csproj
[src97]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.SignalR/Hexalith.EventStore.SignalR.csproj
[src98]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Testing/Hexalith.EventStore.Testing.csproj
[src99]: https://github.com/Hexalith/Hexalith.EventStore/blob/a4790079368b969986f846cf5bb7742aa775b676/src/Hexalith.EventStore.Testing.Integration/Hexalith.EventStore.Testing.Integration.csproj
[src100]: https://github.com/Hexalith/Hexalith.Folders/tree/6c01fad3700336f55f53cb979e557488dc4a2079
[src101]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/README.md
[src102]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/tools/release-packages.json
[src103]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders/Hexalith.Folders.csproj
[src104]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Aspire/Hexalith.Folders.Aspire.csproj
[src105]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Client/Hexalith.Folders.Client.csproj
[src106]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Contracts/Hexalith.Folders.Contracts.csproj
[src107]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.EventStoreExtensions/Hexalith.Folders.EventStoreExtensions.csproj
[src108]: https://github.com/Hexalith/Hexalith.Folders/blob/6c01fad3700336f55f53cb979e557488dc4a2079/src/Hexalith.Folders.Testing/Hexalith.Folders.Testing.csproj
[src109]: https://github.com/Hexalith/Hexalith.FrontComposer/tree/bd07c121e3f8e97a8a600ddbd600132ed340a5a2
[src110]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/README.md
[src111]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/tools/release-packages.json
[src112]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Cli/README.md
[src113]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Cli/Hexalith.FrontComposer.Cli.csproj
[src114]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Contracts/Hexalith.FrontComposer.Contracts.csproj
[src115]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Contracts.UI/Hexalith.FrontComposer.Contracts.UI.csproj
[src116]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Mcp/Hexalith.FrontComposer.Mcp.csproj
[src117]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Schema/Hexalith.FrontComposer.Schema.csproj
[src118]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Shell/Hexalith.FrontComposer.Shell.csproj
[src119]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.SourceTools/Hexalith.FrontComposer.SourceTools.csproj
[src120]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Testing/README.md
[src121]: https://github.com/Hexalith/Hexalith.FrontComposer/blob/bd07c121e3f8e97a8a600ddbd600132ed340a5a2/src/Hexalith.FrontComposer.Testing/Hexalith.FrontComposer.Testing.csproj
[src122]: https://github.com/Hexalith/Hexalith.McpCli/tree/881daa6fd9e1a5262f64569c3cf18f0b8aa475bd
[src123]: https://github.com/Hexalith/Hexalith.McpCli/blob/881daa6fd9e1a5262f64569c3cf18f0b8aa475bd/README.md
[src124]: https://github.com/Hexalith/Hexalith.McpCli/blob/881daa6fd9e1a5262f64569c3cf18f0b8aa475bd/tools/release-packages.json
[src125]: https://github.com/Hexalith/Hexalith.McpCli/blob/881daa6fd9e1a5262f64569c3cf18f0b8aa475bd/src/Hexalith.McpCli/Hexalith.McpCli.csproj
[src126]: https://github.com/Hexalith/Hexalith.McpCli/blob/881daa6fd9e1a5262f64569c3cf18f0b8aa475bd/src/Hexalith.McpCli.Abstractions/Hexalith.McpCli.Abstractions.csproj
[src127]: https://github.com/Hexalith/Hexalith.Memories/tree/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9
[src128]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/README.md
[src129]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/tools/release-packages.json
[src130]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Aspire/README.md
[src131]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Aspire/Hexalith.Memories.Aspire.csproj
[src132]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Cli/README.md
[src133]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Cli/Hexalith.Memories.Cli.csproj
[src134]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Client.Rest/README.md
[src135]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Client.Rest/Hexalith.Memories.Client.Rest.csproj
[src136]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Contracts/README.md
[src137]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Contracts/Hexalith.Memories.Contracts.csproj
[src138]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.EventStore/README.md
[src139]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.EventStore/Hexalith.Memories.EventStore.csproj
[src140]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.EventStoreExtensions/README.md
[src141]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.EventStoreExtensions/Hexalith.Memories.EventStoreExtensions.csproj
[src142]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Mcp/README.md
[src143]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Mcp/Hexalith.Memories.Mcp.csproj
[src144]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Redis/README.md
[src145]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Redis/Hexalith.Memories.Redis.csproj
[src146]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.ServiceDefaults/README.md
[src147]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.ServiceDefaults/Hexalith.Memories.ServiceDefaults.csproj
[src148]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Telemetry/README.md
[src149]: https://github.com/Hexalith/Hexalith.Memories/blob/ec5e505b574b55356d3a66bf34e29c38ab5a8ee9/src/Hexalith.Memories.Telemetry/Hexalith.Memories.Telemetry.csproj
[src150]: https://github.com/Hexalith/Hexalith.Parties/tree/4bc70be73b57ff629cdcb706697cf618de2bfba5
[src151]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/README.md
[src152]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/tools/release-packages.json
[src153]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.AdminPortal/Hexalith.Parties.AdminPortal.csproj
[src154]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Aspire/Hexalith.Parties.Aspire.csproj
[src155]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Authentication/Hexalith.Parties.Authentication.csproj
[src156]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Client/Hexalith.Parties.Client.csproj
[src157]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.ConsumerPortal/Hexalith.Parties.ConsumerPortal.csproj
[src158]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Contracts/Hexalith.Parties.Contracts.csproj
[src159]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.EventStoreExtensions/Hexalith.Parties.EventStoreExtensions.csproj
[src160]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Picker/Hexalith.Parties.Picker.csproj
[src161]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Projections/Hexalith.Parties.Projections.csproj
[src162]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Security/Hexalith.Parties.Security.csproj
[src163]: https://github.com/Hexalith/Hexalith.Parties/blob/4bc70be73b57ff629cdcb706697cf618de2bfba5/src/Hexalith.Parties.Testing/Hexalith.Parties.Testing.csproj
[src164]: https://github.com/Hexalith/Hexalith.Platform/tree/7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8
[src165]: https://github.com/Hexalith/Hexalith.Platform/tree/7f79f5e4fbd17ccaba923e78a0f2b304ab6cb4c8/src
[src166]: https://github.com/Hexalith/Hexalith.PolymorphicSerializations/tree/d00a0423b021ad2999b6c91276d1e3cc4ec37230
[src167]: https://github.com/Hexalith/Hexalith.PolymorphicSerializations/blob/d00a0423b021ad2999b6c91276d1e3cc4ec37230/README.md
[src168]: https://github.com/Hexalith/Hexalith.PolymorphicSerializations/tree/d00a0423b021ad2999b6c91276d1e3cc4ec37230/src/libraries
[src169]: https://github.com/Hexalith/Hexalith.PolymorphicSerializations/blob/d00a0423b021ad2999b6c91276d1e3cc4ec37230/src/libraries/Hexalith.PolymorphicSerializations/Hexalith.PolymorphicSerializations.csproj
[src170]: https://github.com/Hexalith/Hexalith.PolymorphicSerializations/blob/d00a0423b021ad2999b6c91276d1e3cc4ec37230/src/libraries/Hexalith.PolymorphicSerializations.CodeGenerators/Hexalith.PolymorphicSerializations.CodeGenerators.csproj
[src171]: https://github.com/Hexalith/Hexalith.Projects/tree/fa955a4591973150a86a8727ed65249548a4a2cb
[src172]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/README.md
[src173]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/tools/release-packages.json
[src174]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/src/Hexalith.Projects/Hexalith.Projects.csproj
[src175]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/src/Hexalith.Projects.Client/Hexalith.Projects.Client.csproj
[src176]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/src/Hexalith.Projects.Contracts/Hexalith.Projects.Contracts.csproj
[src177]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/src/Hexalith.Projects.EventStoreExtensions/Hexalith.Projects.EventStoreExtensions.csproj
[src178]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/src/Hexalith.Projects.ServiceDefaults/Hexalith.Projects.ServiceDefaults.csproj
[src179]: https://github.com/Hexalith/Hexalith.Projects/blob/fa955a4591973150a86a8727ed65249548a4a2cb/src/Hexalith.Projects.Testing/Hexalith.Projects.Testing.csproj
[src180]: https://github.com/Hexalith/Hexalith.Tenants/tree/2869dcfea89010304ff77849d8c0820fed9d552e
[src181]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/README.md
[src182]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/tools/release-packages.json
[src183]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/src/Hexalith.Tenants.Aspire/Hexalith.Tenants.Aspire.csproj
[src184]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/src/Hexalith.Tenants.Client/Hexalith.Tenants.Client.csproj
[src185]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/src/Hexalith.Tenants.Contracts/Hexalith.Tenants.Contracts.csproj
[src186]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/src/Hexalith.Tenants.Server/Hexalith.Tenants.Server.csproj
[src187]: https://github.com/Hexalith/Hexalith.Tenants/blob/2869dcfea89010304ff77849d8c0820fed9d552e/src/Hexalith.Tenants.Testing/Hexalith.Tenants.Testing.csproj
[src188]: https://github.com/Hexalith/Hexalith.Timesheets/tree/6109e1619ea0dde2af65853b4ed5c95da8299713
[src189]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/README.md
[src190]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/tools/release-packages.json
[src191]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.Contracts/Commands/TimeEntries/ApproveTimeEntry.cs
[src192]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.Client/Hexalith.Timesheets.Client.csproj
[src193]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.Contracts/Hexalith.Timesheets.Contracts.csproj
[src194]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.Projections/Hexalith.Timesheets.Projections.csproj
[src195]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.ReadModels/Hexalith.Timesheets.ReadModels.csproj
[src196]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.Server/Hexalith.Timesheets.Server.csproj
[src197]: https://github.com/Hexalith/Hexalith.Timesheets/blob/6109e1619ea0dde2af65853b4ed5c95da8299713/src/Hexalith.Timesheets.Testing/Hexalith.Timesheets.Testing.csproj
[src198]: https://github.com/Hexalith/Hexalith.Works/tree/a6095e4eb9c459729a55b3a1724bddd18c4f3481
[src199]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/README.md
[src200]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/tools/release-packages.json
[src201]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/src/Hexalith.Works.Contracts/Commands/CompleteWorkItem.cs
[src202]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/src/Hexalith.Works.Contracts/Hexalith.Works.Contracts.csproj
[src203]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/src/Hexalith.Works.Projections/Hexalith.Works.Projections.csproj
[src204]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/src/Hexalith.Works.Reactor/Hexalith.Works.Reactor.csproj
[src205]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/src/Hexalith.Works.Server/Hexalith.Works.Server.csproj
[src206]: https://github.com/Hexalith/Hexalith.Works/blob/a6095e4eb9c459729a55b3a1724bddd18c4f3481/tests/Hexalith.Works.Testing/Hexalith.Works.Testing.csproj
