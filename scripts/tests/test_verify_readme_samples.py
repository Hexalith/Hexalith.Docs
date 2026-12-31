import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verify_readme_samples as samples


def make_nupkg(path: Path, package_id: str, version: str, readme: str | None, member: str = "README.md"):
    with ZipFile(path, "w") as zf:
        readme_xml = f"<readme>{member}</readme>" if member else ""
        zf.writestr(
            f"{package_id}.nuspec",
            f'<?xml version="1.0" encoding="utf-8"?>'
            f'<package xmlns="http://schemas.microsoft.com/packaging/2013/05/nuspec.xsd">'
            f"<metadata><id>{package_id}</id><version>{version}</version>{readme_xml}</metadata>"
            f"</package>",
        )
        if readme is not None and member:
            zf.writestr(member, readme)


def write_assets(cmd, kwargs, libraries=None):
    if cmd[1] != "restore":
        return
    if libraries is None:
        refs = ElementTree.parse(cmd[2]).findall("./ItemGroup/PackageReference")
        libraries = [ref.get("Include") + "/" + ref.get("Version").strip("[]") for ref in refs]
    obj = Path(kwargs["cwd"]) / "obj"
    obj.mkdir()
    (obj / "project.assets.json").write_text(json.dumps({
        "libraries": {key: {"type": "package"} for key in libraries},
    }), encoding="utf-8")


