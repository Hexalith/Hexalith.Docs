import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from calibrate_planning import CalibrationHit, RepoCalibration, classify_hit, file_identity, render_report, run_calibration
from registry_sources import DOCS, EXTERNAL, GitTree
from validate_registry import ROOT


def make_tree(files: dict[str, str]) -> GitTree:
    tree = GitTree.__new__(GitTree)
    tree.files = set(files)
    tree.read = files.__getitem__
    return tree


class CalibratePlanningTests(unittest.TestCase):
    def test_r2_calibration_dispositions_and_21_repo_report(self):
        action_sha = "3d3c42e5aac5ba805825da76410c181273ba90b1"
        sub_sha = "94e0d13a358b8e945fd20245eb46043a36fbde36"
        prose_sha = "1234567890abcdef1234567890abcdef12345678"
        placeholder_sha = "0" * 40

        self.assertEqual(
            classify_hit("sha-40", action_sha, f"uses: actions/checkout@{action_sha}", set()),
            "pinned-sha",
        )
        self.assertEqual(
            classify_hit("sha-40", sub_sha, f"Pinned submodule `{sub_sha}`.", {sub_sha}),
            "pinned-sha",
        )
        self.assertEqual(
            classify_hit("sha-40", placeholder_sha, f"Example hash `{placeholder_sha}`.", set()),
            "false-positive",
        )
        self.assertEqual(
            classify_hit("sha-40", prose_sha, f"Reviewed commit `{prose_sha}` in prose.", set()),
            "true-positive",
        )
        self.assertEqual(classify_hit("story-id", "Story 2.1", "See Story 2.1.", set()), "true-positive")

        pins = {
            DOCS: "a" * 40,
            EXTERNAL: "b" * 40,
            "Hexalith.Builds": sub_sha,
        }
        for i in range(18):
            pins[f"Hexalith.Repo{i:02d}"] = f"{i:040x}"

        trees = {name: make_tree({"README.md": f"# {name}\n\nClean README.\n"}) for name in pins}
        trees[EXTERNAL] = make_tree({"LICENSE": "MIT\n"})  # 0 checked pages
        trees["Hexalith.Repo00"] = make_tree({
            "README.md": (
                "# Hexalith.Repo00\n\n"
                "See [notes](_bmad-output/notes.md), Epic 2, Story 2.1, FR-42, NFR-5, UJ-1, SM-2.\n"
                "Run https://github.com/Hexalith/Hexalith.Repo00/actions/runs/12345.\n"
                f"Action actions/checkout@{action_sha}.\n"
                f"Submodule `{sub_sha}` and raw `{prose_sha}` and example `{placeholder_sha}`.\n"
            ),
        })

        active_pins, results = run_calibration(
            ROOT,
            pins=pins,
            trees=trees,
            submodules_by_repo={"Hexalith.Repo00": {sub_sha}},
        )
        self.assertEqual(len(results), 21)
        report = render_report(ROOT, active_pins, results)

        # Verify metadata, all 21 SHAs, coverage, and all three dispositions appear in the report.
        self.assertIn("Revision Metadata", report)
        self.assertIn("docs/documentation-standard.md", report)
        for name, sha in pins.items():
            self.assertIn(name, report)
            self.assertIn(sha, report)
        self.assertIn("No root README.md or linked docs pages at pinned revision", report)
        self.assertIn("`true-positive`", report)
        self.assertIn("`false-positive`", report)
        self.assertIn("`pinned-sha`", report)

        repo00 = next(r for r in results if r.repository == "Hexalith.Repo00")
        dispositions = {hit.disposition for hit in repo00.hits}
        self.assertEqual(dispositions, {"true-positive", "false-positive", "pinned-sha"})

    def test_identity_compares_raw_blob_bytes_including_bom(self):
        blob = b"\xef\xbb\xbftext\r\n"
        with (tempfile.TemporaryDirectory() as tmp, patch("calibrate_planning.git", return_value="abc\n"),
              patch("calibrate_planning.git_bytes", return_value=blob) as read):
            root = Path(tmp)
            (root / "page").write_bytes(blob)
            self.assertEqual(file_identity(root, "HEAD", "page"), "blob `abc`")
            read.assert_called_once_with(root, "cat-file", "blob", "abc")
            (root / "page").write_bytes(blob[3:])
            self.assertIn("working sha256", file_identity(root, "HEAD", "page"))

    def test_pinned_rule_count_and_identity_ignore_working_standard(self):
        standard = "| Rule | Requirement | Verification |\n|---|---|---|\n| D-README | Root | Check |"
        with (patch("calibrate_planning.git", return_value="abc\n") as git,
              patch("calibrate_planning.file_identity", return_value="working")):
            report = render_report(ROOT, {DOCS: "f" * 40}, [], standard=standard)
        git.assert_called_once_with(ROOT, "rev-parse", "--verify", "f" * 40 + ":docs/documentation-standard.md")
        self.assertIn("1 rules) | blob `abc` |", report)

    def test_all_table_widths_survive_pipes_in_patterns_and_hits(self):
        hit = CalibrationHit(DOCS, "a|b.md", 2, "A|B", "x|y", "true-positive")
        item = RepoCalibration(DOCS, "f" * 40, (hit.file,), (hit,), "note|extra")
        report = render_report(ROOT, {DOCS: item.revision}, [item])
        self.assertIn(r"N?FR\|UJ\|SM", report)
        self.assertIn(r"`a\|b.md` | 2 | `A\|B` | `x\|y`", report)
        width = None
        for line in report.splitlines():
            if line.startswith("|"):
                actual = len(re.findall(r"(?<!\\)\|", line))
                width = width or actual
                self.assertEqual(actual, width, line)
            else:
                width = None

    def test_r2_missing_local_git_object_fails_explicitly(self):
        pins = {DOCS: "f" * 40, EXTERNAL: "e" * 40}
        for i in range(19):
            pins[f"Hexalith.Repo{i:02d}"] = f"{i:040x}"
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "missing local repository"):
                run_calibration(Path(tmp), pins=pins)


if __name__ == "__main__":
    unittest.main()
