- source_plan: `_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-fix-shared-markdown-parser-bounded-summaries-and-paired-docs-checker-plan.md`
  summary: Check whether job or step conditions prevent a Sonar scan from running on a default-branch push.
  evidence: A workflow triggered by both push and pull_request can still limit its scan job to `if: github.event_name == 'pull_request'`. The offline workflow trigger check does not evaluate these conditions.
