- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-run-the-same-rules-locally-and-in-ci-plan.md`
  summary: Update `Hexalith.Docs` row and top summary in `_bmad-output/initiative-docs/launch-ledger.md` when committing `.github/` workflow/config changes.
  evidence: Pre-existing Story 1.2 `package_input()` (`scripts/registry_sources.py:96-98`) classifies `.github/` as a package input checked against `HEAD`. Flipping `launch-ledger.md:17` before commit fails `validate_registry.py` on current `HEAD`, whereas committing `.github/` changes without flipping line 17 to `Pending (0 proposed)` / `Pending` (or following with owner re-confirmation of the new SHA) will fail `validate_registry.py` and CI on that commit.

- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-fix-shared-markdown-parser-bounded-summaries-and-paired-docs-checker-plan.md`
  summary: Check whether job or step conditions prevent a Sonar scan from running on a default-branch push.
  evidence: A workflow triggered by both push and pull_request can still limit its scan job to `if: github.event_name == 'pull_request'`. The offline workflow trigger check does not evaluate these conditions.
