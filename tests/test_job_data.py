import unittest
from datetime import datetime, timezone

import pandas as pd

from job_data import filter_jobs, find_duplicate_rows, is_us_location, validate_email_addresses


class JobDataTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
        self.jobs = pd.DataFrame([
            {
                "job_title": "Java Developer",
                "company": "Northwind",
                "location": "Austin, TX",
                "posted_at": "2026-12-22T11:00:00Z",
                "keyword": "Other",
                "recruiter_name": "Alex",
                "recruiter_email": "alex@example.com",
                "post_url": "https://example.com/1",
                "job_description": "Java Developer C2C opportunity",
            },
            {
                "job_title": "Sales Associate",
                "company": "Example",
                "location": "Bengaluru, India",
                "posted_at": "2026-12-22T11:00:00Z",
                "keyword": "Sales",
                "recruiter_name": "Sam",
                "recruiter_email": "bad-email",
                "post_url": "https://example.com/2",
                "job_description": "Full-Time sales role",
            },
            {
                "job_title": "Java Developer",
                "company": "Old Co",
                "location": "California, USA",
                "posted_at": "2026-12-20T11:00:00Z",
                "keyword": "Java Developer C2C",
                "recruiter_name": "Taylor",
                "recruiter_email": "taylor@example.com",
                "post_url": "https://example.com/3",
                "job_description": "C2C contract",
            },
        ])

    def test_keyword_searches_description_not_only_keyword_column(self):
        result = filter_jobs(
            self.jobs, ["Java Developer C2C"], us_only=False,
            last_24_hours=False, now=self.now
        )
        self.assertEqual(len(result), 2)

    def test_us_and_last_24_hour_filters(self):
        result = filter_jobs(self.jobs, [], us_only=True, last_24_hours=True, now=self.now)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["company"], "Northwind")

    def test_us_location_recognises_state_code_and_rejects_india(self):
        self.assertTrue(is_us_location("Austin, TX"))
        self.assertTrue(is_us_location("California, USA"))
        self.assertFalse(is_us_location("Bengaluru, India"))

    def test_duplicate_posts_detected_by_url(self):
        data = pd.concat([self.jobs.iloc[[0]], self.jobs.iloc[[0]]], ignore_index=True)
        duplicates, count = find_duplicate_rows(data)
        self.assertEqual(count, 1)
        self.assertEqual(len(duplicates), 1)

    def test_email_validation_is_syntax_only(self):
        result = validate_email_addresses(pd.Series(["alex@example.com", "bad-email"]))
        self.assertEqual(result.tolist(), [True, False])


if __name__ == "__main__":
    unittest.main()
