import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.client import IncompleteRead
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from live_link_check import (
    BrokenLink,
    DriftEntry,
    LinkSource,
    check_about,
    check_pin_drift,
    clean_external_url,
    collect_external_urls,
    format_markdown_report,
    main,
    parse_lychee_json,
    run_lychee,
    update_pinned_issue,
)
from registry_sources import GitTree
from validate_registry import ROOT


def make_tree(files: dict[str, str]) -> GitTree:
    tree = GitTree.__new__(GitTree)
    tree.files = set(files)
    tree.read = files.__getitem__
    return tree


class LiveLinkCheckTests(unittest.TestCase):
    def test_partial_github_responses_leave_metadata_and_pin_unverified(self):
        row = dict(name="Hexalith.Alpha", descriptionStatus="confirmed", categoryStatus="confirmed")
        with patch("live_link_check.urlopen") as api:
            api.return_value.__enter__.return_value.read.side_effect = IncompleteRead(b"{")
            self.assertEqual(check_about([row]), {"Hexalith.Alpha": "unverified"})
            pin, = check_pin_drift(["Hexalith.Alpha"], {"Hexalith.Alpha": "a" * 40})
            self.assertTrue(pin.status.startswith("error:"))

    def test_about_compares_confirmed_text_and_one_category_without_publishing_remote_text(self):
        row = dict(name="Hexalith.Alpha", description="A module.", descriptionStatus="confirmed",
                   category="business", categoryStatus="confirmed")
        live = dict(full_name="Hexalith/Hexalith.Alpha", description="A module.",
                    topics=["other", "hexalith", "hexalith-business-module"])
        for changes, expected in [
                ({}, "aligned"), ({"description": "A module. "}, "description"),
                ({"topics": ["hexalith"]}, "topics"),
                ({"topics": [*live["topics"], "hexalith-technical-module"]}, "topics"),
                ({"description": None, "topics": []}, "description, topics"),
                ({"topics": None}, "unverified"), ({"full_name": "other/repo"}, "unverified")]:
            with self.subTest(changes=changes), patch("live_link_check.urlopen", return_value=io.BytesIO(
                    json.dumps(live | changes).encode())):
                self.assertEqual(check_about([row]), {"Hexalith.Alpha": expected})
        with patch("live_link_check.urlopen", side_effect=OSError("offline")) as api:
            for key in ("descriptionStatus", "categoryStatus"):
                self.assertEqual(check_about([row | {key: "proposed"}]), {"Hexalith.Alpha": "awaiting confirmation"})
            api.assert_not_called()
            self.assertEqual(check_about([row]), {"Hexalith.Alpha": "unverified"})

    def test_r13_deduplicates_urls_before_lychee_and_formats_report_with_drift(self):
        shared_bad = "https://docs.example-hexalith.org/broken"
        shared_good = "https://docs.dapr.io/"
        badge_url = "https://github.com/Hexalith/Hexalith.Alpha/actions/workflows/ci.yml/badge.svg"

        trees = {
            "Hexalith.Alpha": make_tree({
                "README.md": (
                    f"![CI]({badge_url})\n"
                    f"[Dapr]({shared_good})\n"
                    f"[Broken]({shared_bad})\n"
                ),
            }),
            "Hexalith.Beta": make_tree({
                "README.md": (
                    f"[Dapr]({shared_good})\n"
                    f"[Broken Again]({shared_bad})\n"
                ),
                ".github/hexalith-docs.json": json.dumps({
                    "mode": "warn",
                    "profile": "module",
                    "suppressions": [{
                        "file": "README.md",
                        "rule": "D-PLANNING",
                        "match": "3d3c42e5aac5ba805825da76410c181273ba90b1",
                        "reason": "Pinned action SHA",
                    }],
                }),
            }),
        }
        pins = {"Hexalith.Alpha": "a" * 40, "Hexalith.Beta": "b" * 40}
        url_map, raw_count, suppressions = collect_external_urls(
            ROOT, ["Hexalith.Alpha", "Hexalith.Beta"], pins, trees=trees
        )

        # 5 raw references deduplicated to 3 unique URLs.
        self.assertEqual(raw_count, 5)
        self.assertEqual(len(url_map), 3)
        self.assertEqual(len(url_map[shared_bad]), 2)
        self.assertEqual(suppressions, {"Hexalith.Alpha": 0, "Hexalith.Beta": 1})

        captured_urls: list[str] = []

        def fake_run(cmd, **_kwargs):
            if cmd[1] == "--version":
                return subprocess.CompletedProcess(cmd, 0, stdout="lychee 0.24.2\n", stderr="")
            input_file = Path(cmd[-1])
            captured_urls.extend(input_file.read_text(encoding="utf-8").splitlines())
            payload = {
                "error_map": {
                    str(input_file): [
                        {"url": shared_bad, "status": {"text": "Not Found", "code": 404}},
                    ],
                },
                "timeout_map": {},
            }
            # lychee exits 2 when broken URLs are found.
            return subprocess.CompletedProcess(cmd, 2, stdout=json.dumps(payload), stderr="")

        with patch("live_link_check.subprocess.run", side_effect=fake_run):
            broken, version = run_lychee(url_map, lychee_bin="lychee")

        # Verify lychee received each unique URL exactly once!
        self.assertEqual(captured_urls, sorted(url_map.keys()))
        self.assertEqual(len(captured_urls), 3)
        self.assertEqual(version, "lychee 0.24.2")
        self.assertEqual(len(broken), 1)
        self.assertEqual(broken[0].url, shared_bad)
        self.assertIn("404", broken[0].status)
        self.assertEqual([s.repository for s in broken[0].sources], ["Hexalith.Alpha", "Hexalith.Beta"])

        # Pin drift with one aligned, one drifted, and network-error resilience.
        def fake_fetcher(repo_name, **_kwargs):
            if repo_name == "Hexalith.Alpha":
                return "a" * 40
            return "c" * 40

        drift = check_pin_drift(["Hexalith.Alpha", "Hexalith.Beta"], pins, fetcher=fake_fetcher)
        self.assertEqual(
            drift,
            [
                DriftEntry("Hexalith.Alpha", "a" * 40, "a" * 40, "aligned"),
                DriftEntry("Hexalith.Beta", "b" * 40, "c" * 40, "drifted"),
            ],
        )

        report = format_markdown_report(
            title="Weekly documentation live-link report",
            docs_revision="d" * 40,
            repos=["Hexalith.Alpha", "Hexalith.Beta"],
            raw_url_count=raw_count,
            unique_url_count=len(url_map),
            broken=broken,
            drift=drift,
            suppressions_by_repo=suppressions,
            lychee_version=version,
        )
        self.assertIn("3 unique (deduplicated from 5 references)", report)
        self.assertIn(shared_bad, report)
        self.assertIn("Hexalith.Alpha:README.md:3", report)
        self.assertIn("Hexalith.Beta:README.md:2", report)
        self.assertIn("drifted", report)
        self.assertIn("Active `D-PLANNING` suppressions:** 1", report)

    def test_r13_pin_drift_network_error_is_recorded_without_crashing(self):
        pins = {"Hexalith.Alpha": "a" * 40}

        def failing_fetcher(_repo_name, **_kwargs):
            raise OSError("network unavailable")

        drift = check_pin_drift(["Hexalith.Alpha"], pins, fetcher=failing_fetcher)
        self.assertEqual(len(drift), 1)
        self.assertIsNone(drift[0].live_sha)
        self.assertTrue(drift[0].status.startswith("error:"))

    def test_linked_badge_extraction_and_url_canonicalization(self):
        badge_img = "https://github.com/Hexalith/Hexalith.Alpha/actions/workflows/ci.yml/badge.svg"
        badge_target = "https://github.com/Hexalith/Hexalith.Alpha/actions/workflows/ci.yml"
        trees = {
            "Hexalith.Alpha": make_tree({
                "README.md": (
                    f"[![CI]({badge_img})]({badge_target})\n"
                    "[Dapr](HTTPS://DOCS.DAPR.IO)\n"
                    "[CustomPort](https://Docs.Example-Hexalith.org:8443)\n"
                ),
            }),
            "Hexalith.Beta": make_tree({
                "README.md": "[Dapr](https://docs.dapr.io/)\n",
            }),
        }
        pins = {"Hexalith.Alpha": "a" * 40, "Hexalith.Beta": "b" * 40}
        url_map, raw_count, _ = collect_external_urls(
            ROOT, ["Hexalith.Alpha", "Hexalith.Beta"], pins, trees=trees
        )
        self.assertEqual(raw_count, 5)
        self.assertIn(badge_img, url_map)
        self.assertIn(badge_target, url_map)
        self.assertIn("https://docs.dapr.io/", url_map)
        self.assertIn("https://docs.example-hexalith.org:8443/", url_map)
        self.assertEqual(len(url_map["https://docs.dapr.io/"]), 2)
        self.assertEqual(clean_external_url("HTTPS://DOCS.DAPR.IO"), "https://docs.dapr.io/")
        self.assertEqual(clean_external_url("https://Docs.Dapr.Io:8443"), "https://docs.dapr.io:8443/")

        # Incoming lychee failure without trailing slash still resolves against canonical url_map.
        broken = parse_lychee_json(
            {"error_map": {"urls.txt": [{"url": "https://docs.dapr.io", "status": {"text": "Timeout"}}]}},
            url_map,
        )
        self.assertEqual(len(broken), 1)
        self.assertEqual(broken[0].url, "https://docs.dapr.io/")
        self.assertEqual([s.repository for s in broken[0].sources], ["Hexalith.Alpha", "Hexalith.Beta"])

    def test_fragment_removal_preserves_path_and_anchor_punctuation(self):
        base = "https://docs.dapr.io/guide."
        url = base + "#intro,;:"
        for include, expected in ((False, base), (True, url)):
            urls, _, _ = collect_external_urls(
                ROOT, ["A"], {"A": "a" * 40}, trees={"A": make_tree({"README.md": f"[guide]({url})"})},
                include_fragments=include,
            )
            self.assertEqual(list(urls), [expected])
            broken = parse_lychee_json(
                {"error_map": {"in": [{"url": expected}]}}, urls, include_fragments=include
            )
            self.assertEqual(broken[0].sources, (LinkSource("A", "README.md", 1),))

    def test_fragment_policy_matches_lychee_and_preserves_every_source(self):
        base = "https://docs.dapr.io/guide?q=1"
        tree = make_tree({"README.md": f"[a]({base}#a)\n[b]({base}#b)\n"})
        pins = {"A": "a" * 40}
        for include in (False, True):
            with self.subTest(include=include):
                urls, raw, _ = collect_external_urls(
                    ROOT, ["A", "A"], pins, trees={"A": tree}, include_fragments=include
                )
                self.assertEqual(raw, 2)
                self.assertEqual(list(urls), [base + "#a", base + "#b"] if include else [base])

                def fake_run(cmd, **kwargs):
                    if cmd[1] == "--version":
                        return subprocess.CompletedProcess(cmd, 0, stdout="lychee 0.24.2\n")
                    self.assertEqual("--include-fragments" in cmd, include)
                    self.assertEqual(Path(cmd[-1]).read_text().splitlines(), list(urls))
                    errors = [{"url": base + suffix, "status": "Timeout"} for suffix in ("#a", "#b")]
                    return subprocess.CompletedProcess(cmd, 2, stdout=json.dumps({"error_map": {"in": errors}}))

                with patch("live_link_check.subprocess.run", side_effect=fake_run):
                    broken, _ = run_lychee(urls, include_fragments=include)
                self.assertEqual([link.url for link in broken], list(urls))
                self.assertEqual([s.line for link in broken for s in link.sources], [1, 2])

    def test_wrong_version_stops_before_execution_and_bad_tool_output_fails(self):
        urls = {"https://docs.dapr.io/": []}
        for version in ("lychee 0.24.20", "lychee 0.24.2-beta", "lychee 0.24.1"):
            with patch("live_link_check.subprocess.run", return_value=subprocess.CompletedProcess([], 0, version)) as run:
                with self.assertRaisesRegex(ValueError, "expected lychee"):
                    run_lychee(urls)
                run.assert_called_once()
        for code, output in ((1, ""), (0, "bad json"), (2, "{}")):
            with patch("live_link_check.subprocess.run", side_effect=[
                subprocess.CompletedProcess([], 0, "lychee 0.24.2"),
                subprocess.CompletedProcess([], code, output, "failure"),
            ]), self.assertRaises(ValueError):
                run_lychee(urls)

    def test_update_issue_paginates_past_pull_requests_before_patch_or_create(self):
        first = [{"number": 1, "title": "report", "pull_request": {}}] + [{"title": "other"}] * 99
        for second, method, suffix in (([{"title": "report", "number": 123}], "PATCH", "/123"), ([], "POST", "")):
            responses = [io.BytesIO(json.dumps(body).encode()) for body in (first, second, {"html_url": "result"})]
            with patch("live_link_check.urlopen", side_effect=responses) as api:
                self.assertEqual(update_pinned_issue("owner/repo", "report", "body", token="test"), "result")
            requests = [call.args[0] for call in api.call_args_list]
            self.assertEqual([r.get_method() for r in requests], ["GET", "GET", method])
            self.assertIn("&page=1", requests[0].full_url)
            self.assertIn("&page=2", requests[1].full_url)
            self.assertTrue(requests[2].full_url.endswith("/issues" + suffix))
            self.assertEqual(json.loads(requests[2].data), {"title": "report", "body": "body"})

    def test_live_cli_modes_and_failures_are_offline(self):
        repo = "Hexalith.Docs"
        selection = ["--repo", repo, "--repo", repo]
        failed = BrokenLink("https://docs.dapr.io/", "404", (LinkSource(repo, "README.md", 3),))
        with (patch("live_link_check.run_lychee", return_value=([failed], "lychee 0.24.2")) as run,
              patch("live_link_check.check_pin_drift", return_value=[]) as drift,
              patch("live_link_check.check_about", return_value={repo: "topics"}) as about,
              patch("live_link_check.update_pinned_issue", side_effect=OSError("issue failed")),
              redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err):
            self.assertEqual(main([*selection, "--dry-run", "--weekly", "--update-issue", "owner/repo"]), 0)
            run.assert_not_called()
            drift.assert_not_called()
            about.assert_not_called()
            self.assertIn("across 1 repository", out.getvalue())
            self.assertEqual(main(selection), 1)
            self.assertIn("Broken destinations:** 1", out.getvalue())
            self.assertEqual(main([*selection, "--weekly"]), 0)
            self.assertEqual(drift.call_args.args[0], [repo])
            self.assertEqual([row["name"] for row in about.call_args.args[0]], [repo])
            self.assertIn("| Hexalith.Docs | topics |", out.getvalue())
            self.assertEqual(main([*selection, "--weekly", "--update-issue", "owner/repo"]), 1)
            self.assertIn("issue failed", err.getvalue())
            run.return_value = ([], "lychee 0.24.2")
            self.assertEqual(main(selection), 0)
            run.side_effect = ValueError("tool failed")
            self.assertEqual(main([*selection, "--weekly"]), 1)
            self.assertIn("tool failed", err.getvalue())

    def test_update_pinned_issue_paginates_to_find_older_issue(self):
        title = "Weekly documentation live-link report"
        requests_seen: list[tuple[str, str]] = []

        class FakeResponse:
            def __init__(self, body: object, link: str | None = None):
                self._payload = json.dumps(body).encode("utf-8")
                self.headers = {"Link": link} if link else {}

            def read(self) -> bytes:
                return self._payload

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        page1_url = "https://api.github.com/repos/Hexalith/Hexalith.Docs/issues?state=open&per_page=100&page=1"
        page2_url = "https://api.github.com/repos/Hexalith/Hexalith.Docs/issues?state=open&per_page=100&page=2"
        patch_url = "https://api.github.com/repos/Hexalith/Hexalith.Docs/issues/42"

        def fake_urlopen(req, **_kwargs):
            method = req.get_method()
            requests_seen.append((method, req.full_url))
            if req.full_url == page1_url:
                return FakeResponse(
                    [{"number": 101, "title": title, "pull_request": {}}],
                    link=f'<{page2_url}>; rel="next", <{page2_url}>; rel="last"',
                )
            if req.full_url == page2_url:
                return FakeResponse([{"number": 42, "title": title}])
            if req.full_url == patch_url and method == "PATCH":
                return FakeResponse({"html_url": "https://github.com/Hexalith/Hexalith.Docs/issues/42"})
            raise AssertionError(f"Unexpected request: {method} {req.full_url}")

        with patch("live_link_check.urlopen", side_effect=fake_urlopen):
            issue_url = update_pinned_issue("Hexalith/Hexalith.Docs", title, "Body", token="tok")

        self.assertEqual(issue_url, "https://github.com/Hexalith/Hexalith.Docs/issues/42")
        self.assertEqual(
            requests_seen,
            [("GET", page1_url), ("GET", page2_url), ("PATCH", patch_url)],
        )


if __name__ == "__main__":
    unittest.main()
