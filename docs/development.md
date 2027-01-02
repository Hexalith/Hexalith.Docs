# Work on Hexalith Docs

## Prerequisites

Use Git and Python 3.12 or later. The offline checks use the Python standard library and a Docs Git checkout. The source audit also reads the 19 direct repositories in `.gitmodules` and a local Hexalith.BmadSkills checkout at `../bmadskills`.

## Set up

From the repository root, initialize the agent guidance if you are using a coding agent.

```sh
git -c submodule.recurse=false submodule update --init -- references/Hexalith.AI.Tools
```

The documentation standard specifies the public pages. The registry records which modules, packages and source files those pages describe. [Documentation standard](documentation-standard.md) · [Registry](module-registry.json)

## Build and test

GitHub renders the guide from Markdown. Run the offline checks after each change. CI validates the registry, runs the paired Docs check and unit tests without submodules, and runs a separate pinned Hexalith.Builds check. Both CI checks use the `mode` in `.github/hexalith-docs.json`. The agent check runs locally.

```sh
python3 scripts/validate_registry.py
python3 scripts/docs_paired_check.py --repo Hexalith.Docs --mode config
python3 scripts/verify_agent_rules.py --repo Hexalith.Docs --mode warn
python3 -m unittest discover -s scripts/tests
```

The paired and agent commands preview your Docs working files by default. They include new files that Git does not ignore, respect deletions and reject symlinks in checked paths. Pass `--committed` to use Docs at `HEAD`, including its registry, standard and configuration. An explicit `--registry <path>` overrides the default registry in either mode. The 19 direct dependencies and external revision always come from the Docs commit. Repeat `--repo` to select several repositories. Each is checked once.

Both commands default to `--mode warn`. Use `--mode config` to follow each repository’s configuration or `--mode fail` to block on unsuppressed failures on checked pages. Report-level findings stay advisory. Use `--summary <path>` to append a Markdown preview below 256 KiB. Standard output retains every JSON finding and the totals.

For a source audit across all 21 repositories, initialize the direct dependencies once. Make sure the sibling BmadSkills repository contains the external commit listed by `--forecast`. The offline scripts read local Git objects and never fetch missing revisions.

```sh
git -c submodule.recurse=false -c fetch.recurseSubmodules=false submodule update --init
python3 scripts/validate_registry.py --check-sources
python3 scripts/docs_paired_check.py --mode warn
python3 scripts/verify_agent_rules.py --mode warn
```

`scripts/docs_paired_check.py` checks registry alignment, root README badge limits and sources (at most five badges, CI workflow targeting a default-branch `push` trigger, stable NuGet packages, license file, and SonarQube Cloud badges only when a workflow runs admitted Sonar analysis), public vocabulary (`business module` paired with `domain module` where needed), quickstart prompts and `Run it` blocks, offline cross-repository links and GitHub heading fragments, planning-content patterns and `.github/hexalith-docs.json` suppressions across the selected repositories. Pass `--org-repo-sha <sha> --org-repo-path <path>` when checked pages link to `Hexalith/.github`. Suppressions are permitted only for reasoned exact 40-character commit SHA matches on `D-PLANNING`. Badge rules are never suppressible.

`scripts/verify_agent_rules.py` audits 3-way normalized parity across `AGENTS.md`, `CLAUDE.md` and `.github/copilot-instructions.md` (stripping `hexalith-cicd` marker blocks and reporting identical `bmad:context` blocks), checks alignment with the pinned `Hexalith.AI.Tools` canonical baseline and quickstart exception, and verifies the pinned `Hexalith.AI.Tools` documentation rules file (`<= 100` lines, catalog rule IDs and aligned vocabulary). Pass `--audit-report <report-path>` to write a combined Markdown audit across the registry. This implies `--committed` for both the report and the console findings. With this option, `--repo` filters only the console check and its exit status.

Calibration checks the 21 pinned revisions against the candidate `D-PLANNING` patterns. The report records the identity of each local checker and the rule catalog.

```sh
python3 scripts/calibrate_planning.py --output <report-path>
```

## Check live links

Live-link checks read pinned revisions. Use `--dry-run` for an offline inventory of external destinations and badges. Online checks require lychee v0.24.2. By default the checker removes fragments before deduplicating URLs and attributes failures to every source. Pass `--include-fragments` to check anchors separately.

