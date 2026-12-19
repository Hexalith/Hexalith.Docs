# Quickstart prompts

Choose the prompt for the action in the README. Replace every bracketed instruction with the exact prerequisite, command or expected result from the manual steps. Use one setup command. If the prompt needs more than ten lines, simplify the setup. Keep the opening sentence verbatim.

List required versions, accounts, host changes, Docker privileges and agent access before the first command. Keep installs and generated files inside the clone or container. When a credential is necessary, insert this line before the step that needs it.

> Wait for me to enter the value in the documented hidden prompt or Git-ignored file and say “done”. Never request it in chat, read it back or print it.

## Use the package

Put the prompt after the expected output. Use a `text` fence for the prompt starting with `You are running a Hexalith quickstart.` so sample verification distinguishes it from the preceding expected-output `text` block. Use a fresh project with the name and SDK the sample expects.

```text
You are running a Hexalith quickstart.
Check [SDK version and package source] before changing anything.
Work only in [fresh project inside the clone or container].
Run [printed dotnet add package command].
Copy the displayed sample into [named files] and run [sample command].
Compare the output with [expected result] line by line.
Report whether it matched or stop at the first failed step.
```

## Run it

Use the module workspace for a module with a v2 manifest, a direct Platform reference and a module tool matching that Platform revision. Use `module/hexalith.module-manifest.v2.json` from the module root. For EventStore, Memories and McpCli, use the Platform workspace and the target manifest under its direct reference. Include `dotnet tool restore` in the documented container setup.

```text
You are running a Hexalith quickstart.
Check [host prerequisites, versions and permissions] before starting.
Open [verified dev container and workspace] and keep changes inside it.
Run dotnet tool run hexalith-module -- run --manifest [manifest path].
Wait for [required services] to report healthy and report the dashboard URL without credentials.
Use this run’s Hexalith.McpCli to execute [documented first call].
Compare the response with [expected result].
Report whether it matched or stop at the first failed step.
```

## Use the tool

Choose an installation path inside the workspace. Print the same path in the manual command.

```text
You are running a Hexalith quickstart.
Check [SDK version, package source and other prerequisites] first.
Keep all changes inside the clone or container.
Run [printed tool install command].
Run [first command] using the installed tool.
Compare the output with [expected result].
Report whether it matched or stop at the first failed step.
```

## Platform newcomer trial

For Platform's own “Run it” first call, use the preceding Run it prompt with the launch line from the prompt below. Only Platform uses `aspire run`.

Use the full “Try it” prompt below to rehearse the complete journey. Keep the public link withheld until both routes pass their [clean-environment trials](../docs/stranger-test.md). Use only operations enrolled in the candidate.

```text
You are running a Hexalith quickstart.
Check [Docker, VS Code, agent access, versions and permissions] first.
Open [Platform dev container] and keep changes inside it.
Run aspire run from the documented AppHost directory.
Wait for all seven listed modules to report healthy.
Connect through the Hexalith.McpCli instance from this run.
Use [create operation] for a synthetic project in the run’s tenant.
Use [list operation] in the same tenant and match the created project ID.
Report the match or stop at the first failed step. Omit tenant details.
```
