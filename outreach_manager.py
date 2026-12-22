import pandas as pd
from pathlib import Path

FILE = Path("outreach_history.csv")

COLUMNS = [
    "recruiter_name",
    "recruiter_email",
    "company",
    "job_title",
    "status",
    "contact_date",
    "followup_date",
    "notes"
]


def load_outreach_history():
    if FILE.exists():
        return pd.read_csv(FILE)
    return pd.DataFrame(columns=COLUMNS)


def save_outreach_history(data):
    data.to_csv(FILE, index=False)


def add_outreach_record(record):
    data = load_outreach_history()
    data = pd.concat(
        [data, pd.DataFrame([record])],
        ignore_index=True
    )
    save_outreach_history(data)
    return data


def update_outreach_status(index, status):
    data = load_outreach_history()

    if 0 <= index < len(data):
        data.loc[index, "status"] = status
        save_outreach_history(data)

    return data
