import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from live_link_check import (
    DriftEntry,
    check_pin_drift,
    clean_external_url,
    collect_external_urls,
    format_markdown_report,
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

        page1_url = "https://api.github.com/repos/Hexalith/Hexalith.Docs/issues?state=open&per_page=100"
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