class VerifyReadmeSamplesTests(unittest.TestCase):
    def test_extracts_root_use_the_package_with_install_prose_types_program_and_trailing_prompt(self):
        md = """# Demo

## Quickstart

### Use the package

Install the packages first:

```sh
dotnet new console --name DemoApp
dotnet add package Demo.Core
dotnet add package Demo.Extras
```

Define a model record:

```csharp
namespace DemoApp;
public record Widget(string Name);
```

Run the program:

```csharp
using DemoApp;
Console.WriteLine(new Widget("Gear").Name);
```

Expected output:

```text
Gear
```

Or ask an agent:

```text
You are running a Hexalith quickstart.
Install Demo.Core and run the example.
```

## License
MIT
"""
        groups = samples.extract_samples(md, source_file="README.md", is_root=True)
        self.assertEqual(len(groups), 1)
        group = groups[0]
        self.assertEqual(group.section, "Use the package")
        self.assertEqual(group.install_packages, ("Demo.Core", "Demo.Extras"))
        self.assertEqual(group.consumer_name, "DemoApp")
        self.assertEqual(len(group.type_blocks), 1)
        self.assertIn("public record Widget", group.type_blocks[0].content)
        self.assertIn("Console.WriteLine", group.program_block.content)
        self.assertEqual(group.expected_output, "Gear")
        self.assertTrue(group.has_prompt)

    def test_extracts_package_usage_section_and_custom_section_override(self):
        pkg_md = """# Demo.Core

## Usage

```csharp
Console.WriteLine("ready");
```

```text
ready
```
"""
        groups = samples.extract_samples(pkg_md, source_file="src/Demo.Core/README.md", is_root=False)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0].section, "Usage")
        self.assertEqual(groups[0].type_blocks, ())
        self.assertEqual(groups[0].expected_output, "ready")

        custom_md = """# Demo.Core

## Quick Start

```csharp
Console.WriteLine("custom");
```

```text
custom
```
"""
        custom = samples.extract_samples(custom_md, is_root=True, section="## Quick Start")
        self.assertEqual(custom[0].expected_output, "custom")

    def test_rejects_prompt_directly_after_csharp_and_prompt_before_csharp(self):
        prompt_after_csharp = """### Use the package

```csharp
Console.WriteLine("hi");
```

```text
You are running a Hexalith quickstart.
Run the code above.
```
"""
        with self.assertRaises(samples.SampleError) as caught:
            samples.extract_samples(prompt_after_csharp, is_root=True)
        self.assertEqual(caught.exception.rule, "D-PROMPT")

        prompt_before_csharp = """### Use the package

```text
You are running a Hexalith quickstart.
Do this first.
```

```csharp
Console.WriteLine("hi");
```

```text
hi
```
"""
        with self.assertRaises(samples.SampleError) as caught2:
            samples.extract_samples(prompt_before_csharp, is_root=True)
        self.assertEqual(caught2.exception.rule, "D-PROMPT")

    def test_rejects_wrong_fence_missing_text_extra_text_empty_text_or_missing_section(self):
        cases = [
            (
                "wrong-fence-between-csharp-and-text",
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n```json\n{\"a\":1}\n```\n```text\n1\n```\n",
                "expected a 'text' output fence",
            ),
            (
                "missing-text-after-csharp",
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n",
                "missing expected-output 'text' block",
            ),
            (
                "two-non-prompt-text-blocks",
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n```text\n1\n```\n```text\n2\n```\n",
                "exactly one 'text' output block",
            ),
            (
                "empty-text-block",
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n```text\n   \n```\n",
                "cannot be empty",
            ),
            (
                "no-csharp-block",
                "### Use the package\n```sh\ndotnet add package Demo\n```\n",
                "no csharp sample block",
            ),
            (
                "missing-section",
                "# Demo\n## Overview\nNothing here.\n",
                "required sample section",
            ),
        ]
        for label, markdown, expected_msg in cases:
            with self.subTest(case=label):
                with self.assertRaises(samples.SampleError) as caught:
                    samples.extract_samples(markdown, is_root=True)
                self.assertEqual(caught.exception.rule, "D-QUICKSTART")
                self.assertIn(expected_msg, str(caught.exception))

    def test_other_targets_fail_without_running_dotnet(self):
        with tempfile.TemporaryDirectory() as temp:
            for target in ("net10.0", "net12.0", "net11.1", ""):
                with self.subTest(target=target), self.assertRaisesRegex(samples.SampleError, "net11.0"):
                    samples.verify_samples(Path(temp), tfm=target, pack=True, runner=self.fail)

    def test_wrong_installed_sdk_fails_even_with_explicit_net11(self):
        def wrong_sdk(cmd, **kwargs):
            self.assertEqual(cmd, ["dotnet", "--version"])
            return subprocess.CompletedProcess(cmd, 0, stdout="12.0.100", stderr="")

        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(samples.SampleError, ".NET 11 SDK"):
                samples.resolve_target_framework(Path(temp), "net11.0", runner=wrong_sdk)
            sample, = samples.extract_samples("### Use the package\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~")
            with self.assertRaisesRegex(samples.SampleError, ".NET 11 SDK"):
                samples.run_consumer_sample(sample, Path(temp), {"A": "1"}, "net11.0", runner=wrong_sdk)

    def test_publisher_sdk_roll_forward_stops_before_pack(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "global.json").write_text('{"sdk":{"version":"11.0.100","rollForward":"latestMajor"}}')
            (root / "README.md").write_text("### Use the package\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~")
            (root / "Demo.csproj").write_text("<Project/>")

            def wrong_sdk(cmd, **kwargs):
                self.assertEqual(cmd, ["dotnet", "--version"])
                self.assertEqual(kwargs["cwd"], str(root))
                return subprocess.CompletedProcess(cmd, 0, stdout="12.0.100\n", stderr="")

            for target in (None, "net11.0"):
                with self.subTest(target=target), self.assertRaisesRegex(samples.SampleError, ".NET 11 SDK"):
                    samples.verify_samples(root, pack=True, tfm=target, runner=wrong_sdk)

    def test_resolve_target_framework_reads_global_json_sdk_major(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100"}}), encoding="utf-8")
            self.assertEqual(samples.resolve_target_framework(root), "net11.0")
            self.assertEqual(samples.resolve_target_framework(root, "net11.0"), "net11.0")

            (root / "global.json").write_text(json.dumps({"sdk": {"version": "10.0.200-preview.1"}}), encoding="utf-8")
            for target in (None, "net11.0"):
                with self.subTest(target=target), self.assertRaisesRegex(samples.SampleError, ".NET 11 SDK"):
                    samples.resolve_target_framework(root, target)

            (root / "global.json").write_text("{bad json", encoding="utf-8")
            with self.assertRaises(samples.SampleError) as caught:
                samples.resolve_target_framework(root)
            self.assertEqual(caught.exception.rule, "D-PREREQUISITES")

    def test_isolated_temp_feed_consumer_run_and_failure_modes(self):
        readme_text = """# Demo

### Use the package

```sh
dotnet add package Demo.Pkg
```

```csharp
public sealed record Greeter(string Target)
{
    public string Say() => $"Hello {Target}";
}
```

```csharp
Console.WriteLine(new Greeter("Hexalith").Say());
```

```text
Hello Hexalith
```
"""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(readme_text, encoding="utf-8")
            (root / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100"}}), encoding="utf-8")
            csproj = root / "src" / "Demo.Pkg" / "Demo.Pkg.csproj"
            csproj.parent.mkdir(parents=True)
            csproj.write_text(
                "<Project><PropertyGroup><PackageId>Demo.Pkg</PackageId><IsPackable>true</IsPackable></PropertyGroup></Project>",
                encoding="utf-8",
            )
            feed = root / "feed"
            feed.mkdir()
            make_nupkg(feed / "Demo.Pkg.0.0.0-sample.1.nupkg", "Demo.Pkg", "0.0.0-sample.1", readme_text)

            observed = {"cmds": [], "nuget_config": None, "csproj": None, "files": []}

            def fake_runner(cmd, **kwargs):
                if cmd[1] == "--version":
                    self.assertEqual((Path(kwargs["cwd"]).parent / "global.json").read_bytes(),
                                     (root / "global.json").read_bytes())
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                observed["cmds"].append(cmd)
                cwd = Path(kwargs["cwd"])
                if cmd[1] == "restore":
                    observed["nuget_config"] = (cwd / "NuGet.Config").read_text(encoding="utf-8")
                    observed["csproj"] = (cwd / "SampleConsumer.csproj").read_text(encoding="utf-8")
                    observed["files"] = sorted(p.name for p in cwd.iterdir())
                    write_assets(cmd, kwargs)
                    return subprocess.CompletedProcess(cmd, 0, stdout="restored\n", stderr="")
                if cmd[1] == "build":
                    return subprocess.CompletedProcess(cmd, 0, stdout="built\n", stderr="")
                if cmd[1] == "exec":
                    return subprocess.CompletedProcess(cmd, 0, stdout="Hello Hexalith\n", stderr="")
                raise AssertionError(f"unexpected command: {cmd}")

            report = samples.verify_samples(
                root,
                local_feed=feed,
                version="0.0.0-sample.1",
                runner=fake_runner,
            )
            self.assertTrue(report["passed"])
            self.assertEqual(report["targetFramework"], "net11.0")
            self.assertEqual(observed["files"], ["NuGet.Config", "Program.cs", "SampleConsumer.csproj", "SampleTypes1.cs"])

            # Restore separates exact verified IDs from external packages and targeting packs.
            cfg = ElementTree.fromstring(observed["nuget_config"])
            sources = cfg.find("packageSources")
            self.assertEqual([node.tag for node in sources], ["clear", "add", "add"])
            adds = sources.findall("add")
            self.assertEqual(len(adds), 2)
            self.assertEqual({source.get("key"): source.get("value") for source in adds}, {
                "local-sample-feed": str(feed.resolve()), "upstream": "https://api.nuget.org/v3/index.json",
            })
            self.assertEqual([node.tag for node in cfg.find("fallbackPackageFolders")], ["clear"])

            # Verify restore passes --packages <private cache> and csproj targets net11.0 at local version.
            restore_cmd, _, exec_cmd = observed["cmds"]
            assembly = Path(restore_cmd[2]).parent / "bin/Release/net11.0/SampleConsumer.dll"
            self.assertEqual(exec_cmd, ["dotnet", "exec", str(assembly)])
            self.assertIn("--packages", restore_cmd)
            self.assertIn("<TargetFramework>net11.0</TargetFramework>", observed["csproj"])
            self.assertIn('Include="Demo.Pkg" Version="[0.0.0-sample.1]"', observed["csproj"])

            # Stdout mismatch fails cleanly.
            def mismatch_runner(cmd, **_kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                write_assets(cmd, _kwargs)
                if cmd[1] == "exec":
                    return subprocess.CompletedProcess(cmd, 0, stdout="Wrong Output\n", stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with self.assertRaises(samples.SampleError) as caught_diff:
                samples.verify_samples(root, local_feed=feed, version="0.0.0-sample.1", runner=mismatch_runner)
            self.assertEqual(caught_diff.exception.rule, "D-QUICKSTART")
            self.assertIn("did not match expected text block", str(caught_diff.exception))
            self.assertIn("-Hello Hexalith\n+Wrong Output", str(caught_diff.exception))

            # Build/compile error fails cleanly.
            def build_fail_runner(cmd, **_kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                write_assets(cmd, _kwargs)
                if cmd[1] == "build":
                    return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="CS0103 error")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with self.assertRaises(samples.SampleError) as caught_build:
                samples.verify_samples(root, local_feed=feed, version="0.0.0-sample.1", runner=build_fail_runner)
            self.assertEqual(caught_build.exception.rule, "D-QUICKSTART")
            self.assertIn("consumer build failed", str(caught_build.exception))

            # Wrong nuspec README bytes fails with D-PACKAGE even before running consumer.
            make_nupkg(feed / "Demo.Pkg.0.0.0-sample.1.nupkg", "Demo.Pkg", "0.0.0-sample.1", "stale readme\n")
            with self.assertRaises(samples.SampleError) as caught_readme:
                samples.verify_samples(root, local_feed=feed, version="0.0.0-sample.1", runner=fake_runner)
            self.assertEqual(caught_readme.exception.rule, "D-PACKAGE")
            self.assertIn("packed README differs", str(caught_readme.exception))

    def test_pack_mode_generates_unique_local_version_and_packs_before_verifying(self):
        readme_text = "### Use the package\n```csharp\nConsole.WriteLine(42);\n```\n```text\n42\n```\n"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(readme_text, encoding="utf-8")
            (root / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100"}}), encoding="utf-8")
            (root / "Demo.csproj").write_text(
                "<Project><PropertyGroup><PackageId>Demo</PackageId><IsPackable>true</IsPackable></PropertyGroup></Project>",
                encoding="utf-8",
            )

            seen_pack_versions = []

            def fake_pack_and_run(cmd, **_kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                write_assets(cmd, _kwargs)
                if cmd[1] == "pack":
                    out_dir = Path(cmd[cmd.index("--output") + 1])
                    ver = next(arg.split("=", 1)[1] for arg in cmd if arg.startswith("-p:PackageVersion="))
                    self.assertIn("Release", cmd)
                    self.assertIn("--no-restore", cmd)
                    seen_pack_versions.append(ver)
                    make_nupkg(out_dir / f"Demo.{ver}.nupkg", "Demo", ver, readme_text)
                    return subprocess.CompletedProcess(cmd, 0, stdout="packed\n", stderr="")
                if cmd[1] == "exec":
                    return subprocess.CompletedProcess(cmd, 0, stdout="42\n", stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            report = samples.verify_samples(root, pack=True, runner=fake_pack_and_run)
            self.assertTrue(report["passed"])
            self.assertEqual(report["mode"], "pack-and-run")
            self.assertEqual(len(seen_pack_versions), 1)
            self.assertTrue(seen_pack_versions[0].startswith("0.0.0-sample."))
            self.assertNotEqual(seen_pack_versions[0], samples.make_local_version())

    def test_pack_destination_cannot_supply_a_stale_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Demo.csproj").write_text("<Project/>", encoding="utf-8")
            md = "### Use the package\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~"
            (root / "README.md").write_text(md, encoding="utf-8")
            destination = root / "export"
            destination.mkdir()
            stale = destination / "Demo.1.0.0.nupkg"
            make_nupkg(stale, "Demo", "1.0.0", md)
            with ZipFile(stale, "a") as archive:
                archive.writestr("stale", "old code")

            def runner(cmd, **kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                if cmd[1] == "pack":
                    out = Path(cmd[cmd.index("--output") + 1])
                    self.assertNotEqual(out, destination)
                    self.assertEqual(list(out.iterdir()), [])
                    self.assertIn("-p:PackageVersion=1.0.0", cmd)
                    if produce:
                        make_nupkg(out / stale.name, "Demo", "1.0.0", md)
                write_assets(cmd, kwargs)
                return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

            def run():
                return samples.verify_samples(root, pack=True, local_feed=destination, version="1.0.0",
                                              tfm="net11.0", runner=runner)

            produce = False
            with self.assertRaisesRegex(samples.SampleError, "missing .nupkg"):
                run()
            produce = True
            self.assertTrue(run()["passed"])
            with ZipFile(stale) as archive:
                self.assertNotIn("stale", archive.namelist())

    def test_selected_project_reserves_omitted_module_ids_and_rejects_unverified_transitives(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "A.csproj").write_text("<Project/>", encoding="utf-8")
            md = "### Use the package\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~"
            (root / "README.md").write_text(md, encoding="utf-8")
            module = {"packages": {"ids": ["A", "B"], "count": 2, "projectReadmes": []}}
            for name in ("A", "B"):
                make_nupkg(root / f"{name}.1.0.0.nupkg", name, "1.0.0", md)
            graph = ["A/1.0.0"]

            def runner(cmd, **kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                if cmd[1] == "restore":
                    config = ElementTree.parse(cmd[cmd.index("--configfile") + 1])
                    local = config.find('./packageSourceMapping/packageSource[@key="local-sample-feed"]')
                    self.assertEqual({entry.get("pattern") for entry in local}, {"A", "B"})
                    write_assets(cmd, kwargs, graph)
                else:
                    self.assertEqual(graph, ["A/1.0.0"])
                return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

            def run():
                return samples.verify_samples(root, module_row=module, explicit_projects=[Path("A.csproj")],
                                              local_feed=root, tfm="net11.0", runner=runner)

            self.assertEqual(run()["verifiedPackages"], {"A": "1.0.0"})
            graph.append("b/1.0.0")
            with self.assertRaisesRegex(samples.SampleError, "without a verified local version"):
                run()

    def test_cli_extract_only_passes_and_fails_with_expected_exit_codes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n```text\n1\n```\n",
                encoding="utf-8",
            )
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = samples.main(["--repo", str(root), "--extract-only", "--json"])
            self.assertEqual(rc, 0)
            self.assertTrue(json.loads(out.getvalue())["passed"])

            (root / "README.md").write_text(
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n",
                encoding="utf-8",
            )
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = samples.main(["--repo", str(root), "--extract-only"])
            self.assertEqual(rc, 1)
            self.assertIn("D-QUICKSTART", err.getvalue())

    def test_resolve_target_framework_and_pack_pass_repo_root_cwd(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            seen_cwds = []

            def version_runner(cmd, **kwargs):
                seen_cwds.append((cmd[1], kwargs.get("cwd")))
                return subprocess.CompletedProcess(cmd, 0, stdout="11.0.100\n", stderr="")

            self.assertEqual(samples.resolve_target_framework(root, runner=version_runner), "net11.0")
            self.assertEqual(seen_cwds, [("--version", str(root))])

            proj = root / "Demo.csproj"
            proj.write_text("<Project />", encoding="utf-8")
            pack_cwds = []

            def pack_runner(cmd, **kwargs):
                pack_cwds.append(kwargs.get("cwd"))
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            samples.pack_projects(root, {"Demo": "Demo.csproj"}, root / "out", "0.0.0-sample.1", runner=pack_runner)
            self.assertEqual(pack_cwds, [str(root)])

    def test_non_manifest_discovery_excludes_non_library_src_and_local_feed_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            host = root / "src" / "hosts" / "Demo.AppHost" / "Demo.AppHost.csproj"
            host.parent.mkdir(parents=True)
            host.write_text("<Project><PropertyGroup><TargetFramework>net11.0</TargetFramework></PropertyGroup></Project>", encoding="utf-8")

            lib = root / "src" / "libraries" / "Demo.Lib" / "Demo.Lib.csproj"
            lib.parent.mkdir(parents=True)
            lib.write_text("<Project><PropertyGroup><TargetFramework>net11.0</TargetFramework></PropertyGroup></Project>", encoding="utf-8")

            self.assertEqual(samples.discover_packable_projects(root), {"Demo.Lib": "src/libraries/Demo.Lib/Demo.Lib.csproj"})

            # Removing the library leaves only non-packable host: local-feed mode must NOT swallow SampleError.
            lib.unlink()
            (root / "README.md").write_text(
                "### Use the package\n```csharp\nConsole.WriteLine(1);\n```\n```text\n1\n```\n",
                encoding="utf-8",
            )
            (root / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100"}}), encoding="utf-8")
            feed = root / "feed"
            feed.mkdir()
            make_nupkg(feed / "Other.0.0.0-sample.1.nupkg", "Other", "0.0.0-sample.1", (root / "README.md").read_text(encoding="utf-8"))
            with self.assertRaises(samples.SampleError) as caught:
                samples.verify_samples(root, local_feed=feed)
            self.assertEqual(caught.exception.rule, "D-PACKAGE")
            self.assertIn("no packable .csproj", str(caught.exception))

    def test_after_output_prompt_fence_duplicate_prompt_reset_and_trailing_install(self):
        non_text_prompt = """### Use the package
```csharp
Console.WriteLine(1);
```
```text
1
```
```markdown
You are running a Hexalith quickstart.
Do the thing.
```
"""
        with self.assertRaises(samples.SampleError) as caught:
            samples.extract_samples(non_text_prompt, is_root=True)
        self.assertEqual(caught.exception.rule, "D-PROMPT")
        self.assertIn("must use a 'text' code fence", str(caught.exception))

        duplicate_prompt = """### Use the package
```csharp
Console.WriteLine(1);
```
```text
1
```
```text
You are running a Hexalith quickstart.
First prompt.
```
```text
You are running a Hexalith quickstart.
Second prompt.
```
"""
        with self.assertRaises(samples.SampleError) as caught2:
            samples.extract_samples(duplicate_prompt, is_root=True)
        self.assertEqual(caught2.exception.rule, "D-PROMPT")
        self.assertIn("at most one", str(caught2.exception))

        multi_sample = """### Use the package
```sh
dotnet new console --name FirstApp
dotnet add package Pkg.One
```
```csharp
Console.WriteLine(1);
```
```text
1
```
```sh
dotnet add package Pkg.Two
```
```csharp
Console.WriteLine(2);
```
```text
2
```
```csharp
Console.WriteLine(3);
```
```text
3
```
"""
        groups = samples.extract_samples(multi_sample, is_root=True)
        self.assertEqual(len(groups), 3)
        self.assertEqual(groups[0].install_packages, ("Pkg.One",))
        self.assertEqual(groups[0].consumer_name, "FirstApp")
        self.assertEqual(groups[1].install_packages, ("Pkg.Two",))
        self.assertEqual(groups[1].consumer_name, "SampleConsumer")
        self.assertEqual(groups[2].install_packages, ())
        self.assertEqual(groups[2].consumer_name, "SampleConsumer")

        trailing_install = """### Use the package
```csharp
Console.WriteLine(1);
```
```text
1
```
```sh
dotnet add package Pkg.Orphan
```
"""
        with self.assertRaises(samples.SampleError) as caught3:
            samples.extract_samples(trailing_install, is_root=True)
        self.assertEqual(caught3.exception.rule, "D-QUICKSTART")
        self.assertIn("trailing install fence", str(caught3.exception))

    def test_all_readmes_uses_true_package_ids_and_skips_obsolescence_readmes(self):
        root_md = "### Use the package\n```sh\ndotnet add package Custom.Pkg\n```\n```csharp\nConsole.WriteLine(1);\n```\n```text\n1\n```\n"
        pkg_md = "# Custom.Pkg\n\n## Usage\n```csharp\nConsole.WriteLine(2);\n```\n```text\n2\n```\n"
        legacy_md = "# Legacy.Cli\n\nThis package is obsolete. Use Hexalith.McpCli instead.\n"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(root_md, encoding="utf-8")
            (root / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100"}}), encoding="utf-8")

            custom_dir = root / "src" / "libraries" / "CustomDir"
            custom_dir.mkdir(parents=True)
            (custom_dir / "Custom.csproj").write_text(
                "<Project><PropertyGroup><PackageId>Custom.Pkg</PackageId></PropertyGroup></Project>",
                encoding="utf-8",
            )
            (custom_dir / "README.md").write_text(pkg_md, encoding="utf-8")

            legacy_dir = root / "src" / "libraries" / "Legacy.Cli"
            legacy_dir.mkdir(parents=True)
            (legacy_dir / "Legacy.Cli.csproj").write_text(
                "<Project><PropertyGroup><PackageId>Legacy.Cli</PackageId></PropertyGroup></Project>",
                encoding="utf-8",
            )
            (legacy_dir / "README.md").write_text(legacy_md, encoding="utf-8")

            host_dir = root / "src" / "hosts" / "AppHost"
            host_dir.mkdir(parents=True)
            (host_dir / "AppHost.csproj").write_text("<Project />", encoding="utf-8")
            (host_dir / "README.md").write_text("# AppHost\n", encoding="utf-8")

            targets = samples.collect_readme_targets(root, all_readmes=True)
            self.assertEqual(
                targets,
                [
                    ("README.md", True, None),
                    ("src/libraries/CustomDir/README.md", False, "Custom.Pkg"),
                    ("src/libraries/Legacy.Cli/README.md", False, "Legacy.Cli"),
                ],
            )

            feed = root / "feed"
            feed.mkdir()
            make_nupkg(feed / "Custom.Pkg.0.0.0-sample.1.nupkg", "Custom.Pkg", "0.0.0-sample.1", pkg_md)
            make_nupkg(feed / "Legacy.Cli.0.0.0-sample.1.nupkg", "Legacy.Cli", "0.0.0-sample.1", legacy_md)

            outputs = iter(["1\n", "2\n"])

            def fake_runner(cmd, **_kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                write_assets(cmd, _kwargs)
                if cmd[1] == "exec":
                    return subprocess.CompletedProcess(cmd, 0, stdout=next(outputs), stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            report = samples.verify_samples(root, all_readmes=True, local_feed=feed, version="0.0.0-sample.1", runner=fake_runner)
            self.assertTrue(report["passed"])
            self.assertEqual(sorted(report["verifiedPackages"]), ["Custom.Pkg", "Legacy.Cli"])
            self.assertEqual([s["sourceFile"] for s in report["samples"]], ["README.md", "src/libraries/CustomDir/README.md"])

            # Breaking Legacy.Cli's packed README bytes still fails even though it has no ## Usage section.
            make_nupkg(feed / "Legacy.Cli.0.0.0-sample.1.nupkg", "Legacy.Cli", "0.0.0-sample.1", "wrong legacy readme\n")
            with self.assertRaises(samples.SampleError) as caught_pkg:
                samples.verify_samples(root, all_readmes=True, local_feed=feed, version="0.0.0-sample.1", runner=fake_runner)
            self.assertEqual(caught_pkg.exception.rule, "D-PACKAGE")

            # Explicit --readme on Legacy.Cli still fails for missing ## Usage.
            with self.assertRaises(samples.SampleError) as caught_explicit:
                samples.verify_samples(root, explicit_readmes=[legacy_dir / "README.md"], extract_only=True)
            self.assertEqual(caught_explicit.exception.rule, "D-QUICKSTART")

    def test_mapped_readme_paths_filters_module_inventory_to_explicit_projects(self):
        mod = {
            "name": "Sample",
            "packages": {
                "ids": ["Pkg.One", "Pkg.Two"],
                "count": 2,
                "projectReadmes": ["src/Pkg.Two/README.md"],
            },
        }
        filtered = samples.mapped_readme_paths(
            Path("."),
            {"Pkg.Two": "src/Pkg.Two/Pkg.Two.csproj"},
            module_row=mod,
        )
        self.assertEqual(filtered, {"Pkg.Two": "src/Pkg.Two/README.md"})

        with self.assertRaises(samples.SampleError) as caught:
            samples.mapped_readme_paths(
                Path("."),
                {"Pkg.Unknown": "src/Pkg.Unknown/Pkg.Unknown.csproj"},
                module_row=mod,
            )
        self.assertEqual(caught.exception.rule, "D-PACKAGE")

    def test_module_cli_defaults_to_shared_checkout_and_honors_override(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                "### Use the package\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~", encoding="utf-8"
            )
            registry = root / "module-registry.json"
            registry.write_text(
                json.dumps(
                    {
                        "schemaVersion": 1,
                        "modules": [
                            {
                                "name": "Hexalith.Commons",
                                "packages": {
                                    "ids": ["Hexalith.Commons"],
                                    "count": 1,
                                    "primary": "Hexalith.Commons",
                                    "inventorySource": "src/libraries",
                                    "projectReadmes": [],
                                    "ownerConfirmation": {
                                        "status": "confirmed",
                                        "sourceRevision": "a" * 40,
                                        "ids": ["Hexalith.Commons"],
                                    },
                                },
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            for extra in ([], ["--repo", str(root)]):
                with patch.object(samples, "repo_path", return_value=root) as resolve, contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(
                        samples.main(["--module", "Hexalith.Commons", "--registry", str(registry), "--extract-only", *extra]),
                        0,
                    )
                    if extra:
                        resolve.assert_not_called()
                    else:
                        resolve.assert_called_once_with(samples.ROOT, "Hexalith.Commons")

    def test_scanner_keeps_install_commands_and_prompt_rules_consistent(self):
        for root, title in ((True, "### Use the package"), (False, "## Usage")):
            for command in ("dotnet add package", "dotnet add Demo.csproj package", "dotnet package add"):
                with self.subTest(root=root, command=command):
                    md = f"""<!--
{title}
~~~sh
dotnet add package Hidden
~~~
-->
## Quickstart
{title}
```inline```
~~~sh
# dotnet add package Comment
`dotnet package add Inline`
{command} Demo.Core # dotnet package add Ignore
~~~
~~~csharp
record Demo();
~~~
~~~csharp
Console.WriteLine(1);
~~~
In a command prompt, expect the following.
~~~text
1
~~~
~~~text

{samples.PROMPT_PREFIX}
Run it.
~~~
"""
                    group, = samples.extract_samples(md, is_root=root)
                    self.assertEqual(group.install_packages, ("Demo.Core",))
                    self.assertTrue(group.has_prompt)
                    self.assertEqual(len(group.type_blocks), 1)
                    self.assertEqual(group.expected_output, "1")
                    for bad in (md.replace(samples.PROMPT_PREFIX, samples.PROMPT_PREFIX + " More"),
                                md.replace("~~~text\n1\n~~~\n", ""), md.rstrip()[:-3]):
                        with self.assertRaises(samples.SampleError):
                            samples.extract_samples(bad, is_root=root)

    def test_all_publisher_shapes_match_working_and_pinned_project_inventory(self):
        registry = json.loads((samples.ROOT / "docs/module-registry.json").read_text(encoding="utf-8"))
        publishers = [row for row in registry["modules"] if row["packages"]["ids"]]
        self.assertTrue(publishers)
        count = 0
        for row in publishers:
            with self.subTest(module=row["name"]), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / ".git").mkdir()
                source = row["packages"]["inventorySource"]
                projects = {}
                for name in row["packages"]["ids"]:
                    folder = "tests" if name == "Hexalith.Works.Testing" else "src/libraries"
                    projects[name] = f"{folder}/{name}/{name}.csproj"
                files = dict.fromkeys(projects.values(), "<Project><IsPackable>true</IsPackable></Project>")
                if source in samples.MANIFESTS:
                    files[source] = json.dumps({"packages": [
                        {"id": name, "project": path} for name, path in projects.items()
                    ]})
                for path, content in files.items():
                    (root / path).parent.mkdir(parents=True, exist_ok=True)
                    (root / path).write_text(content, encoding="utf-8")

                def git(repo, verb, *args):
                    if verb == "cat-file":
                        return "commit" if args[0] == "-t" else files[args[-1].split(":")[1]]
                    if "--name-only" in args:
                        return ""
                    paths = args[args.index("--") + 1:]
                    return "".join(f"100644 blob abcd\t{path}\0" for path in files
                                   if path in paths or path.split("/")[0] in paths)

                with patch("registry_sources.git", side_effect=git):
                    for revision in (None, "a" * 40):
                        actual = samples.discover_packable_projects(root, module_row=row, revision=revision)
                        self.assertEqual(actual, projects)
                count += len(actual)
                (root / next(iter(projects.values()))).unlink()
                with self.assertRaises(samples.SampleError):
                    samples.discover_packable_projects(root, module_row=row)
        self.assertEqual(count, sum(row["packages"]["count"] for row in registry["modules"]))

    def test_tool_publishers_require_install_command_output_and_both_archives_without_dotnet(self):
        registry = json.loads((samples.ROOT / "docs/module-registry.json").read_text(encoding="utf-8"))
        for module, tool in (("Hexalith.Builds", "hexalith-module"), ("Hexalith.McpCli", "hexalith")):
            with self.subTest(module=module), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                row = next(entry for entry in registry["modules"] if entry["name"] == module)
                install = "dotnet tool install --global " + row["packages"]["primary"]
                first = tool + " --version"
                output = "~~~text\n1.2.3\n~~~"
                md = f"### Use the tool\n~~~sh\n{install}\n{first}\n~~~\n{output}\n"
                package = row["packages"]["primary"]
                with_path = md.replace(install, f'dotnet tool install --tool-path "my tools" {package}')
                self.assertEqual(samples.extract_tool(with_path, row, "README.md")["installPackages"], [package])
                for other in (f"Other.Tool --tool-path {package}", f"--tool-path {package} Other.Tool"):
                    with self.assertRaises(samples.SampleError):
                        samples.extract_tool(md.replace(install, "dotnet tool install " + other), row, "README.md")
                for omitted in (install, first, output, "1.2.3"):
                    (root / "README.md").write_text(md.replace(omitted, ""), encoding="utf-8")
                    with self.assertRaises(samples.SampleError):
                        samples.verify_samples(root, module_row=row, extract_only=True)
                (root / "README.md").write_text(md, encoding="utf-8")
                for package in row["packages"]["ids"]:
                    make_nupkg(root / f"{package}.nupkg", package, "1.2.3", md)
                report = samples.verify_samples(root, module_row=row, local_feed=root, runner=self.fail)
                self.assertEqual(set(report["verifiedPackages"]), set(row["packages"]["ids"]))
                self.assertEqual(report["samples"][0]["firstCommand"], first)
                (root / f"{package}.nupkg").unlink()
                with self.assertRaisesRegex(samples.SampleError, "missing .nupkg"):
                    samples.verify_samples(root, module_row=row, local_feed=root, runner=self.fail)

    def test_consumer_mapping_cache_and_resolved_graph(self):
        group, = samples.extract_samples(
            "### Use the package\n~~~sh\ndotnet package add A\n~~~\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~"
        )
        versions = dict.fromkeys(("A", "B", "D"), "1.0.0-sample.1")
        upstream = "https://example.invalid/v3?a=b&c=d"
        caches = set()
        calls = []

        def runner(cmd, **kwargs):
            calls.append(cmd[1])
            if cmd[1] == "--version":
                return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
            if cmd[1] == "restore":
                cache = Path(cmd[cmd.index("--packages") + 1])
                self.assertEqual(str(cache), kwargs["env"]["NUGET_PACKAGES"])
                self.assertNotIn("NUGET_FALLBACK_PACKAGES", kwargs["env"])
                self.assertNotIn("RestoreSources", kwargs["env"])
                self.assertNotIn("RestoreFallbackFolders", kwargs["env"])
                self.assertNotIn(cache, caches)
                caches.add(cache)
                self.assertEqual(list(cache.iterdir()), [])
                config = ElementTree.parse(cmd[cmd.index("--configfile") + 1])
                self.assertEqual(config.find("./config/add").get("value"), str(cache))
                self.assertEqual(config.find('./packageSources/add[@key="upstream"]').get("value"), upstream)
                self.assertEqual({
                    node.get("key"): [p.get("pattern") for p in node]
                    for node in config.findall("./packageSourceMapping/packageSource")
                }, {"local-sample-feed": ["A", "B", "D"], "upstream": ["*"]})
                refs = ElementTree.parse(cmd[2]).findall("./ItemGroup/PackageReference")
                self.assertEqual([ref.attrib for ref in refs], [{"Include": "A", "Version": "[1.0.0-sample.1]"}])
                if graph is not None:
                    write_assets(cmd, kwargs, graph)
            return subprocess.CompletedProcess(cmd, 0, stdout="ok\n", stderr="")

        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {
            "NUGET_PACKAGES": temp, "NUGET_FALLBACK_PACKAGES": temp,
            "RestoreSources": "inherited", "RestoreFallbackFolders": temp,
        }):
            (Path(temp) / "host-package").touch()
            def run():
                return samples.run_consumer_sample(group, Path(temp), versions, "net11.0",
                                                   runner=runner, upstream=upstream)

            graph = ["a/1.0.0-sample.1", "b/1.0.0-SAMPLE.1+local", "C/3.0.0"]
            for _ in range(2):
                self.assertEqual(run()["targetFramework"], "net11.0")
            self.assertEqual(len(caches), 2)
            for graph in (None, [], ["A/1.0.0-sample.1", "B/2.0.0"], ["A/2.0.0"]):
                with self.subTest(graph=graph):
                    calls.clear()
                    with self.assertRaisesRegex(samples.SampleError, "D-PACKAGE"):
                        run()
                    self.assertEqual(calls, ["--version", "restore"])

    def test_dotnet_timeouts_stop_each_phase(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Demo.csproj").write_text("<Project/>", encoding="utf-8")
            md = "### Use the package\n~~~csharp\nPrint();\n~~~\n~~~text\nok\n~~~"
            (root / "README.md").write_text(md, encoding="utf-8")

            def runner(cmd, **kwargs):
                self.assertGreater(kwargs["timeout"], 0)
                if cmd[1] == phase:
                    raise subprocess.TimeoutExpired(cmd, kwargs["timeout"])
                if cmd[1] == "pack":
                    ver = next(a.split("=")[1] for a in cmd if a.startswith("-p:Version="))
                    make_nupkg(Path(cmd[cmd.index("--output") + 1]) / "Demo.nupkg", "Demo", ver, md)
                write_assets(cmd, kwargs)
                return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")

            for phase in ("--version", "pack", "restore", "build", "exec"):
                with self.subTest(phase=phase), self.assertRaisesRegex(samples.SampleError, phase + " timed out"):
                    samples.verify_samples(root, pack=True, runner=runner)

    def test_cli_json_emits_structured_json_on_unexpected_errors(self):
        out = io.StringIO()
        err = io.StringIO()

        with (
            patch.object(samples, "verify_samples", side_effect=OSError("boom")),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            rc = samples.main(["--extract-only", "--json"])
        self.assertEqual(rc, 1)
        self.assertEqual(err.getvalue(), "")
        payload = json.loads(out.getvalue())
        self.assertFalse(payload["passed"])
        self.assertIn("unexpected error (OSError): boom", payload["error"])

    def test_pack_with_relative_local_feed_resolves_against_process_cwd(self):
        readme_text = "### Use the package\n```csharp\nConsole.WriteLine(7);\n```\n```text\n7\n```\n"
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            work_cwd = base / "docs-cwd"
            work_cwd.mkdir()
            repo = base / "target-repo"
            repo.mkdir()
            (repo / "README.md").write_text(readme_text, encoding="utf-8")
            (repo / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100"}}), encoding="utf-8")
            (repo / "Demo.csproj").write_text(
                "<Project><PropertyGroup><PackageId>Demo</PackageId><IsPackable>true</IsPackable></PropertyGroup></Project>",
                encoding="utf-8",
            )

            expected_feed = (work_cwd / "rel-feed").resolve()
            seen_outputs = []

            def fake_runner(cmd, **kwargs):
                if cmd[1] == "--version":
                    return subprocess.CompletedProcess(cmd, 0, stdout="11.0.101", stderr="")
                if cmd[1] == "pack":
                    out_arg = Path(cmd[cmd.index("--output") + 1])
                    seen_outputs.append(out_arg)
                    self.assertTrue(out_arg.is_absolute())
                    ver = next(arg.split("=", 1)[1] for arg in cmd if arg.startswith("-p:PackageVersion="))
                    make_nupkg(out_arg / f"Demo.{ver}.nupkg", "Demo", ver, readme_text)
                    return subprocess.CompletedProcess(cmd, 0, stdout="packed\n", stderr="")
                write_assets(cmd, kwargs)
                if cmd[1] == "exec":
                    return subprocess.CompletedProcess(cmd, 0, stdout="7\n", stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            prev_cwd = Path.cwd()
            try:
                os.chdir(work_cwd)
                report = samples.verify_samples(repo, pack=True, local_feed=Path("rel-feed"), runner=fake_runner)
            finally:
                os.chdir(prev_cwd)

            self.assertTrue(report["passed"])
            self.assertEqual(len(seen_outputs), 1)
            self.assertTrue(seen_outputs[0].is_absolute())
            self.assertTrue(expected_feed.is_dir())
            self.assertTrue(any(expected_feed.glob("Demo.*.nupkg")))

    def test_root_sample_parses_quoted_package_ids(self):
        quoted_md = (
            '### Use the package\n```sh\ndotnet add package "Pkg.One"\ndotnet add package \'Pkg.Two\'\n```\n'
            "```csharp\nConsole.WriteLine(1);\n```\n```text\n1\n```\n"
        )
        quoted_groups = samples.extract_samples(quoted_md, is_root=True)
        self.assertEqual(quoted_groups[0].install_packages, ("Pkg.One", "Pkg.Two"))
        self.assertEqual(
            samples.resolve_sample_references(quoted_groups[0], {"Pkg.One": "1.0.0", "Pkg.Two": "1.0.0", "Pkg.Three": "1.0.0"}),
            [("Pkg.One", "1.0.0"), ("Pkg.Two", "1.0.0")],
        )


if __name__ == "__main__":
    unittest.main()
