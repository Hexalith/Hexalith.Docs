- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-fix-shared-markdown-parser-bounded-summaries-and-paired-docs-checker-plan.md`
  summary: Check whether job or step conditions prevent a Sonar scan from running on a default-branch push.
  evidence: A workflow triggered by both push and pull_request can still limit its scan job to `if: github.event_name == 'pull_request'`. The offline workflow trigger check does not evaluate these conditions.
- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-publish-shared-documentation-rules-and-quickstart-exception-plan.md`
  summary: Compare managed BMAD context byte for byte while keeping normalized comparison for the shared baseline.
  evidence: The existing verifier normalizes entry points before extracting context. A trailing space in just one copy still yields the identical-context advisory. The working-tree reader also normalizes newlines. Adoption checks must compare the original bytes separately.
- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-publish-shared-documentation-rules-and-quickstart-exception-plan.md`
  summary: Report missing catalog IDs in the topical AI.Tools rules during future audits.
  evidence: The existing check rejects unknown IDs but accepts any nonempty subset of the catalog. The separate adoption comparison verified all 16 IDs at the approved pin.
- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-qualify-the-released-builds-guard-for-cicd-delivery-result.md`
  summary: Add `types: [opened, synchronize, reopened, edited]` under `on.pull_request` in Hexalith.CiCd rendered module CI workflows.
  evidence: At `Hexalith.CiCd` `78a86312` and `6b11a052`, `templates/.github/workflows/ci.yml.j2:5-6` omits `pull_request.types`, so editing a PR title after opening to include a planning ID or `[skip ci]` does not re-trigger `ci.yml` (unlike `Hexalith.Builds` `.github/workflows/builds-ci.yml:11`).
