import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import outreach_manager


class OutreachManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.history_file = Path(self.temp_dir.name) / "outreach_history.csv"
        self.file_patch = patch.object(outreach_manager, "FILE", self.history_file)
        self.file_patch.start()

    def tearDown(self):
        self.file_patch.stop()
        self.temp_dir.cleanup()

    def record(self, email="alex@example.com"):
        return {
            "recruiter_name": "Alex Recruiter",
            "recruiter_email": email,
            "company": "Example Co",
            "job_title": "Python Developer",
            "status": "Pending",
            "contact_date": "2026-12-22",
            "followup_date": "2026-12-25",
            "notes": "Test record",
        }

    def test_add_record_and_load(self):
        outreach_manager.add_outreach_record(self.record())
        loaded = outreach_manager.load_outreach_history()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded.iloc[0]["recruiter_email"], "alex@example.com")

    def test_duplicate_email_is_rejected_case_insensitively(self):
        outreach_manager.add_outreach_record(self.record())
        with self.assertRaises(ValueError):
            outreach_manager.add_outreach_record(self.record("ALEX@example.com"))

    def test_invalid_email_is_rejected(self):
        with self.assertRaises(ValueError):
            outreach_manager.add_outreach_record(self.record("not-an-email"))

    def test_status_update_is_saved(self):
        outreach_manager.add_outreach_record(self.record())
        outreach_manager.update_outreach_status(0, "Replied")
        self.assertEqual(
            outreach_manager.load_outreach_history().iloc[0]["status"], "Replied"
        )


if __name__ == "__main__":
    unittest.main()
