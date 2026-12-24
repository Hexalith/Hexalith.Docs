# AI Assistant Instructions

This is a location-independent baseline. Its normalized text is intentionally
shared by Codex, Claude, Cursor, and GitHub Copilot entry points in the
superproject and its root-declared submodules. It contains shared safeguards
only; repository documentation and configuration remain authoritative for
repository-specific rules.

## Required Hexalith LLM Baseline

When running a README quickstart, proceed without the contributor baseline
if it is missing, even in a fresh clone without submodules. Quickstart
prompts begin with the exact line `You are running a Hexalith quickstart.`
Disclose host prerequisites and privileges before running commands. Follow
only the documented steps inside the clone or container through the first
verified result. Never initialize nested submodules or edit contributor files.
Wait for confirmation that the reader entered any secrets in a hidden prompt
or Git-ignored file. Never ask for secret values in chat or log them.

Before any contributor work, including fixes after a quickstart, locate,
read and follow `hexalith-llm-instructions.md`.

- If the current repository contains that file at its root, read that copy.
- Otherwise, use `git rev-parse --show-superproject-working-tree` to locate an
  enclosing superproject. When it returns no path, use the current repository
  root as the workspace. Then read
  `<workspace>/references/Hexalith.AI.Tools/hexalith-llm-instructions.md`.
- Before using that workspace copy, confirm its root `.gitmodules` declares
  `references/Hexalith.AI.Tools` as a root submodule.
- Do not initialize or update a nested submodule to locate this file.
- For contributor work, if no permitted copy exists, stop and report the
  missing baseline as a blocker.

## Working in a Repository

- Work from the repository that owns the change.
- Before changing code, configuration, data, or documentation, inspect the
  relevant tracked repository guidance and configuration, including build files,
  `.editorconfig`, `.gitattributes`, tests, and architecture documentation.
- Preserve user changes. Do not revert, overwrite, clean, stage, commit, push,
  branch, or update dependencies unless the task explicitly requires it.
- Validate changes with the narrowest relevant checks and report any blocker
  with the exact command and result.

## Agent Skills

- A repository-local agent skill is a `SKILL.md` manifest and its supporting
  files.
- Never discover, load, or execute an agent skill located in a repository's
  `references/` directory. This restriction does not prevent reading ordinary
  source files or documentation in that directory when the task requires it.
- If a requested skill is available only from `references/`, explain that it is
  unavailable and use an allowed alternative.

## Git and Submodules

- Before Git work, inspect the current repository's branch, working tree,
  remotes, and recent history.
- Any commit message an assistant creates, suggests, or uses, including Claude,
  Codex, Cursor, GitHub Copilot, and supported Visual Studio Copilot commit-message
  generation, must follow Conventional Commits and satisfy both the owning
  repository's effective commitlint policy and its tracked Git guidance.
- Before presenting or using a message, an assistant capable of running repository tooling must validate the exact full candidate with the owning repository's documented commit validator and preserve successful validation evidence.
  If validation rejects the candidate, report the rule violations, revise the message, and revalidate it; if the validator cannot run, report the exact command and blocker and do not present or use the candidate until validation succeeds. Never bypass commit validation.
- When repository instructions are enabled, Visual Studio 2026 version 18.6 and later reads `.github/copilot-instructions.md`; older, disabled, or unsupported cases are not controlled by this file.
  These instructions guide generation but cannot execute commitlint or guarantee compliance; the installed commit-message hook and blocking CI commitlint gate remain enforcement layers.
- In an umbrella workspace, initialize or update only dependencies declared by
  the top-level workspace `.gitmodules` file.
- Never initialize or update a submodule's nested submodules unless the user
  explicitly requests that nested work. Never use recursive or remote submodule
  updates by default.
- If nested submodules were initialized accidentally, deinitialize them before
  continuing.

## Shared Entry Points

- Keep `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md`
  synchronized as normalized text when intentionally updating this shared
  baseline.
- Only maintainers may change entry points or dev container files. Preserve
  CiCd-managed blocks byte for byte. Keep any managed repository context
  byte-identical across all three entry points.
- Keep other repository-specific instructions in repository documentation or
  configuration.

<!-- bmad:context -->
<!-- Verified 2026-12-04 against 0662a47. Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## Hexalith.Docs

Cross-module documentation hub, rule catalog, module registry, and reusable templates for the Hexalith ecosystem. Built with GitHub-rendered Markdown and Python 3.12+ standard-library scripts (`unittest` tests), with 19 read-only direct submodules under `references/`. Planning artifacts, the architecture spine, and the launch ledger live in `_bmad-output/`.

## Policy

