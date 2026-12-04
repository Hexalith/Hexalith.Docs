---
type: epic
title: "Prove that a newcomer can use Hexalith"
created: 2026-12-04
parent: initiative-docs
covers: ["R20", "R23", "R24", "R26", "R51", "R52", "R53", "R54", "R55", "R56", "R58", "R61", "R66"]
sources: ["_bmad-output/initiative-docs/initiative-docs.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/prd-docs-2026-11-09.md", "_bmad-output/initiative-docs/prd-docs-2026-11-09/addendum.md"]
companions: ["_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md", "_bmad-output/initiative-docs/launch-ledger.md"]
after: []
risk: low
status: in-progress
---

# Prove that a newcomer can use Hexalith

## Description

A newcomer can follow the public instructions from a clean machine and observe the documented result within the promised time.

## Outcome

The clean-host timing baseline and eligible qualifying trials are documented. The chat upgrade retains its separate qualification.

## Requirements

- R1 (parent R20): A developer can run a module and make a first call. Realizes UJ-3.
- R2 (parent R23): A newcomer can go from the front door to a first Hexalith operation, run by their own AI agent, on their own machine in 20 minutes or less. They can use the setup command or the AI prompt. Realizes UJ-1.
- R3 (parent R24): An operator can deploy Platform to Kubernetes by following a how-to.
- R4 (parent R26): The front door never promises what the product doesn't do.
- R5 (parent R51): Every quickstart has a time target that stranger tests verify.
- R6 (parent R52): The time targets are checked against real measurements before Level 2 work starts.
- R7 (parent R53): A maintainer can run a repeatable agent stranger test on any quickstart.
- R8 (parent R54): The agent stranger test runs whenever a quickstart might have changed.
- R9 (parent R55): An outside tester confirms "Try it" before launch.
- R10 (parent R56): Maintainers and agents can see each in-scope repository's progress and evidence in one place.
- R11 (parent R58): Every timed quickstart meets its time target, and "Try it" works.
- R12 (parent R61): A maintainer or agent can run a stranger test the same way every time.
- R13 (parent R66): Once ChatBot's chat ships in Platform's one-command composition, "Try it" ends at a first chat message. This is an upgrade after launch, not a launch condition.

## Constraints

- Use independent clean runs and include the documented prerequisites in every timed trial.
- Leave the chat upgrade and other late features outside launch qualification.
- NFR-3 (Honest claims): Trace each badge, public capability and time claim to a live source or eligible trial.
- NFR-4 (Commands run as printed): A fresh user reaches the documented output using only the listed prerequisites and inputs.
- NFR-8 (Secret handling): Use ignored local input or a hidden prompt for credentials. A request for a secret in chat fails the trial.

## Done when

The clean-host timing baseline and eligible qualifying trials are documented. The chat upgrade retains its separate qualification.

## Boundaries

The seven-module Platform topology and the same-tenant Projects/McpCli operation are external prerequisites for Try it.

## References

- parent — _bmad-output/initiative-docs/initiative-docs.md
- architecture — _bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md
- live launch evidence — _bmad-output/initiative-docs/launch-ledger.md

## Notes

- Decision: 2026-12-04 — Verify first success (4.2) waits for Measure the first run (4.1), the maintainer's timing calibration and the upstream Platform, Projects and McpCli candidate evidence (PRD FR-52 and D-2).
- Decision: 2026-12-04 — Qualify chat after launch (4.3) waits for both actual launch and the shipped ChatBot composition (PRD FR-66). Recording a no-go decision does not unblock it.