```sh
python3 scripts/live_link_check.py --repo Hexalith.Docs --dry-run
python3 scripts/live_link_check.py --repo Hexalith.Commons
python3 scripts/live_link_check.py --weekly --output <report-path>
```

With `--repo`, a broken link exits 1. The weekly run reports broken links and default-branch drift without failing the job. It compares each GitHub About description with the confirmed sentence and checks for `hexalith` and the matching category topic (`hexalith-business-module` or `hexalith-technical-module`). An unavailable response stays unverified. Only a maintainer changes GitHub settings. Tool errors and failed issue updates exit 1 in either mode. The Monday workflow updates the job summary and looks through open issues by title before updating or creating the report.

## Update the organization pages

Work in a separate checkout of the organization’s public `.github` repository. The organization maintainer pins the direct Docs submodule and records the same full commit ID in `.github/docs-revision` after the security and Docs maintainers approve that revision for public links. A public branch tip alone cannot authorize an update. Leave nested submodules uninitialized.

From the Docs root, substitute the path to your organization checkout for `../github`.

```sh
python3 scripts/render_organization.py --repo-path ../github --write
python3 scripts/render_organization.py --repo-path ../github --check
```

The renderer reads the committed registry at the pin. It replaces only the text between the `hexalith-docs:begin` and `hexalith-docs:end` comments in `profile/README.md` and `CONTRIBUTING.md`. Both files need exactly one pair. Confirm every description and category before rendering. Add guide paths to the registry only when the guides exist. The read-only check fails on drift even when the shared documentation checker runs in warning mode.

Review the changed sections and verify the destinations signed out. Keep the Platform trial link withheld until both agent trials qualify on the same candidate. Verify community defaults in a participating repository before moving local contributor guidance into each repository’s development guide.

## Add a check

Use Python 3.12 or later and the standard library. Keep per-commit checks offline and add tests under `scripts/tests/`. For new scripts, use `--root` for the Docs hub, `--module` for a registry module name and `--repo-path` for a checkout path. Keep existing flags compatible. As a script approaches 1,000 lines, move reusable logic into focused modules. Register checkers in `DOCS_CHECKERS` so their rule IDs are tested against the standard.

## Validate registry sources

The `validate_registry.py --check-sources` audit compares your working registry and standard to Docs at `HEAD`, its gitlinks and the external revision recorded in that commit's launch ledger. A different checkout tip or a local file cannot supply missing evidence. Use ordinary Markdown links with readable text in “Start here” and the overview. Images and examples in inline code do not count as navigation. Keep the links and single rule table outside code fences, HTML comments and `<pre>` blocks.

The audit checks rule IDs in the Docs checker scripts, the pinned Builds checker and its Python helpers, and the pinned AI.Tools root instructions and `.github/copilot-instructions.md`. It requires `Github/lib/docs_check.py` in Builds and scans every Python file under `Github/lib/` except those in `tests/` directories. If a helper cites an unknown rule, check the file at the Builds revision pinned by Docs. Local edits to the Builds checkout cannot change the audit result.

Release manifests identify packages and their projects. The audit reads `PackageId` declarations in order, starting with the project filename without its extension. A later unconditional value replaces earlier assignments. If a conditional override leaves more than one possible ID, the audit fails. The audit also rejects a manifest project that unconditionally sets `IsPackable` to false. For directory inventories, the audit reads library projects and explicit `IsPackable` settings. For Builds, it checks packable tool projects locally. The HTTPS publication receipt still needs separate verification.

List each package project's own nonempty `README.md` in `projectReadmes`. The file must sit beside the pinned project and its parent directory must match that project's package ID. The publication verifier uses that directory name to select the README. Only packages without a project README use the nonempty repository root README.

## Review inventory and forecast capacity

Use a full-history checkout for owner review. Run the first command on each candidate, including after a pin or workflow change. Run the second on the maintainer's final commit. It fails while any description, category or inventory awaits confirmation.

```sh
python3 scripts/validate_registry.py --check-sources --forecast
python3 scripts/validate_registry.py --check-sources --check-catalog --forecast
```

