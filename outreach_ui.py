import streamlit as st
import pandas as pd
from datetime import date, timedelta
from outreach_manager import (
    load_outreach_history,
    add_outreach_record,
    update_outreach_status
)


def render_outreach_manager():
    st.divider()
    st.header("📨 Recruiter Outreach Management")
    st.caption("Manage recruiter contacts and track follow-ups.")

    with st.form("add_outreach_form"):
        st.subheader("Add Recruiter Contact")

        name = st.text_input("Recruiter Name")
        email = st.text_input("Recruiter Email")
        company = st.text_input("Company")
        job_title = st.text_input("Job Title")

        col1, col2 = st.columns(2)

        with col1:
            contact_date = st.date_input(
                "Contact Date", value=date.today()
            )

        with col2:
            followup_date = st.date_input(
                "Follow-up Date",
                value=date.today() + timedelta(days=3)
            )

        notes = st.text_area("Notes")

        submitted = st.form_submit_button(
            "Save Recruiter Contact",
            type="primary"
        )

        if submitted:
            if not name.strip() or not email.strip():
                st.warning("Recruiter name and email are required.")
            elif "@" not in email or "." not in email.split("@")[-1]:
                st.warning("Please enter a valid email address.")
            elif followup_date < contact_date:
                st.warning("Follow-up date cannot be before contact date.")
            else:
                record = {
                    "recruiter_name": name.strip(),
                    "recruiter_email": email.strip(),
                    "company": company.strip(),
                    "job_title": job_title.strip(),
                    "status": "Pending",
                    "contact_date": str(contact_date),
                    "followup_date": str(followup_date),
                    "notes": notes.strip()
                }

                try:
                    add_outreach_record(record)
                    st.success("Recruiter contact saved successfully!")
                    st.rerun()
                except ValueError as error:
                    st.warning(str(error))

    st.divider()
    st.subheader("Outreach History")

    data = load_outreach_history()

    if data.empty:
        st.info("No outreach records yet. Add your first recruiter contact above.")
        return

    total = len(data)
    pending = int((data["status"] == "Pending").sum())
    contacted = int((data["status"] == "Contacted").sum())
    replied = int((data["status"] == "Replied").sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Contacts", total)
    c2.metric("Pending", pending)
    c3.metric("Contacted", contacted)
    c4.metric("Replied", replied)

    data["followup_date"] = pd.to_datetime(
        data["followup_date"], errors="coerce"
    )

    today = pd.Timestamp(date.today())

    overdue = data[
        (data["followup_date"] <= today) &
        (data["status"].isin(["Pending", "Contacted"]))
    ]

    st.subheader("Follow-up Reminders")

    if overdue.empty:
        st.success("No overdue follow-ups.")
    else:
        overdue_count = int((overdue["followup_date"] < today).sum())
        due_today_count = int((overdue["followup_date"] == today).sum())
        st.warning(
            f"{overdue_count} overdue and {due_today_count} due today "
            f"({len(overdue)} open follow-up(s))."
        )
        st.dataframe(overdue, use_container_width=True)

    st.subheader("Update Outreach Status")

    labels = [
        f"{i}: {row['recruiter_name']} - {row['company']}"
        for i, row in data.iterrows()
    ]

    selected_label = st.selectbox(
        "Select Recruiter",
        labels,
        key="outreach_selected"
    )

    selected_index = int(selected_label.split(":")[0])
    current_status = str(data.loc[selected_index, "status"])

    statuses = [
        "Pending", "Contacted", "Replied",
        "No Response", "Closed"
    ]

    new_status = st.selectbox(
        "New Status",
        statuses,
        index=statuses.index(current_status)
        if current_status in statuses else 0
    )

    if st.button("Update Status"):
        update_outreach_status(selected_index, new_status)
        st.success("Outreach status updated!")
        st.rerun()

    st.subheader("All Outreach Records")

    display_data = data.copy()
    display_data["followup_date"] = (
        display_data["followup_date"].dt.strftime("%Y-%m-%d")
    )

    st.dataframe(display_data, use_container_width=True)

    st.download_button(
        "Download Outreach History CSV",
        data.to_csv(index=False).encode("utf-8"),
        "outreach_history.csv",
        "text/csv"
    )
