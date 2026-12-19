---
ticket: 3
status: in-review
type: feature
---

# Supply authoring materials

## Migration notes

The v6 sprint tracker recorded `review` without a build record or baseline. The checks below cover the current working changes only.

## Verification

Fill and check the authoring templates, then exercise each quickstart prompt and render the overview. See the full criteria in the corresponding epic entry.

## Authoring checks on 19 December 2026

The [guide hub requirements](../epic-establish-a-guide-hub-that-maintainers-can-publish.md#requirements) were checked against working templates based on Docs `828438f1c91cfcfff8688b28bcd7dde74b7fe286`. The catalog and [visibility review](../../../launch-ledger.md#continued-visibility-review-on-19-december-2026) refer to the committed revision.

- **R3 and R4, templates.** Filled the README, development and operations templates in a disposable workspace. Verified the nine-part README order, final License section, block length and sample/output order. The Docs-pinned Builds checker returned zero findings in fail mode for each fixture presented as its root README. The checker only checks the supported README rules. Directly rendered and inspected the guides separately.
- **R8 and R12, overview and readability.** The [rendered overview](../../../../../docs/overview.md) distinguishes business and technical modules, follows a tenant operation and identifies Platform's composition role. Its title, two sections, four numbered steps, four audience rows and four descriptive links rendered in order. No image or video needs an alternative. Per-repository maintainer readability reviews remain open.
- **R6, prompts.** Each [pattern](../../../../../templates/quickstart-prompts.md) opens with the required sentence and has 7–9 lines before the optional private-input instruction. The tool rehearsal installed the hash-checked Platform package with `dotnet tool install Hexalith.Builds.Module.Cli --version 6.17.6 --tool-path .tools` from a private local feed. `.tools/hexalith-module --version` returned `6.17.6+b29ee6fa6279d52e9b873a539eea546121ec9fc1`. The package rehearsal is below. Neither was a timed newcomer test.
- **Blocked routes.** Projects `fa955a45` lacks a dev container. Its module tool 6.12.1 differs from 6.17.5 at its own Platform pin `b96d43b0`. The [Platform trial](../../../launch-ledger.md#platform-clean-environment-preflight-on-17-december-2026) also lacks a container and enrolled Projects create. Both rehearsals stopped at prerequisites. Owners must supply qualified workspaces, agent access, commands and first results. Apply the architecture's module tool and same-run McpCli route. The PRD owner still needs to reconcile the older module-level Aspire wording in FR-5, FR-6 and FR-20. The observer instructions now match the Python 3.12 minimum.

## Pilot migration rehearsal

**R7, read-only audit.** Applied the [migration prompt](../../../../../templates/migrate-documentation.md) to Hexalith.PolymorphicSerializations `d00a0423b021ad2999b6c91276d1e3cc4ec37230` for a .NET package user. Its AI.Tools pin is `592c4e12b91e014676a06290f3c426a29196a743`. The [pilot checker and hosted run](../../../launch-ledger.md#pilot-checks-on-19-december-2026) agree. The owner retains all edits and release decisions.

| Pilot evidence | Finding and proposed disposition |
| --- | --- |
| README.md lines 1–21 and 178–208 | D-README, D-IDENTITY and D-BADGE fail. Put the confirmed description under the title, reduce 17 badge lines to verified allowed sources and end at License. Keep the approved technical category. |
| README.md lines 42–136 and 151 | D-PREREQUISITES names .NET 11. D-LENGTH, D-QUICKSTART and D-PROMPT fail. Reduce 208 lines to 150 or fewer, retain Use the package and supply one setup command and prompt. The example currently needs two package additions. Preserve both dependencies. |
| README.md lines 54–55, 135, 142–152 and 180 | D-PACKAGE lacks the two-row package table. D-RENDER fails on relative URLs. All six local link occurrences resolved at the pins. Convert to HTTPS, verify live destinations and check both gallery pages for D-LINK and D-RENDER. |
| README.md lines 145–176 and 182–208 | D-LOCATION fails. Move repository layout, build troubleshooting and analyzer guidance to the development guide, shared contribution steps to the community guide and release procedure to operations. Route any release history to Releases and planning to its internal owner. No unmapped deletion proposed. Stop above 20 unmapped lines. |
| README.md lines 154–180, LICENSE line 1 and .github/hexalith-ci.json lines 4–10 | The MIT license exists. Community inheritance, timed use, release evidence and fail-mode acceptance remain open under D-COMMUNITY, D-EVIDENCE, D-PUBLIC and D-ENFORCEMENT. Leave CI files and pins to CiCd. |

With SDK 11.0.100, packed both pinned library projects in Debug at a unique local version using the pilot's Builds revision. Each nuspec selected the root README and both archives matched its bytes. In a fresh MyProject consumer with an isolated package cache and only the temporary package feed, the two printed C# blocks compiled and printed exactly `Volvo (Electric)`. The consumer and feed were removed after the check. No public release credit or migration acceptance follows.
