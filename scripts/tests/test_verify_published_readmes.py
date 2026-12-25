import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.error import HTTPError
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inventory
import verify_published_readmes as verify


def leaf(version, listed=True, package_id="Example"):
    return {
        "catalogEntry": {"id": package_id, "version": version, "listed": listed},
        "packageContent": f"https://api.nuget.org/{package_id.lower()}/{version}.nupkg",
    }


def archive(readme="text\r\n", member="docs/Package.md", package_id="Example", version="2.0.0", include_readme_tag=True):
    stream = io.BytesIO()
    readme_tag = f"<readme>{member}</readme>" if include_readme_tag and member is not None else ""
    target_entry = member.replace("\\", "/").lstrip("/") if member else "docs/Package.md"
    with ZipFile(stream, "w") as package:
        package.writestr(
            f"{package_id}.nuspec",
            f'<package xmlns="urn:test"><metadata>'
            f"<id>{package_id}</id><version>{version}</version>{readme_tag}"
            "</metadata></package>",
        )
        if readme is not None:
            package.writestr(target_entry, readme)
    return stream.getvalue()


def git_run(repo, *args):
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout.strip()


def init_sample_git_repo(repo_path, files, *, tag=None):
    git_run(repo_path, "init", "-q")
    git_run(repo_path, "config", "user.email", "test@example.invalid")
    git_run(repo_path, "config", "user.name", "Test")
    for rel, content in files.items():
        target = repo_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    git_run(repo_path, "add", ".")
    git_run(repo_path, "commit", "-q", "-m", "initial")
    sha = git_run(repo_path, "rev-parse", "HEAD")
    if tag:
        git_run(repo_path, "tag", "-a", tag, "-m", f"release {tag}")
    return sha


def sample_module(name, ids, revision, project_readmes=None, status="confirmed", confirmed_ids=None):
    return {
        "name": name,
        "packages": {
            "ids": list(ids),
            "count": len(ids),
            "primary": ids[0] if ids else None,
            "inventorySource": "src" if ids else None,
            "projectReadmes": list(project_readmes or []),
            "ownerConfirmation": {
                "status": status,
                "sourceRevision": revision,
                "ids": list(ids if confirmed_ids is None else confirmed_ids),
            },
        },
    }