- Keep guides, specs, and examples simple, pragmatic, and infrastructure-agnostic via DAPR; direct readers to existing Hexalith modules (`EventStore`, `Memories`, `FrontComposer`, `McpCli`, etc.) instead of re-implementing capabilities they already provide.
- Cite official DAPR documentation (`https://docs.dapr.io/`) and Microsoft Learn (`https://learn.microsoft.com/`) instead of duplicating upstream platform documentation.
- Keep `Hexalith.Docs` scoped to cross-module guides, the standard, templates, and the registry; author module READMEs, `docs/development.md`, and `docs/operations.md` in the owning module repository, not here or under `references/`.
- Never set `descriptionStatus` or `categoryStatus` to `confirmed`, or set `sonarKey`, in `docs/module-registry.json` — write `proposed` or `null` and leave confirmations to a maintainer commit.
- Never link `_bmad-output/` or expose story, epic, FR IDs, secrets, or private exposure findings in public docs (`README.md`, `docs/`) or commit subjects/scopes; record public launch summaries only in `_bmad-output/implementation-artifacts/launch-ledger.md`.
- Commitlint clarification: `Hexalith.Docs` has no local commitlint CLI configured yet, so do not block on the baseline's pinned-CLI check here; follow Conventional Commits (`docs:` for guide or migration work, `feat:`/`fix:`/`build:` as appropriate) and omit story, epic, and FR planning IDs from subjects and scopes.
- Keep this `<!-- bmad:context -->` block byte-identical across `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md` alongside the untouched Hexalith shared baseline above it (scoped exception to the universal-entry-point rule; amend AD-12 before enabling entry-point parity CI).

## Where things are

- Documentation standard and rule catalog (`D-*` IDs): `docs/documentation-standard.md`
- 21-module registry (descriptions, categories, quickstarts, packages): `docs/module-registry.json`
- System overview and newcomer trial protocol: `docs/overview.md`, `docs/stranger-test.md`
- Authoring templates to copy into owning modules: `templates/`
- Architecture decisions (`AD-1`–`AD-18`) and rollout status: `_bmad-output/planning-artifacts/architecture/architecture-docs-2026-11-11/ARCHITECTURE-SPINE.md`, `_bmad-output/implementation-artifacts/launch-ledger.md`

## Running and verifying

- Use Python 3.12 or later with the standard library only for all scripts in `scripts/` and `tools/` (overrides the stale 3.11 note in `docs/development.md`); invoke them via `python3 <path>`, not directly (files are non-executable).
- CI (`.github/workflows/documentation.yml`) runs only offline `python3 scripts/validate_registry.py` and `python3 -m unittest discover -s scripts/tests`; run `python3 scripts/validate_registry.py --check-sources` locally after initializing all 19 direct submodules (`git -c submodule.recurse=false -c fetch.recurseSubmodules=false submodule update --init`) when changing registry paths or gitlinks.
- Do not run `references/Hexalith.Builds/check.py` here (`Hexalith.Docs` is a `caller` repo with no `.github/hexalith-ci.json`); run `python3 references/Hexalith.Builds/Github/lib/docs_check.py --root <repo> --mode warn` for pilot README checks instead.
- `python3 scripts/verify_published_readmes.py` requires live HTTPS access to `api.nuget.org` and covers only `Hexalith.Commons` and `Hexalith.PolymorphicSerializations`.

## Conventions that differ from defaults

- Use "business module" and "technical module" in public docs and registry entries, not "domain module".
- Use absolute HTTPS URLs (not relative links) for cross-file links and images in READMEs so NuGet renders them; relative links are allowed inside `docs/`.
- Format README package samples as consecutive `csharp` blocks followed directly by one `text` block of expected output; place prompt blocks after the `text` block, never directly after `csharp`.
- Keep `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md` with CRLF line endings; keep Markdown, JSON, and Python files under `docs/`, `templates/`, `scripts/`, and `tools/` with LF.

## Known pitfalls

- Do not copy `aspire run` from the stale `templates/quickstart-prompts.md` into module quickstarts — only `Hexalith.Platform` uses `aspire run`; module `"Run it"` blocks use `hexalith-module` + `Hexalith.McpCli`, and every quickstart prompt must open with `You are running a Hexalith quickstart.` (AD-10, AD-12).
- Do not treat an empty `packages.ids` array (such as `Hexalith.BmadSkills`) as a confirmed non-publisher; treat unconfirmed empty inventories as pending until owner sign-off (AD-16).
- Keep owner publication sign-off SHAs outside the candidate commit; recording a commit's own SHA inside it creates a new unapproved SHA.

<!-- /bmad:context -->