You can preview local edits or use `--registry <path>` to try another registry. The forecast records the Docs commit in `docsRevision` and lists preview inputs in `previewInputs`. For the catalog check, the canonical registry, launch ledger, root README, overview and standard must each be regular files at that commit and match the local files byte for byte. The same check applies to `scripts/validate_registry.py`, `scripts/registry_sources.py`, `scripts/inventory.py`, `scripts/verify_published_readmes.py`, `scripts/verify_readme_samples.py`, `scripts/docs_paired_check.py`, `scripts/markdown_utils.py`, `scripts/check_output.py`, `scripts/calibrate_planning.py`, `scripts/live_link_check.py`, `scripts/render_organization.py` and `scripts/verify_agent_rules.py`. An alternate registry, a symlink or an untracked replacement fails the check even when Git reports a clean diff.

Deliver validator changes in a separate commit before the maintainer records the owner decisions. Freeze the maintainer commit and run the combined source, catalog and forecast checks on that exact revision. Preview results help plan work and cannot establish publication approval.

The JSON forecast lists open migrations, publishing repositories and package IDs awaiting verification. Proposed IDs count toward the workload. A pending empty inventory has an unknown count (`null`). The totals remain provisional while `inventoryComplete` is false. Use measured review, release and verification rates and the owners' available days to project finish dates.

Review each repository independently with its owner. Compare its forecast `sourceRevision` and every registry `packages.ids` entry with the pinned source. Ask the owner to approve that exact set, including an explicit `[]` for a repository without packages. Coordinate the ledger row with the migration owner.

Only a maintainer records an owner's approval. In `packages.ownerConfirmation`, record `status` as `confirmed`, `sourceRevision` as the full approved commit SHA and `ids` as a separate copy of the exact approved package set. Missing confirmation, a changed set or a changed source requires fresh review. An exposure review supplies no package approval.

For Docs, record the reviewed revision in a later commit with unchanged package inputs. The offline check verifies ancestry and compares package inputs whenever history is available. If those inputs changed, return the ledger row to pending. Include the ledger reset in the same commit as changes to managed workflow files. A local preview can verify a pending reset alongside tracked workflow edits without granting inventory credit. When a shallow checkout lacks the history, the default check still validates the recorded approval and ledger for consistency. It counts Docs as pending and grants no exemption or verification credit. Each of `--check-sources`, `--forecast` and `--check-catalog` requires the approved Docs commit and its history locally.

Keep the corresponding launch ledger row at `Pending (N proposed)` until approval. For zero proposed IDs, keep package evidence at `Pending`. After approval use `Confirmed (N)` and record `0 of N verified`. Only `Confirmed (0)` qualifies for `Not applicable`. Keep the migration open until inventory and verification are complete.

For positive progress, write `1 of 2 verified v1.2.3 <sourceRevision> Package.One,Package.Two` in the verified republish count cell. Use the actual stable release version, full approved SHA and **all** approved IDs separated by commas without spaces. The version follows the publication verifier's syntax with an optional leading `v` in the ledger. Build metadata such as `+ci.42` is valid. Empty components and underscores fail. Reset credit when the revision or package set changes, even when the count stays the same.

Leave Level 1 acceptance blank or `Pending` until the rendered page review, inventory approval and package verification are complete. Record each passing run with its full commit SHA and actual GitHub Actions run ID. The offline check validates the recorded revisions and link formats. Inspect the runs separately to confirm the results.

- **Readability** — `Passed <reviewRevision> [Docs](https://github.com/Hexalith/Hexalith.Docs/actions/runs/<id>)`
- **Hosted docs check** — `Passed <sourceRevision> [fail-mode](https://github.com/Hexalith/<repository>/actions/runs/<id>)`

For a module, `reviewRevision` identifies the Docs acceptance commit in local Docs history. That commit must pin the module's hosted `sourceRevision` through a direct gitlink or the external BmadSkills record. The hosted SHA must still match the module's current pin.

For Docs itself, use the reviewed Docs SHA in both cells. Its package approval can refer to an earlier commit. Record the reviewed Docs SHA in a later ledger entry. The validator checks ancestry and compares the root README, guides, registry, templates, validation scripts, workflow and package inputs, submodule declarations, direct gitlinks and external BmadSkills pin. A ledger update alone can preserve the review. A change to any of those inputs requires fresh reviews.

The forecast reports `reviewRevision` only for a closed migration. If shallow CI lacks the reviewed Docs history, the offline check still checks both links and leaves the migration open. The source, forecast and catalog commands require that history locally.

