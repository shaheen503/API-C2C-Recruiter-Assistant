import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gmail_sender


class GmailSenderValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.history_file = Path(self.temp_dir.name) / "email_sent_history.csv"
        self.file_patch = patch.object(gmail_sender, "HISTORY_FILE", self.history_file)
        self.file_patch.start()
        self.env_patch = patch.dict(
            os.environ,
            {"SMTP_EMAIL": "owner@example.com", "SMTP_APP_PASSWORD": "test-only"},
            clear=False,
        )
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.file_patch.stop()
        self.temp_dir.cleanup()

    def test_invalid_recipient_is_rejected_before_smtp(self):
        with self.assertRaises(ValueError):
            gmail_sender.send_single_email("not-an-email", "Subject", "Body")

    def test_empty_subject_is_rejected(self):
        with self.assertRaises(ValueError):
            gmail_sender.send_single_email("recruiter@example.com", " ", "Body")

    def test_missing_credentials_are_reported(self):
        with patch.dict(os.environ, {"SMTP_EMAIL": "", "SMTP_APP_PASSWORD": ""}):
            with self.assertRaises(RuntimeError):
                gmail_sender.send_single_email("recruiter@example.com", "Subject", "Body")


if __name__ == "__main__":
    unittest.main()
