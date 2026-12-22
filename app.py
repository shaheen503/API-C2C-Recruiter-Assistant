import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="API C2C Recruiter Assistant",
    page_icon="💼",
    layout="wide"
)

st.title("💼 API C2C Recruiter Assistant")
st.caption("Job Search | Keyword Filtering | Recruiter Details | Email Drafts")

required_columns = [
    "job_title", "company", "location", "posted_at",
    "keyword", "recruiter_name", "recruiter_email", "post_url"
]

try:
    df = pd.read_csv("sample_jobs.csv")
except FileNotFoundError:
    df = pd.DataFrame(columns=required_columns)

st.divider()
st.subheader("📤 Upload Job Posts CSV")

uploaded_file = st.file_uploader(
    "Upload your job data CSV",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        uploaded_df = pd.read_csv(uploaded_file)
        missing = [col for col in required_columns if col not in uploaded_df.columns]

        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            df = uploaded_df[required_columns].copy()
            st.success(f"Uploaded {len(df)} job records successfully!")

    except Exception as e:
        st.error(f"Unable to read CSV: {e}")


# Optional live data integration through a provider-authorized REST API.
from authorized_job_api import fetch_authorized_jobs, KEYWORDS as API_KEYWORDS

with st.expander("🔌 Connect an Authorized Job API", expanded=False):
    st.caption(
        "Use only a job-data API that you are authorized to access. "
        "This connector does not log in to or scrape LinkedIn."
    )
    api_endpoint = st.text_input(
        "HTTPS API endpoint",
        placeholder="https://api.your-approved-provider.com/jobs",
        key="authorized_api_endpoint",
    )
    api_token = st.text_input(
        "API bearer token (not saved)", type="password",
        key="authorized_api_token",
    )
    api_hours = st.selectbox(
        "Posted within", [24, 48, 72], index=0, key="authorized_api_hours"
    )
    api_limit = st.slider(
        "Maximum records", min_value=10, max_value=200,
        value=100, step=10, key="authorized_api_limit"
    )
    if st.button("Fetch jobs from authorized API", type="primary"):
        if not api_endpoint.strip():
            st.warning("Enter your approved provider's HTTPS endpoint.")
        else:
            try:
                with st.spinner("Fetching authorized job data..."):
                    api_df = fetch_authorized_jobs(
                        api_endpoint.strip(), api_token, API_KEYWORDS,
                        "United States", api_hours, api_limit,
                    )
                st.session_state["authorized_api_jobs"] = api_df
                st.success(f"Fetched {len(api_df)} eligible job posts.")
            except Exception as exc:
                st.error(f"API request failed: {exc}")

if "authorized_api_jobs" in st.session_state:
    st.info("Authorized API results are available below as a selectable data source.")
    use_api = st.checkbox("Use authorized API results for dashboard filters", value=True)
    if use_api:
        df = st.session_state["authorized_api_jobs"].copy()
        st.caption(f"Active data source: authorized API ({len(df)} records)")
        st.download_button(
            "Download authorized API results",
            df.to_csv(index=False).encode("utf-8"),
            "authorized_api_jobs.csv",
            "text/csv",
        )

st.sidebar.header("Job Filters")

keywords = [
    "Java Developer C2C",
    "Bench",
    "Sales",
    "W2",
    "Full-Time",
    "Hotlist"
]

selected = st.sidebar.multiselect(
    "Select keywords", keywords, default=keywords
)

us_only = st.sidebar.checkbox("US-based jobs only", value=True)
last_24 = st.sidebar.checkbox("Last 24 hours only", value=True)

if not df.empty:

    df["posted_at"] = pd.to_datetime(
        df["posted_at"], errors="coerce", utc=True
    )

    # Duplicate detection
    urls = df["post_url"].fillna("").astype(str).str.strip().str.lower()

    fallback_keys = (
        df["job_title"].fillna("").astype(str).str.strip().str.lower() + "|" +
        df["company"].fillna("").astype(str).str.strip().str.lower() + "|" +
        df["location"].fillna("").astype(str).str.strip().str.lower()
    )

    df["_duplicate_key"] = urls.where(urls.ne(""), fallback_keys)

    duplicate_mask = df.duplicated(
        subset="_duplicate_key", keep="first"
    )

    duplicate_count = int(duplicate_mask.sum())
    duplicate_jobs = df[duplicate_mask].copy()

    filtered = df.copy()

    if selected:
        filtered = filtered[filtered["keyword"].isin(selected)]

    if us_only:
        filtered = filtered[
            filtered["location"].str.contains(
                r"USA|United States|United States of America",
                case=False, na=False
            )
        ]

    if last_24:
        cutoff = pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=24)
        filtered = filtered[filtered["posted_at"] >= cutoff]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Job Posts", len(df))
    c2.metric("Matching Jobs", len(filtered))

    valid_contacts = (
        filtered["recruiter_email"].fillna("").astype(str).str.strip().ne("").sum()
    )

    c3.metric("Recruiter Contacts", int(valid_contacts))
    c4.metric("Duplicate Posts", duplicate_count)

    st.subheader("📊 Job Analytics")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.caption("Keyword-wise Job Distribution")
        keyword_counts = (
            filtered["keyword"]
            .fillna("Unknown")
            .astype(str)
            .value_counts()
        )
        if not keyword_counts.empty:
            keyword_chart = keyword_counts.rename_axis("Keyword").reset_index(name="Job Posts").set_index("Keyword")
            st.bar_chart(keyword_chart, y="Job Posts")
        else:
            st.info("No keyword data available.")

    with chart_col2:
        st.caption("Company-wise Job Distribution")
        company_counts = (
            filtered["company"]
            .fillna("Unknown")
            .astype(str)
            .value_counts()
            .head(10)
        )
        if not company_counts.empty:
            company_chart = company_counts.rename_axis("Company").reset_index(name="Job Posts").set_index("Company")
            st.bar_chart(company_chart, y="Job Posts")
        else:
            st.info("No company data available.")

    from analytics_report import build_analytics_html

    st.download_button(
        "📊 Download Dark HTML Analytics Report",
        build_analytics_html(filtered.drop(columns=["_duplicate_key"])),
        "analytics_report.html",
        "text/html",
    )

    st.subheader("📋 Filtered Job Posts")

    if not filtered.empty:
        st.dataframe(
            filtered.drop(columns=["_duplicate_key"]),
            use_container_width=True
        )

        st.download_button(
            "📥 Download Filtered Jobs CSV",
            filtered.drop(columns=["_duplicate_key"]).to_csv(index=False).encode("utf-8"),
            "filtered_jobs.csv",
            "text/csv"
        )

        st.subheader("📇 Recruiter Contacts Export")

        contacts = filtered.copy()
        contacts["recruiter_email"] = contacts["recruiter_email"].fillna("").astype(str).str.strip()
        contacts = contacts[contacts["recruiter_email"].ne("")]
        contacts = contacts.drop_duplicates(subset=["recruiter_email"])

        # Email format validation
        email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        contacts["email_valid"] = contacts["recruiter_email"].str.match(
            email_pattern, na=False
        )

        valid_count = int(contacts["email_valid"].sum())
        invalid_count = int((~contacts["email_valid"]).sum())

        st.subheader("📧 Email Validation")
        email_col1, email_col2 = st.columns(2)
        email_col1.metric("Valid Email Formats", valid_count)
        email_col2.metric("Invalid Email Formats", invalid_count)

        if invalid_count > 0:
            st.warning("Some recruiter email addresses have an invalid format.")
            st.dataframe(
                contacts.loc[~contacts["email_valid"], [
                    "recruiter_name", "recruiter_email", "company"
                ]],
                use_container_width=True
            )
        else:
            st.success("All recruiter email formats look valid!")

        contact_columns = [
            "recruiter_name", "recruiter_email",
            "company", "job_title", "location", "post_url"
        ]

        contacts = contacts[contact_columns]

        st.metric("Unique Recruiter Emails", len(contacts))

        st.download_button(
            "📥 Download Recruiter Contacts CSV",
            contacts.to_csv(index=False).encode("utf-8"),
            "recruiter_contacts.csv",
            "text/csv"
        )

    else:
        st.info("No matching jobs found.")

    st.divider()
    st.subheader("🔍 Duplicate Job Posts")

    if duplicate_count > 0:
        st.warning(f"Found {duplicate_count} duplicate job records.")
        st.dataframe(
            duplicate_jobs.drop(columns=["_duplicate_key"]),
            use_container_width=True
        )
    else:
        st.success("No duplicate job posts found!")

    st.divider()
    st.subheader("✉️ Recruiter Email Draft")

    if not filtered.empty:
        selected_index = st.selectbox(
            "Choose a job",
            filtered.index,
            format_func=lambda i: (
                f"{filtered.loc[i, 'job_title']} - {filtered.loc[i, 'company']}"
            )
        )

        job = filtered.loc[selected_index]

        recruiter_name = (
            job["recruiter_name"]
            if pd.notna(job["recruiter_name"])
            else "Recruiter"
        )

        subject = f"Inquiry regarding {job['job_title']}"

        message = f"""Hi {recruiter_name},

I came across your job post for {job['job_title']} at {job['company']}.
I would like to know more about this opportunity.

Could you please share the job details and application process?

Thank you,
Your Name
"""

        from gmail_sender import send_single_email

        recipient = st.text_input(
            "Recruiter Email",
            value=str(job["recruiter_email"])
            if pd.notna(job["recruiter_email"]) else "",
            key="draft_recipient",
        )
        email_subject = st.text_input(
            "Email Subject", value=subject, key="draft_subject"
        )
        email_body = st.text_area(
            "Email Message", value=message, height=220,
            key="draft_message",
        )
        approval = st.text_input(
            'Type SEND to approve this one email',
            key="email_send_approval",
        )
        if st.button("Send this reviewed email", type="primary"):
            if approval.strip() != "SEND":
                st.warning('Type SEND exactly after reviewing the recipient and message.')
            else:
                try:
                    message_id = send_single_email(
                        recipient, email_subject, email_body
                    )
                    st.success("Email sent and recorded in email_sent_history.csv.")
                    if message_id:
                        st.caption(f"Message ID: {message_id}")
                except Exception as exc:
                    st.error(f"Email was not sent: {exc}")

        st.caption(
            "One recipient per explicit approval. The app blocks duplicate addresses "
            "in its send history; verify the contact and message before sending."
        )

else:
    st.warning("No job data found. Upload a valid CSV or add sample_jobs.csv.")

st.divider()
st.caption(
    "Demo application using sample or authorized job-post data. "
    "No LinkedIn scraping or bulk email sending. Email delivery requires explicit one-at-a-time approval and operator Gmail credentials."
)






from resume_ui import render_resume_matcher

render_resume_matcher()

from outreach_ui import render_outreach_manager

render_outreach_manager()
