"""Connect to an explicitly authorized job-post API.

This module intentionally does not automate LinkedIn login, browser scraping,
session-cookie reuse, or bypass access controls. Configure a provider endpoint
that you are permitted to use.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any

import pandas as pd
import requests

REQUIRED_COLUMNS = [
    "job_title", "company", "location", "posted_at", "keyword",
    "recruiter_name", "recruiter_email", "post_url"
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
US_TERMS = re.compile(
    r"\b(United States|USA|U\.S\.|US-based|New York|California|Texas|"
    r"Florida|Illinois|Washington|Massachusetts|New Jersey|Georgia|"
    r"Virginia|Arizona|Colorado|Ohio|Michigan|Pennsylvania)\b",
    re.IGNORECASE,
)
NON_US_TERMS = re.compile(
    r"\b(India|Canada|United Kingdom|UK|Pune|Hyderabad|Bengaluru|"
    r"Bangalore|Noida|Gurugram|Chennai|Mumbai)\b",
    re.IGNORECASE,
)

KEYWORDS = [
    "Java Developer C2C", "Bench", "Sales", "W2", "Full-Time", "Hotlist"
]


def _first(item: dict[str, Any], *keys: str, default: str = "") -> str:
    for key in keys:
        value = item.get(key)
        if value not in (None, ""):
            return str(value).strip()
    return default


def _extract_email(item: dict[str, Any], text: str) -> str:
    direct = _first(item, "recruiter_email", "email", "contact_email")
    if direct and EMAIL_RE.fullmatch(direct):
        return direct
    matches = EMAIL_RE.findall(text or "")
    return matches[0] if matches else ""


def _normalise_payload(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        for key in ("jobs", "results", "data", "posts", "items"):
            value = payload.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]
    raise ValueError(
        "Unsupported API response. Expected a JSON list or an object "
        "containing jobs/results/data/posts/items."
    )


def fetch_authorized_jobs(
    endpoint: str,
    api_token: str = "",
    keywords: list[str] | None = None,
    location: str = "United States",
    hours: int = 24,
    limit: int = 100,
    timeout: int = 25,
) -> pd.DataFrame:
    """Fetch and normalize job records from a provider-authorized REST API."""
    if not endpoint.lower().startswith("https://"):
        raise ValueError("Use an HTTPS API endpoint.")
    if not 1 <= hours <= 168:
        raise ValueError("Hours must be between 1 and 168.")
    if not 1 <= limit <= 500:
        raise ValueError("Limit must be between 1 and 500.")

    params = {
        "keywords": ",".join(keywords or KEYWORDS),
        "location": location,
        "posted_within_hours": hours,
        "limit": limit,
    }
    headers = {"Accept": "application/json"}
    if api_token.strip():
        headers["Authorization"] = f"Bearer {api_token.strip()}"

    response = requests.get(
        endpoint, params=params, headers=headers, timeout=timeout
    )
    response.raise_for_status()
    raw_items = _normalise_payload(response.json())

    rows = []
    for item in raw_items:
        description = _first(
            item, "description", "job_description", "content", "text", "body"
        )
        title = _first(item, "job_title", "title", "position", "role")
        company = _first(item, "company", "company_name", "organization")
        location_value = _first(item, "location", "job_location", "city")
        posted_at = _first(
            item, "posted_at", "created_at", "published_at", "date"
        )
        recruiter_name = _first(
            item, "recruiter_name", "author_name", "contact_name", "name"
        )
        email = _extract_email(item, description)
        post_url = _first(item, "post_url", "url", "job_url", "link")
        combined = " ".join([title, description, _first(item, "keyword")])
        matched = next(
            (k for k in (keywords or KEYWORDS)
             if k.casefold() in combined.casefold()),
            _first(item, "keyword", default="Other"),
        )
        rows.append({
            "job_title": title,
            "company": company,
            "location": location_value,
            "posted_at": posted_at,
            "keyword": matched,
            "recruiter_name": recruiter_name,
            "recruiter_email": email,
            "post_url": post_url,
            "job_description": description,
        })

    frame = pd.DataFrame(rows)
    if frame.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS + ["job_description"])

    frame["posted_at"] = pd.to_datetime(
        frame["posted_at"], errors="coerce", utc=True
    )
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    frame = frame[frame["posted_at"].notna() & (frame["posted_at"] >= cutoff)]
    frame = frame[
        frame["location"].fillna("").astype(str).str.contains(
            US_TERMS, na=False
        )
    ]
    frame = frame[
        ~frame["location"].fillna("").astype(str).str.contains(
            NON_US_TERMS, na=False
        )
    ]
    frame["recruiter_email"] = frame["recruiter_email"].fillna("").astype(str)
    frame = frame.drop_duplicates(
        subset=["post_url"] if frame["post_url"].fillna("").ne("").any()
        else ["job_title", "company", "location"]
    )
    return frame.reset_index(drop=True)