class PublishedReadmeTests(unittest.TestCase):
    def committed_registry(self, root, module):
        """Supply a committed single-publisher forecast for archive and tag checks."""
        registry = root / "docs/module-registry.json"
        registry.parent.mkdir(exist_ok=True)
        registry.write_text(json.dumps({"schemaVersion": 1, "modules": [module]}), encoding="utf-8")
        revision = module["packages"]["ownerConfirmation"]["sourceRevision"]
        row = {"inventory": "confirmed", "sourceRevision": revision}
        report = {"repositories": {module["name"]: row}, "previewInputs": []}
        self.enterContext(patch.object(verify, "ROOT", root))
        self.enterContext(patch.object(verify, "audit", return_value=([], report)))
        return registry, report

    def test_paginated_registration_ignores_unlisted_and_prerelease(self):
        page = {"@id": "https://api.nuget.org/example/page.json"}
        index = {"items": [{"items": [leaf("2.0.0")]}, page]}
        latest_page = {"items": [leaf("2.1.0", False), leaf("3.0.0-rc.1")]}
        with patch.object(verify, "download", side_effect=[json.dumps(index), json.dumps(latest_page)]):
            self.assertEqual(verify.latest_stable("Example"), ("2.0.0", leaf("2.0.0")["packageContent"]))

    def test_prerelease_only_package_fails(self):
        index = {"items": [{"items": [leaf("3.0.0-beta.1")]}]}
        with patch.object(verify, "download", return_value=json.dumps(index)):
            with self.assertRaisesRegex(verify.VerificationError, "no listed stable version"):
                verify.latest_stable("Example")

    def test_follows_nuspec_path_and_checks_package_identity(self):
        self.assertEqual(verify.package_readme(archive(member="docs\\Package.md"), "Example", "2.0.0"), b"text\r\n")
        with self.assertRaisesRegex(verify.VerificationError, "README target"):
            verify.package_readme(archive(readme=None), "Example", "2.0.0")
        with self.assertRaisesRegex(verify.VerificationError, "package ID"):
            verify.package_readme(archive(), "Different", "2.0.0")
        self.assertEqual(verify.package_readme(archive(), "Example", "2.0.0.0+metadata"), b"text\r\n")
        with self.assertRaisesRegex(verify.VerificationError, "package version"):
            verify.inspect_nupkg(archive(version="0.0.0-sample.1"), "Example", "0.0.0-sample.2", allow_prerelease=True)

    def test_nuspec_readme_path_matches_one_normalized_archive_entry(self):
        def payload(*entries):
            stream = io.BytesIO(archive(member="././readme.md", readme=None))
            with ZipFile(stream, "a") as package:
                for entry in entries:
                    package.writestr(entry, "current")
            return stream.getvalue()

        inspected = verify.inspect_nupkg(payload("README.md"))
        self.assertEqual(inspected.nuspec_readme, "README.md")
        self.assertEqual(inspected.content, b"current")
        for entries in [("docs/README.md",), ("README.md", "readme.md"), ("README.md", "./README.md")]:
            with self.subTest(entries=entries), self.assertRaisesRegex(verify.VerificationError, "README target"):
                verify.inspect_nupkg(payload(*entries))

    def test_mixed_stable_versions_withhold_receipt_and_explicit_version_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sha = init_sample_git_repo(root, {"README.md": b"current"})
            module = sample_module("Sample", ["One", "Two"], sha)
            registry, _ = self.committed_registry(root, module)
            versions = {"One": "1.0.0", "Two": "2.0.0"}
            args = ["--module", "Sample", "--registry", str(registry), "--json"]
            for extra, code in (([], 0), (["--version", "1.0.0"], 1)):
                with (
                    patch.object(verify, "repo_path", return_value=root) as resolve,
                    patch.object(verify, "latest_stable", side_effect=lambda pid: (versions[pid], pid)),
                    patch.object(verify, "download", side_effect=lambda pid, limit: archive(
                        "current", package_id=pid, version=versions[pid]
                    )),
                    contextlib.redirect_stdout(io.StringIO()) as out,
                ):
                    self.assertEqual(verify.main(args + extra), code)
                    resolve.assert_called_once_with(verify.ROOT, "Sample")
                result = json.loads(out.getvalue())["modules"][0]
                self.assertEqual(result["verifiedCount"], 2 - code)
                self.assertIsNone(result["candidateReceipt"])

    def test_registry_count_and_overrides(self):
        root = Path("references/Sample")
        module = {
            "packages": {
                "ids": ["Example", "Tools"],
                "count": 2,
                "projectReadmes": ["src/libraries/Example/README.md"],
            }
        }
        self.assertEqual(
            verify.approved_files(module, root),
            {"Example": root / "src/libraries/Example/README.md", "Tools": root / "README.md"},
        )
        module["packages"]["count"] = 3
        with self.assertRaisesRegex(verify.VerificationError, "count"):
            verify.approved_files(module, root)

    def test_latest_approved_text_and_expected_release(self):
        module = {"name": "Sample", "packages": {"ids": ["Example"], "count": 1, "projectReadmes": []}}
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as output:
            root = Path(temp)
            source = root / "README.md"
            source.write_bytes(b"\xef\xbb\xbftext\n")
            with patch.object(verify, "latest_stable", return_value=("2.0.0", leaf("2.0.0")["packageContent"])):
                with patch.object(verify, "download", return_value=archive()):
                    self.assertTrue(verify.verify_module(module, root, "2.0.0"))
                    self.assertFalse(verify.verify_module(module, root, "2.0.1"))
                    source.write_text("different", encoding="utf-8")
                    self.assertFalse(verify.verify_module(module, root, None))
            self.assertIn("matched 1/1", output.getvalue())
            self.assertIn("matched 0/1", output.getvalue())
            self.assertIn("latest stable version differs from expected 2.0.1", output.getvalue())

    def test_reports_http_error_without_url_or_response_body(self):
        url = "https://api.nuget.org/packages/example"
        with patch.object(verify.request, "urlopen", side_effect=HTTPError(url, 404, "body detail", {}, None)):
            with self.assertRaises(verify.VerificationError) as caught:
                verify.download(url, verify.MIB)
            self.assertEqual(str(caught.exception), "NuGet returned HTTP 404")

    def test_select_publishers_covers_every_proposed_set_after_confirmation(self):
        registry = json.loads((verify.ROOT / "docs/module-registry.json").read_text(encoding="utf-8"))
        # Exercise all inventory shapes without assuming any live owner decisions.
        for row in registry["modules"]:
            packages = row["packages"]
            packages["ownerConfirmation"] = {
                "status": "confirmed", "sourceRevision": "a" * 40, "ids": packages["ids"].copy(),
            }
        publishers = verify.select_publishers(registry)
        self.assertEqual(publishers, [row for row in registry["modules"] if row["packages"]["count"]])
        for row in publishers:
            with self.subTest(module=row["name"]):
                paths = verify.approved_readme_paths(row)
                self.assertEqual(len(paths), row["packages"]["count"])
                self.assertCountEqual([path for path in paths.values() if path != "README.md"],
                                      row["packages"]["projectReadmes"])

    def test_selection_rejects_missing_proposed_and_replaced_evidence(self):
        publisher = sample_module("Sample", ["Example"], "a" * 40)
        empty = sample_module("Empty", [], "a" * 40)
        registry = {"modules": [publisher, empty]}
        self.assertEqual(verify.select_publishers(registry, "Sample"), [publisher])
        with self.assertRaisesRegex(verify.VerificationError, "unknown module"):
            verify.select_publishers(registry, "Missing")
        with self.assertRaisesRegex(verify.VerificationError, "non-publisher"):
            verify.select_publishers(registry, "Empty")
        for row in (empty, publisher):
            evidence = row["packages"].pop("ownerConfirmation")
            for name in (None, row["name"]):
                with self.subTest(module=name), self.assertRaisesRegex(verify.VerificationError, "pending"):
                    verify.select_publishers(registry, name)
            row["packages"]["ownerConfirmation"] = evidence
        evidence = publisher["packages"]["ownerConfirmation"]
        for change, message in [({"status": "proposed"}, "pending"), ({"ids": []}, "do not match"),
                                ({"ids": ["Other"]}, "do not match")]:
            publisher["packages"]["ownerConfirmation"] = evidence | change
            for name in (None, "Sample"):
                with self.subTest(module=name, change=change), self.assertRaisesRegex(verify.VerificationError, message):
                    verify.select_publishers(registry, name)

    def test_one_renewed_pilot_does_not_authorize_the_other_or_the_full_run(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sha = init_sample_git_repo(root, {"README.md": b"text\n"})
            current = sample_module("First", ["Example"], sha)
            stale = sample_module("Second", ["Other"], sha)
            modules = [current, stale]
            registry = root / "docs/module-registry.json"
            registry.parent.mkdir()
            registry.write_text(json.dumps({"modules": modules}), encoding="utf-8")
            report = inventory.forecast(modules, {"First": sha, "Second": "b" * 40}, {
                "First": ["Pending", "Pending", "Unverified", "Confirmed (1)", "0 of 1 verified"],
                "Second": ["Pending", "Pending", "Unverified", "Pending (1 proposed)", "0 of 1 verified"],
            })
            report["previewInputs"] = []
            self.assertEqual(report["pendingInventories"], 1)
            self.assertEqual(report["knownIdsAwaitingVerification"], 2)
            self.assertEqual(report["openMigrations"], 2)
            with (
                patch.object(verify, "ROOT", root),
                patch.object(verify, "audit", return_value=([], report)) as audit_mock,
                patch.object(verify, "repo_path", return_value=root),
                patch.object(verify, "latest_stable", return_value=("2.0.0", "archive")) as latest,
                patch.object(verify, "download", return_value=archive()),
            ):
                for args in ([], ["--module", "Second"], ["--module", "Second", "--revision", sha]):
                    with self.subTest(args=args), contextlib.redirect_stdout(io.StringIO()) as out:
                        self.assertEqual(verify.main([*args, "--json"]), 1)
                        self.assertIn("Second", json.loads(out.getvalue())["error"])
                        latest.assert_not_called()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(verify.main(["--module", "First", "--json"]), 0)
                    receipt = json.loads(out.getvalue())["modules"][0]["candidateReceipt"]
                    self.assertEqual(receipt["sourceRevision"], sha)
                    self.assertEqual(receipt["packageIds"], ["Example"])
                audit_mock.assert_called_with(
                    {"modules": modules}, root, include_forecast=True, registry_path=registry,
                )

    def test_release_publishers_checks_preview_inputs_and_audit_problems_before_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sha = "a" * 40
            module = sample_module("Sample", ["Example"], sha)
            registry = root / "docs/module-registry.json"
            registry.parent.mkdir()
            registry.write_text(json.dumps({"schemaVersion": 1, "modules": [module]}), encoding="utf-8")
            with (
                patch.object(verify, "ROOT", root),
                patch.object(verify, "audit", return_value=(["missing Docs history", "ledger mismatch"], None)) as audit_mock,
                patch.object(verify, "latest_stable") as latest,
                contextlib.redirect_stdout(io.StringIO()) as out,
            ):
                self.assertEqual(verify.main(["--module", "Sample", "--json"]), 1)
                error_msg = json.loads(out.getvalue())["error"]
                self.assertIn("missing Docs history; ledger mismatch", error_msg)
                latest.assert_not_called()
                audit_mock.assert_called_once_with(
                    {"schemaVersion": 1, "modules": [module]},
                    root,
                    include_forecast=True,
                    registry_path=registry,
                )

            preview_report = {
                "repositories": {
                    "Hexalith.Docs": {"inventory": "pending", "sourceRevision": None},
                    "Sample": {"inventory": "confirmed", "sourceRevision": sha},
                },
                "previewInputs": ["_bmad-output/initiative-docs/launch-ledger.md", ".github/workflows/documentation.yml"],
            }
            with (
                patch.object(verify, "ROOT", root),
                patch.object(verify, "audit", return_value=([], preview_report)) as audit_mock,
                patch.object(verify, "latest_stable") as latest,
                contextlib.redirect_stdout(io.StringIO()) as out,
            ):
                self.assertEqual(verify.main(["--json"]), 1)
                error_msg = json.loads(out.getvalue())["error"]
                self.assertIn("preview", error_msg)
                self.assertIn("launch-ledger.md", error_msg)
                self.assertNotIn("at None", error_msg)
                self.assertNotIn("Use --module", error_msg)
                latest.assert_not_called()
                audit_mock.assert_called_once_with(
                    {"schemaVersion": 1, "modules": [module]},
                    root,
                    include_forecast=True,
                    registry_path=registry,
                )

    def test_release_tag_and_git_revision_emit_evidence_and_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            repo = tmp / "Sample"
            repo.mkdir()
            sha = init_sample_git_repo(
                repo,
                {
                    "README.md": b"\xef\xbb\xbfroot readme\n",
                    "src/Example.Sub/README.md": b"sub readme\n",
                },
                tag="v2.0.0",
            )
            # Mutate the working tree to prove Git mode ignores working-tree edits.
            (repo / "README.md").write_text("MUTATED WORKING TREE\n", encoding="utf-8")

            mod = sample_module(
                "Sample",
                ["Example.Core", "Example.Sub"],
                sha,
                project_readmes=["src/Example.Sub/README.md"],
            )
            reg_path, _ = self.committed_registry(tmp, mod)

            archives = {
                "https://api.nuget.org/example.core/2.0.0.nupkg": archive(
                    readme="root readme\r\n", member="README.md", package_id="Example.Core", version="2.0.0"
                ),
                "https://api.nuget.org/example.sub/2.0.0.nupkg": archive(
                    readme="sub readme\r\n", member="docs/README.md", package_id="Example.Sub", version="2.0.0"
                ),
            }

            def fake_latest(pid):
                return "2.0.0", f"https://api.nuget.org/{pid.lower()}/2.0.0.nupkg"

            stdout = io.StringIO()
            with (
                patch.object(verify, "latest_stable", side_effect=fake_latest),
                patch.object(verify, "download", side_effect=lambda url, _limit: archives[url]),
                contextlib.redirect_stdout(stdout),
            ):
                rc = verify.main(
                    [
                        "--registry",
                        str(reg_path),
                        "--module",
                        "Sample",
                        "--repo-root",
                        str(repo),
                        "--revision",
                        "v2.0.0",
                        "--version",
                        "2.0.0",
                        "--json",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads(stdout.getvalue())
            self.assertTrue(payload["passed"])
            self.assertEqual(payload["verifiedPackages"], 2)
            self.assertEqual(payload["expectedPackages"], 2)
            mod_res = payload["modules"][0]
            self.assertEqual(mod_res["sourceMode"], "git")
            self.assertEqual(mod_res["sourceRevision"], sha)
            by_id = {p["packageId"]: p for p in mod_res["packages"]}
            self.assertEqual(by_id["Example.Core"]["mappedSource"], "README.md")
            self.assertEqual(by_id["Example.Core"]["nuspecReadme"], "README.md")
            self.assertEqual(by_id["Example.Core"]["nugetPageUrl"], "https://www.nuget.org/packages/Example.Core/2.0.0")
            self.assertEqual(by_id["Example.Sub"]["mappedSource"], "src/Example.Sub/README.md")
            self.assertEqual(by_id["Example.Sub"]["nuspecReadme"], "docs/README.md")

            receipt = mod_res["candidateReceipt"]
            self.assertIsNotNone(receipt)
            self.assertTrue(receipt["galleryInspectionRequired"])
            self.assertIn("NuGet.org", receipt["reminder"])
            # Candidate receipt ledger cell must satisfy scripts/inventory.py validation.
            work = inventory.outstanding_work(
                mod["packages"],
                sha,
                ["Pending", "Pending", "Unverified", "Confirmed (2)", receipt["ledgerCell"]],
                "Sample",
            )
            self.assertEqual(work["idsAwaitingVerification"], 0)

    def test_matching_archive_cannot_attest_to_another_commit_or_a_preview(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sha = init_sample_git_repo(root, {"README.md": b"text\n"})
            git_run(root, "commit", "-q", "--allow-empty", "-C", "HEAD")
            git_run(root, "tag", "v2.0.0")
            module = sample_module("Sample", ["Example"], sha)
            registry, report = self.committed_registry(root, module)
            alternate = root / "copy.json"
            alternate.write_bytes(registry.read_bytes())
            with (
                patch.object(verify, "latest_stable", return_value=("2.0.0", "archive")) as latest,
                patch.object(verify, "download", return_value=archive()),
            ):
                args = ["--module", "Sample", "--repo-root", str(root), "--json"]
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(verify.main(args + ["--revision", "v2.0.0"]), 1)
                    self.assertIn(sha, json.loads(out.getvalue())["error"])
                    latest.assert_not_called()
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(verify.main(args + ["--registry", str(alternate)]), 0)
                    self.assertIsNone(json.loads(out.getvalue())["modules"][0]["candidateReceipt"])
                report["previewInputs"] = ["docs/module-registry.json"]
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(verify.main(args), 1)
                    self.assertIn("preview", json.loads(out.getvalue())["error"])

    def test_failures_mark_id_fail_exit_1_and_withhold_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            repo = tmp / "Sample"
            repo.mkdir()
            sha = init_sample_git_repo(repo, {"README.md": b"expected\n"})
            mod = sample_module("Sample", ["Example"], sha)
            reg_path, _ = self.committed_registry(tmp, mod)

            cases = [
                ("http-404", lambda _pid: (_ for _ in ()).throw(verify.VerificationError("NuGet returned HTTP 404")), None, "2.0.0"),
                ("version-mismatch", lambda _pid: ("2.0.0", "https://api.nuget.org/example/2.0.0.nupkg"), archive("expected\n"), "2.0.1"),
                ("no-nuspec-readme", lambda _pid: ("2.0.0", "https://api.nuget.org/example/2.0.0.nupkg"), archive("expected\n", include_readme_tag=False), "2.0.0"),
                ("byte-diff", lambda _pid: ("2.0.0", "https://api.nuget.org/example/2.0.0.nupkg"), archive("different\n"), "2.0.0"),
            ]
            for label, fake_latest, payload_bytes, expected_ver in cases:
                with self.subTest(case=label):
                    stdout = io.StringIO()
                    with (
                        patch.object(verify, "latest_stable", side_effect=fake_latest),
                        patch.object(verify, "download", return_value=payload_bytes),
                        contextlib.redirect_stdout(stdout),
                    ):
                        rc = verify.main(
                            [
                                "--registry",
                                str(reg_path),
                                "--module",
                                "Sample",
                                "--repo-root",
                                str(repo),
                                "--version",
                                expected_ver,
                                "--json",
                            ]
                        )
                    self.assertEqual(rc, 1)
                    data = json.loads(stdout.getvalue())
                    self.assertFalse(data["passed"])
                    self.assertEqual(data["modules"][0]["packages"][0]["status"], "FAIL")
                    self.assertIsNone(data["modules"][0]["candidateReceipt"])

    def test_working_tree_mode_reads_local_files_and_withholds_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            repo = tmp / "Sample"
            repo.mkdir()
            sha = init_sample_git_repo(repo, {"README.md": b"old committed\n"})
            (repo / "README.md").write_text("working tree text\n", encoding="utf-8")
            mod = sample_module("Sample", ["Example"], sha)
            reg_path = tmp / "registry.json"
            reg_path.write_text(json.dumps({"schemaVersion": 1, "modules": [mod]}), encoding="utf-8")

            stdout = io.StringIO()
            with (
                patch.object(verify, "latest_stable", return_value=("2.0.0", "https://api.nuget.org/example/2.0.0.nupkg")),
                patch.object(verify, "download", return_value=archive("working tree text\r\n")),
                contextlib.redirect_stdout(stdout),
            ):
                rc = verify.main(
                    [
                        "--registry",
                        str(reg_path),
                        "--module",
                        "Sample",
                        "--repo-root",
                        str(repo),
                        "--working-tree",
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            data = json.loads(stdout.getvalue())
            self.assertEqual(data["modules"][0]["sourceMode"], "working-tree")
            self.assertIsNone(data["modules"][0]["candidateReceipt"])

    def test_offline_local_feed_validates_nupkg_without_network(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            repo = tmp / "Sample"
            repo.mkdir()
            sha = init_sample_git_repo(
                repo,
                {
                    "README.md": b"root text\n",
                    "src/Example.Sub/README.md": b"sub text\n",
                },
            )
            mod = sample_module(
                "Sample",
                ["Example.Core", "Example.Sub"],
                sha,
                project_readmes=["src/Example.Sub/README.md"],
            )
            reg_path = tmp / "registry.json"
            reg_path.write_text(json.dumps({"schemaVersion": 1, "modules": [mod]}), encoding="utf-8")

            feed = tmp / "feed"
            feed.mkdir()
            (feed / "Example.Core.0.0.0-sample.1.nupkg").write_bytes(
                archive("root text\r\n", member="README.md", package_id="Example.Core", version="0.0.0-sample.1")
            )
            (feed / "Example.Sub.0.0.0-sample.1.nupkg").write_bytes(
                archive("sub text\r\n", member="README.md", package_id="Example.Sub", version="0.0.0-sample.1")
            )

            def forbid_network(*_args, **_kwargs):
                raise AssertionError("network must not be accessed in --local-feed mode")

            stdout = io.StringIO()
            with (
                patch.object(verify, "latest_stable", side_effect=forbid_network),
                patch.object(verify, "download", side_effect=forbid_network),
                contextlib.redirect_stdout(stdout),
            ):
                rc = verify.main(
                    [
                        "--registry",
                        str(reg_path),
                        "--module",
                        "Sample",
                        "--repo-root",
                        str(repo),
                        "--local-feed",
                        str(feed),
                        "--version",
                        "0.0.0-sample.1",
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            data = json.loads(stdout.getvalue())
            self.assertEqual(data["modules"][0]["feedMode"], "local-feed")
            self.assertEqual(data["verifiedPackages"], 2)
            self.assertIsNone(data["modules"][0]["candidateReceipt"])

            # Missing archive fails offline.
            (feed / "Example.Sub.0.0.0-sample.1.nupkg").unlink()
            stdout = io.StringIO()
            with (
                patch.object(verify, "latest_stable", side_effect=forbid_network),
                patch.object(verify, "download", side_effect=forbid_network),
                contextlib.redirect_stdout(stdout),
            ):
                rc = verify.main(
                    [
                        "--registry",
                        str(reg_path),
                        "--module",
                        "Sample",
                        "--repo-root",
                        str(repo),
                        "--local-feed",
                        str(feed),
                        "--json",
                    ]
                )
            self.assertEqual(rc, 1)
            data = json.loads(stdout.getvalue())
            sub = next(p for p in data["modules"][0]["packages"] if p["packageId"] == "Example.Sub")
            self.assertEqual(sub["status"], "FAIL")
            self.assertIn("missing .nupkg", sub["error"])

    def test_builds_and_mcpcli_surface_advisory_route_notes(self):
        builds_route, builds_note = verify.route_info("Hexalith.Builds")
        self.assertEqual(builds_route, "builds-qualifying-release")
        self.assertIn("HTTPS", builds_note)
        mcp_route, mcp_note = verify.route_info("Hexalith.McpCli")
        self.assertEqual(mcp_route, "mcpcli-ownership-hold")
        self.assertIn("Platform", mcp_note)

        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            repo = tmp / "Hexalith.McpCli"
            repo.mkdir()
            sha = init_sample_git_repo(repo, {"README.md": b"mcp\n"})
            mod = sample_module("Hexalith.McpCli", ["Hexalith.McpCli"], sha)
            feed = tmp / "feed"
            feed.mkdir()
            (feed / "Hexalith.McpCli.3.0.0.nupkg").write_bytes(
                archive("mcp\n", member="README.md", package_id="Hexalith.McpCli", version="3.0.0")
            )
            result = verify.evaluate_module(mod, repo, local_feed=feed)
            self.assertEqual(result["route"], "mcpcli-ownership-hold")
            self.assertIn("hold", result["routeNote"])
            rendered = "\n".join(verify.format_module_report(result))
            self.assertIn("NOTE Hexalith.McpCli", rendered)

    def test_cli_json_error_paths_and_runtime_vs_registry_error_labels(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            bad_reg = tmp / "bad.json"
            bad_reg.write_text("{not valid json", encoding="utf-8")

            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = verify.main(["--registry", str(bad_reg), "--json"])
            self.assertEqual(rc, 1)
            self.assertEqual(err.getvalue(), "")
            data = json.loads(out.getvalue())
            self.assertFalse(data["passed"])
            self.assertIn("unreadable module registry", data["error"])

            sha = "a" * 40
            good_reg = tmp / "good.json"
            good_reg.write_text(
                json.dumps({"schemaVersion": 1, "modules": [sample_module("Sample", ["Example"], sha)]}),
                encoding="utf-8",
            )

            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = verify.main(["--registry", str(good_reg), "--module", "Unknown", "--json"])
            self.assertEqual(rc, 1)
            self.assertEqual(err.getvalue(), "")
            data = json.loads(out.getvalue())
            self.assertFalse(data["passed"])
            self.assertIn("unknown module: Unknown", data["error"])

            out, err = io.StringIO(), io.StringIO()
            with (
                patch.object(verify, "evaluate_module", side_effect=OSError("disk error")),
                contextlib.redirect_stdout(out),
                contextlib.redirect_stderr(err),
            ):
                rc = verify.main(["--registry", str(good_reg), "--module", "Sample", "--json"])
            self.assertEqual(rc, 1)
            self.assertEqual(err.getvalue(), "")
            data = json.loads(out.getvalue())
            self.assertFalse(data["passed"])
            self.assertIn("verification failed (OSError)", data["error"])
            self.assertNotIn("unreadable module registry", data["error"])

    def test_multi_module_local_feed_scans_feed_once(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            refs = tmp / "references"
            repo_a = refs / "ModA"
            repo_b = refs / "ModB"
            repo_a.mkdir(parents=True)
            repo_b.mkdir(parents=True)
            (repo_a / "README.md").write_text("readme A\n", encoding="utf-8")
            (repo_b / "README.md").write_text("readme B\n", encoding="utf-8")
            sha = "a" * 40
            reg_path = tmp / "registry.json"
            reg_path.write_text(
                json.dumps(
                    {
                        "schemaVersion": 1,
                        "modules": [
                            sample_module("ModA", ["Pkg.A"], sha),
                            sample_module("ModB", ["Pkg.B"], sha),
                        ],
                    }
                ),
                encoding="utf-8",
            )
            feed = tmp / "feed"
            feed.mkdir()
            (feed / "Pkg.A.1.0.0.nupkg").write_bytes(archive("readme A\n", member="README.md", package_id="Pkg.A", version="1.0.0"))
            (feed / "Pkg.B.1.0.0.nupkg").write_bytes(archive("readme B\n", member="README.md", package_id="Pkg.B", version="1.0.0"))

            out = io.StringIO()
            with (
                patch.object(verify, "ROOT", tmp),
                patch.object(verify, "scan_local_feed", wraps=verify.scan_local_feed) as scan_spy,
                contextlib.redirect_stdout(out),
            ):
                rc = verify.main(["--registry", str(reg_path), "--local-feed", str(feed), "--working-tree", "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(scan_spy.call_count, 1)
            data = json.loads(out.getvalue())
            self.assertTrue(data["passed"])
            self.assertEqual(data["publishersChecked"], 2)
            self.assertEqual(data["verifiedPackages"], 2)


if __name__ == "__main__":
    unittest.main()
