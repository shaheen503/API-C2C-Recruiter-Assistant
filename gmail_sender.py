"""Send one explicitly reviewed recruiter email per operator action.

Credentials are read from environment variables and are never stored in source.
No bulk sending, scraping, or automated recipient discovery is performed.
"""
from __future__ import annotations

import os
import re
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

import pandas as pd

HISTORY_FILE = Path("email_sent_history.csv")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
HISTORY_COLUMNS = ["recipient", "subject", "sent_at", "message_id"]


def send_single_email(recipient: str, subject: str, body: str) -> str:
    """Send a single reviewed message through the operator's Gmail account."""
    sender = os.getenv("SMTP_EMAIL", "").strip()
    password = os.getenv("SMTP_APP_PASSWORD", "").strip()
    recipient = recipient.strip()

    if not sender or not password:
        raise RuntimeError(
            "Gmail is not configured. Set SMTP_EMAIL and SMTP_APP_PASSWORD "
            "environment variables using a Gmail App Password."
        )
    if not EMAIL_RE.fullmatch(recipient):
        raise ValueError("Enter a valid recipient email address.")
    if not subject.strip() or not body.strip():
        raise ValueError("Subject and message body cannot be empty.")

    history = (
        pd.read_csv(HISTORY_FILE)
        if HISTORY_FILE.exists()
        else pd.DataFrame(columns=HISTORY_COLUMNS)
    )
    if not history.empty and (
        history["recipient"].fillna("").str.casefold() == recipient.casefold()
    ).any():
        raise ValueError(
            "This address is already in the send history. Check the history "
            "before contacting the same recipient again."
        )

    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject.strip()
    msg.set_content(body.strip())

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=25) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender, password)
        server.send_message(msg)

    message_id = msg["Message-ID"] or ""
    record = pd.DataFrame([{
        "recipient": recipient,
        "subject": subject.strip(),
        "sent_at": datetime.now(timezone.utc).isoformat(),
        "message_id": message_id,
    }])
    pd.concat([history, record], ignore_index=True).to_csv(
        HISTORY_FILE, index=False
    )
    return message_id
