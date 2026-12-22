"""Validated job-data helpers shared by the dashboard and tests."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

import pandas as pd

REQUIRED_COLUMNS = [
    "job_title", "company", "location", "posted_at",
    "keyword", "recruiter_name", "recruiter_email", "post_url",
]
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")
US_RE = re.compile(
    r"\\b(?:USA|U\\.?S\\.?A\\.?|United States(?: of America)?|"
    r"Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|"
    r"Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|"
    r"Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|"
    r"Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|"
    r"New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|"
    r"Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|"
    r"Virginia|Washington|West Virginia|Wisconsin|Wyoming|District of Columbia)\\b",
    re.IGNORECASE,
)
US_CODES = re.compile(r"(?:,\\s*|\\s)(?:AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC)(?:\\s+\\d{5})?$", re.IGNORECASE)


def validate_job_frame(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Return a safe copy with required columns and a list of validation issues."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Job data must be a pandas DataFrame.")
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        return pd.DataFrame(), [f"Missing required columns: {', '.join(missing)}"]
    data = frame.copy()
    for column in REQUIRED_COLUMNS:
        data[column] = data[column].fillna("").astype(str).str.strip()
    data["posted_at"] = pd.to_datetime(data["posted_at"], errors="coerce", utc=True)
    issues = []
    if data["posted_at"].isna().any():
        issues.append(f"{int(data['posted_at'].isna().sum())} row(s) have invalid or missing posted_at dates.")
    if data["job_title"].eq("").any():
        issues.append(f"{int(data['job_title'].eq('').sum())} row(s) have no job title.")
    return data, issues


def is_us_location(value: object) -> bool:
    location = str(value or "").strip()
    if not location:
        return False
    if US_RE.search(location) or US_CODES.search(location):
        return True
    return False


def filter_jobs(
    frame: pd.DataFrame,
    keywords: list[str] | None = None,
    us_only: bool = True,
    last_24_hours: bool = True,
    now: datetime | None = None,
) -> pd.DataFrame:
    data, issues = validate_job_frame(frame)
    if issues and data.empty:
        raise ValueError("; ".join(issues))
    if data.empty:
        return data
    result = data.copy()
    if keywords:
        searchable_columns = [c for c in ("job_title", "keyword", "job_description") if c in result]
        searchable = result[searchable_columns].fillna("").astype(str).agg(" ".join, axis=1)
        pattern = "|".join(re.escape(word) for word in keywords)
        result = result[searchable.str.contains(pattern, case=False, regex=True, na=False)]
    if us_only:
        result = result[result["location"].map(is_us_location)]
    if last_24_hours:
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        cutoff = pd.Timestamp(current.astimezone(timezone.utc) - timedelta(hours=24))
        result = result[result["posted_at"].notna() & (result["posted_at"] >= cutoff)]
    return result.reset_index(drop=True)


def find_duplicate_rows(frame: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    data = frame.copy()
    urls = data.get("post_url", pd.Series("", index=data.index)).fillna("").astype(str).str.strip().str.lower()
    fallback = (
        data.get("job_title", pd.Series("", index=data.index)).fillna("").astype(str).str.strip().str.lower() + "|" +
        data.get("company", pd.Series("", index=data.index)).fillna("").astype(str).str.strip().str.lower() + "|" +
        data.get("location", pd.Series("", index=data.index)).fillna("").astype(str).str.strip().str.lower()
    )
    keys = urls.where(urls.ne(""), fallback)
    mask = keys.duplicated(keep="first")
    duplicates = data.loc[mask].copy()
    return duplicates, int(mask.sum())


def validate_email_addresses(values: pd.Series) -> pd.Series:
    return values.fillna("").astype(str).str.strip().str.fullmatch(EMAIL_RE, na=False)
