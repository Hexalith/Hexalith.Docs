---
title: 'Define the clean environment'
type: chore
ticket: 4
created: '2026-12-17'
status: built
baseline_revision: '0abb26891f47c354808c0b721c726d626a9370e3'
route: oneshot
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: [_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md]
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces** R5, R9, R13, FR-5, FR-18, FR-63, NFR-9, AD-4, AD-10, AD-12, AD-13.

**Problem** A newcomer needs a pinned container, documented prerequisites, and a working first call. The launch ledger has no clean-host result for Platform.

**Approach** Qualify the Platform candidate pinned by Docs for VS Code Dev Containers and Codespaces. Rehearse the documented route as far as the candidate and available environment allow. Record declarations, observations, and owner-held checks in the launch ledger.

- R5: When launching from a clean host or a fresh Codespace, record whether the candidate’s committed container opens and whether each maintainer-declared agent reaches the container. Record prerequisite acquisition and host permissions, including any privileged Docker requirement.
- R9: When inspecting the candidate, compare the image’s .NET major with `global.json` and resolve the Aspire pin from the AppHost and Dapr pins from Platform’s direct Builds gitlink.
- R9: When setup runs, observe the restored module tool, SDK, Aspire CLI, Dapr CLI and runtime, and every listed extra runtime. Check that install and run use the same `HEXALITH_DAPR_HOME` and that the effective catalog matches the candidate gitlink.
- R13: When rehearsing a fresh clone, initialize only the candidate’s direct submodules. Verify its first documented call and identify the loaded McpCli artifact when it is produced.
- NFR-9: When reviewing the candidate prompt, verify that it confines changes to the clone or container and uses the same documented commands and first result. Container and entry-point changes belong to the maintainer.
- When a prerequisite blocks a run, record the exact blocker, the responsible role, and the remaining check. Record a timing only for a qualifying run.

</frozen-after-approval>

## Implementation Notes

One concise ledger update covers the evidence. Use the Platform gitlink in the Docs baseline as the candidate, since the November revision in the ticket is an example. Check the Platform `README.md`, `apphost.cs`, `global.json`, `.config/dotnet-tools.json`, and the Platform-pinned Builds `Props/Directory.Packages.props` for the declarations. Use `docs/stranger-test.md` for clean-host eligibility and the expected first result. Existing exposure verification is tracked in the same ledger.

- The [launch ledger](../../../launch-ledger.md#platform-clean-environment-preflight-on-17-december-2026) records evidence from the disposable HTTPS clone and distinguishes it from the proposed base-image smoke check and clean-host qualification.
- The candidate has no committed dev-container configuration or newcomer prompt. Its README still specifies Aspire `17.0.0`, while the AppHost and the Platform-pinned Builds catalog require `17.0.1`. The clean-host, supported agent, and first-call gates remain open.
- The module-tool launch passed prerequisites after the pinned Aspire CLI and runtime packs were restored. It stopped at the same missing EventStore operational state-store binding as the separate isolated `aspire run` with the pinned CLI. The maintainer follow-up remains in the ledger.

## Plan Change Log

## Review Triage Log

- Medium, patched. The clean-host definition now distinguishes the two routes, their environments, their pass thresholds, and their first results against the trial protocol.
- Medium, patched. The pinned McpCli enrollment confirms that Projects writes are unavailable. The ledger records the blocker and assigns the handoff to the Platform, Projects, and McpCli maintainers.
- Medium, patched. The ledger records the candidate’s stale or missing agent entry points and requires the maintainer to verify the prompt before submodule initialization.
- Medium, patched. The ledger records the host NSS timestamp observation, the unresolved trust effect, and the requirement for the Platform maintainer to document and verify certificate trust on the clean host.

## Verification

- Use `run-with-temp` for the standalone Platform clone with isolated package caches. Check out the exact candidate and verify direct and nested submodule state. Record command outcomes through the first-call attempt or the earliest blocking prerequisite.
- Compare the ledger to the pinned source files and observed tool output, and check its links, qualification status, and pending VS Code, Codespaces, agent, and security-maintainer checks.
- Run `git diff --check`, `python3 scripts/validate_registry.py`, and `python3 -m unittest discover -s scripts/tests`.

The Docs registry validated all 21 entries, all 12 offline tests passed, and the ledger and plan links resolved. Clean-host qualification and the connected first call remain pending as recorded in the ledger.
