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

The guide is Markdown rendered by GitHub. Run the offline checks after each change. They check the “Start here” links, rule table, registry and launch inventory together. CI runs these checks without submodules.

```sh
python3 scripts/validate_registry.py
python3 -m unittest discover -s scripts/tests
```

For a source audit, initialize the direct dependencies once. Make sure the sibling BmadSkills repository contains the external commit listed by `--forecast`. The validator reads local Git objects and never fetches missing revisions.

```sh
git -c submodule.recurse=false -c fetch.recurseSubmodules=false submodule update --init
python3 scripts/validate_registry.py --check-sources
```

The audit compares your working registry and standard to Docs at `HEAD`, its gitlinks and the external revision recorded in that commit's launch ledger. A different checkout tip or a local file cannot supply missing evidence. The audit resolves rule IDs in the Builds checker and AI.Tools instructions against the standard.

Release manifests identify packages and their projects. The audit rejects a manifest project that unconditionally sets `IsPackable` to false. For directory inventories, the audit reads library projects and explicit `IsPackable` settings. For Builds, it checks packable tool projects locally. The HTTPS publication receipt still needs separate verification. List each package project's own nonempty `README.md` in `projectReadmes`. Only packages without a project README use the repository root README.

## Review inventory and forecast capacity

Run the workload forecast before scheduling reviews. Use `--check-catalog` as a separate publication check. It fails while any description, category or inventory awaits confirmation.

```sh
python3 scripts/validate_registry.py --forecast
python3 scripts/validate_registry.py --check-sources --check-catalog
```

The JSON forecast lists open migrations, publishing repositories and package IDs awaiting verification. Proposed IDs count toward the workload. A pending empty inventory has an unknown count (`null`). The totals remain provisional while `inventoryComplete` is false. Use measured review, release and verification rates and the owners' available days to project finish dates.

Only a maintainer records an owner's approval. In `packages.ownerConfirmation`, record `status` as `confirmed`, `sourceRevision` as the full approved commit SHA and `ids` as a separate copy of the exact approved package set. Missing confirmation, a changed set or a changed source requires fresh review. An exposure review supplies no package approval.

For Docs, record the reviewed revision in a later commit with unchanged package inputs. The default check validates the evidence format, package set and ledger in a shallow checkout. Each of `--check-sources`, `--forecast` and `--check-catalog` also requires the approved Docs commit and its history locally to verify ancestry and unchanged package inputs.

Keep the corresponding launch ledger row at `Pending (N proposed)` until approval. For zero proposed IDs, keep package evidence at `Pending`. After approval use `Confirmed (N)` and record `0 of N verified`. Only `Confirmed (0)` qualifies for `Not applicable`. Keep the migration open until inventory and verification are complete.

For positive progress, write `1 of 2 verified v1.2.3 <sourceRevision> Package.One,Package.Two` in the verified republish count cell. Use the actual release version, full approved SHA and **all** approved IDs separated by commas without spaces. Reset credit when the revision or package set changes, even when the count stays the same.

The primary package and quickstart selections are editorial proposals until approved. An empty quickstart list selects “Start here.” A null category or badge source awaits evidence. Paths for guides, AppHosts and containers refer to checked-in files. CI ownership describes the intended delivery owner. Each module's actual workflow determines current enforcement.

## Review a change

Review the README in GitHub's Markdown preview and follow every changed link. For a package README, inspect the README file selected by the package's nuspec and run the displayed example in a fresh consumer project. Once the maintainer starts the release, check the listed stable package archives against the source READMEs. From the Docs root, the following command checks both pilots:

```sh
python3 scripts/verify_published_readmes.py
```

For one release, add `--module Hexalith.Commons --version <published-stable-version>`. Then inspect the public NuGet page for rendering and working links.

For the pilot documentation checks, initialize Builds and the target repository, then run from the Docs root:

```sh
python3 references/Hexalith.Builds/Github/lib/docs_check.py --root references/Hexalith.Commons --mode warn
```

The pilot checker becomes available to other checkouts after the corresponding Builds revision is delivered. If the validator reports a missing module or path, compare the registry entry with the direct repository's gitlink and source tree. Correct the inventory or the guide in its owning repository.
