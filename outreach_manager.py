"""Local CSV-backed recruiter outreach tracking with input validation."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

FILE = Path("outreach_history.csv")
COLUMNS = [
    "recruiter_name", "recruiter_email", "company", "job_title",
    "status", "contact_date", "followup_date", "notes"
]
STATUSES = {"Pending", "Contacted", "Replied", "No Response", "Closed"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")


def load_outreach_history() -> pd.DataFrame:
    if not FILE.exists():
        return pd.DataFrame(columns=COLUMNS)
    data = pd.read_csv(FILE)
    for column in COLUMNS:
        if column not in data.columns:
            data[column] = ""
    return data[COLUMNS].copy()


def save_outreach_history(data: pd.DataFrame) -> None:
    data.reindex(columns=COLUMNS).to_csv(FILE, index=False)


def add_outreach_record(record: dict) -> pd.DataFrame:
    name = str(record.get("recruiter_name", "")).strip()
    email = str(record.get("recruiter_email", "")).strip().lower()
    if not name:
        raise ValueError("Recruiter name is required.")
    if not EMAIL_RE.fullmatch(email):
        raise ValueError("Enter a valid recruiter email format.")
    status = str(record.get("status", "Pending"))
    if status not in STATUSES:
        raise ValueError("Invalid outreach status.")
    data = load_outreach_history()
    if not data.empty and data["recruiter_email"].fillna("").str.strip().str.casefold().eq(email.casefold()).any():
        raise ValueError("This recruiter email is already in outreach history.")
    cleaned = {key: str(record.get(key, "")).strip() for key in COLUMNS}
    cleaned["recruiter_email"] = email
    cleaned["status"] = status
    data = pd.concat([data, pd.DataFrame([cleaned])], ignore_index=True)
    save_outreach_history(data)
    return data


def update_outreach_status(index: int, status: str) -> pd.DataFrame:
    if status not in STATUSES:
        raise ValueError("Invalid outreach status.")
    data = load_outreach_history()
    if not 0 <= int(index) < len(data):
        raise IndexError("Selected outreach record no longer exists.")
    data.loc[int(index), "status"] = status
    save_outreach_history(data)
    return data
