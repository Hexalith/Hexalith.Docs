import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from inventory import forecast, inventory_confirmed, ledger_rows
from registry_sources import docs_inventory_revision


class InventoryTests(unittest.TestCase):
    revision = "a" * 40
    reviewed = "d" * 40

    def setUp(self):
        self.packages = {"ids": []}
        self.row = ["Pending", "Pending", "Unverified", "Pending (0 proposed)", "Pending"]

    def confirm(self, ids):
        self.packages["ownerConfirmation"] = {
            "status": "confirmed", "sourceRevision": self.revision, "ids": ids,
        }

    def report(self):
        modules = [{"name": "Module", "packages": self.packages}]
        return forecast(modules, {"Module": self.revision}, {"Module": self.row},
                        verify_docs_review=lambda name, sha: name == "Module" and sha == self.reviewed)

    def test_confirmed_empty_inventory_permits_exemption_but_does_not_accept_migration(self):
        self.confirm([])
        self.row[3:] = ["Confirmed (0)", "Not applicable"]
        result = self.report()
        self.assertTrue(result["inventoryComplete"])
        self.assertTrue(result["repositories"]["Module"]["packageExempt"])
        self.assertEqual(result["openMigrations"], 1)
        self.assertEqual(result["unknownPackageCounts"], 0)

    def accept(self):
        self.confirm([])
        self.row[:] = [
            "2024-02-29 / owner",
            f"Passed {self.reviewed} [Docs](https://github.com/Hexalith/Hexalith.Docs/actions/runs/12)",
            f"Passed {self.revision} [fail-mode](https://github.com/Hexalith/Module/actions/runs/34)",
            "Confirmed (0)", "Not applicable",
        ]

    def test_only_real_dates_with_completed_reviews_close_a_migration(self):
        self.accept()
        self.assertEqual(self.report()["openMigrations"], 0)
        for day in ("2023-02-29", "2024-13-01", "2024-02-31", "20240229"):
            self.row[0] = day + " / owner"
            with self.subTest(day=day), self.assertRaisesRegex(ValueError, "acceptance date"):
                self.report()
        self.row[0] = "2024-02-29 / owner"
        for index, label in ((1, "readability"), (2, "hosted docs check")):
            passing = self.row[index]
            for failed in ("", "Pending", "Unverified", "Failed", "Warnings", "Passed",
                           passing.split(" [")[0], passing.replace("/Hexalith/", "/Other/")):
                self.row[index] = failed
                with self.subTest(label=label, failed=failed), self.assertRaisesRegex(ValueError, label):
                    self.report()
            self.row[index] = passing

    def test_renewed_inventory_cannot_reuse_reviews_from_an_earlier_revision(self):
        self.accept()
        previous = self.revision
        self.revision = "b" * 40
        self.confirm([])
        with self.assertRaisesRegex(ValueError, "hosted docs check"):
            self.report()
        self.row[2] = self.row[2].replace(previous, self.revision)
        self.reviewed = "c" * 40
        self.assertEqual(self.report()["openMigrations"], 1)

    def test_empty_legacy_inventory_stays_pending_and_cannot_close_migration(self):
        result = self.report()
        self.assertFalse(result["inventoryComplete"])
        self.assertEqual(result["unknownPackageCounts"], 1)
        self.assertFalse(result["repositories"]["Module"]["packageExempt"])
        self.row[4] = "Not applicable"
        with self.assertRaisesRegex(ValueError, "must be 'Pending'"):
            self.report()
        self.row[4] = "Pending"
        self.row[0] = "2026-12-01 / owner"
        with self.assertRaisesRegex(ValueError, "stay open"):
            self.report()

    def test_same_size_changed_set_invalidates_approval_and_past_verification(self):
        self.confirm(["Old"])
        self.packages["ids"] = ["New"]
        self.row[3:] = ["Pending (1 proposed)", "0 of 1 verified"]
        result = self.report()
        self.assertFalse(result["inventoryComplete"])
        self.assertEqual(result["openMigrations"], 1)
        self.assertEqual(result["knownIdsAwaitingVerification"], 1)
        self.assertEqual(result["publishersAwaitingVerification"], 1)
        self.row[4] = "1 of 1 verified"
        with self.assertRaisesRegex(ValueError, "invalid ledger progress"):
            self.report()

    def test_confirmed_inventory_is_order_independent_and_accounts_for_remaining_work(self):
        self.confirm(["Two", "One"])
        self.packages["ids"] = ["One", "Two"]
        self.row[3:] = ["Confirmed (2)", f"1 of 2 verified v1.2.3 {self.revision} Two,One"]
        result = self.report()
        self.assertTrue(result["inventoryComplete"])
        self.assertEqual(result["knownIdsAwaitingVerification"], 1)
        self.assertFalse(result["repositories"]["Module"]["packageExempt"])

    def test_renewed_inventory_requires_new_verification_even_for_the_same_count(self):
        self.packages["ids"] = ["New"]
        self.confirm(["New"])
        self.row[3] = "Confirmed (1)"
        for stale in (f"v1.2.3 {self.revision} Old", f"v1.2.3 {'b' * 40} New",
                      f"{self.revision} New", "v1.2.3"):
            self.row[4] = "1 of 1 verified " + stale
            with self.subTest(stale=stale), self.assertRaisesRegex(ValueError, "verified progress"):
                self.report()
        self.row[4] = f"1 of 1 verified v2.0.0 {self.revision} New"
        self.assertEqual(self.report()["knownIdsAwaitingVerification"], 0)

    def test_release_progress_uses_stable_publication_versions(self):
        self.packages["ids"] = ["Example"]
        self.confirm(["Example"])
        self.row[3] = "Confirmed (1)"
        for version in ("1.2", "v1.2.3.4+ci-1.build", "1.2.3+sha.1234abcd"):
            self.row[4] = f"1 of 1 verified {version} {self.revision} Example"
            with self.subTest(version=version):
                self.assertEqual(self.report()["knownIdsAwaitingVerification"], 0)
        for version in ("1.2.3+ci_1", "v1.2+ci..1", "1.2+.ci", "1.2+ci.", "1.2+é", "1.2-beta", "١.2"):
            self.row[4] = f"1 of 1 verified {version} {self.revision} Example"
            with self.subTest(version=version), self.assertRaisesRegex(ValueError, "verified progress"):
                self.report()

    def test_wrong_revision_proposal_and_changed_to_empty_are_pending(self):
        self.confirm([])
        self.assertFalse(inventory_confirmed(self.packages, "b" * 40))
        self.packages["ownerConfirmation"]["status"] = "proposed"
        self.assertFalse(self.report()["inventoryComplete"])
        self.confirm(["Removed"])
        self.assertFalse(self.report()["inventoryComplete"])

    def test_malformed_owner_evidence_is_an_error(self):
        self.confirm([])
        self.packages["ownerConfirmation"]["sourceRevision"] = "short"
        with self.assertRaisesRegex(ValueError, "sourceRevision"):
            self.report()

    @patch("registry_sources.git")
    def test_docs_can_record_an_earlier_approval_only_for_unchanged_sources(self, git):
        self.confirm([])
        current = "b" * 40
        git.side_effect = [self.revision, "", self.revision, "src/Changed.csproj"]
        for expected in [True, False]:
            revision = docs_inventory_revision(Path("."), self.packages, current)
            self.assertEqual(inventory_confirmed(self.packages, revision), expected)

    def test_exposure_table_does_not_set_inventory_status(self):
        rows = ledger_rows("""| Repository | Level 1 | Review | Check | Owner inventory review | Verified republish count |
| --- | --- | --- | --- | --- | --- |
| Module | Pending | Pending | Unverified | Pending (0 proposed) | Pending |

| Repository | Exposure |
| Module | Approved |""")
        self.assertEqual(rows["Module"], self.row)