Renew both reviews when the source changes. To close a migration, enter a valid calendar date and reviewer role in the form `YYYY-MM-DD / reviewer role`.

The primary package and quickstart selections are editorial proposals until approved. An empty quickstart list selects “Start here.” A null category or badge source awaits evidence. Paths for guides, AppHosts and containers refer to checked-in files. CI ownership describes the intended delivery owner. Each module's actual workflow determines current enforcement.

## Review a change

Review the README in GitHub's Markdown preview and follow every changed link. For a package README, inspect the README file selected by the package's nuspec and run the displayed example in a fresh consumer project against packages built from the same source.

Use `--extract-only` to check example structure offline without the .NET SDK. Group consecutive `csharp` blocks before one `text` block with the expected output. Put an optional prompt in a separate `text` block after the output. Select a tool-only publisher with `--module`. The verifier checks “Use the tool” for an install command, the first invocation and expected output. Run that command separately to confirm the tool works.

Install the .NET 11 SDK to pack projects or run C# examples. Before using `--pack`, run `dotnet restore` in the publisher checkout. The verifier checks the selected SDK there before packing and in each isolated consumer before restore. Consumers target only `net11.0`. Omit `--tfm` or specify `--tfm net11.0`.

```sh
python3 scripts/verify_readme_samples.py --repo <repo-path> --extract-only
python3 scripts/verify_readme_samples.py --module Hexalith.McpCli --extract-only
python3 scripts/verify_readme_samples.py --repo <repo-path> --pack
python3 scripts/verify_readme_samples.py --module Hexalith.Commons --local-feed <feed-dir>
```

The verifier runs `dotnet pack --no-restore` in Release configuration at a unique local version in a fresh temporary feed. Combine `--pack` with `--local-feed <feed-dir>` to export the new archives after verification. The verifier compares each archive’s declared README with its mapped source before running the examples.

Each consumer starts with an empty private `NUGET_PACKAGES` cache. Restore clears inherited sources and fallback folders. It uses only `local-sample-feed` for every verified package ID, including transitive dependencies, and NuGet.org for external dependencies and framework targeting packs. Set `--upstream <url-or-directory>` to replace NuGet.org. Consumer restore can contact that source even with `--local-feed`. Missing or substituted local versions fail verification before the sample runs.

Once the maintainer starts a release, use `--module` to check a publisher whose [forecast](#review-inventory-and-forecast-capacity) shows `inventory` as `confirmed`. Other rows can remain pending. The all-repository check requires every inventory to be current.

```sh
python3 scripts/verify_published_readmes.py
python3 scripts/verify_published_readmes.py --module Hexalith.Commons --revision <tag-or-sha> --version <published-stable-version> --json
python3 scripts/verify_published_readmes.py --module Hexalith.Commons --local-feed <feed-dir>
```

For release verification, the script checks the committed forecast before contacting NuGet and reads the mapped READMEs at the confirmed source. A release tag or SHA passed with `--revision` must resolve to that same commit. A historical `ownerConfirmation` alone cannot authorize a receipt.

Previews skip the forecast check and produce no candidate receipts. Use `--local-feed <dir>` to compare archives offline. Previews with `--working-tree` or an alternate registry still contact NuGet unless you also specify a local feed.

Before entering credit, rerun the source forecast with no preview inputs. Match the receipt's module and full SHA to the confirmed row and every package ID to that commit's registry. Inspect each rendered GitHub and NuGet.org page and its links. For Builds, include migrated READMEs in the next qualifying release and check its HTTPS receipt separately. Hold documentation-triggered McpCli republishes until the owners reconcile the paired publisher workflow.

For the documentation checks, initialize Builds and the target repository, then run from the Docs root:

```sh
python3 references/Hexalith.Builds/Github/lib/docs_check.py --root . --mode warn --repository Hexalith/Hexalith.Docs
python3 references/Hexalith.Builds/Github/lib/docs_check.py --root references/Hexalith.Commons --mode warn
```

To reproduce the hosted Docs check, use the same Docs commit and check that the Builds gitlink matches the checkout revision in `.github/workflows/documentation.yml`. The checker reads the mode, page profile and suppressions from the committed `.github/hexalith-docs.json`. If the validator reports a missing module or path, compare the registry entry with the direct repository's gitlink and source tree. Correct the inventory or the guide in its owning repository.
