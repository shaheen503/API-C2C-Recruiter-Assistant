
import streamlit as st
import pandas as pd

from job_data import (
    filter_jobs,
    find_duplicate_rows,
    validate_email_addresses,
    validate_job_frame,
)

st.set_page_config(
    page_title="API C2C Recruiter Assistant",
    page_icon="💼",
    layout="wide",
)

st.title("💼 API C2C Recruiter Assistant")
st.caption(
    "Authorized job data | Keyword and date filters | "
    "Recruiter review | Resume AI | Outreach tracking"
)
st.info(
    "Sample records are fictional demo data. Use a real authorized CSV "
    "or provider API before treating results as live opportunities."
)

required_columns = [
    "job_title",
    "company",
    "location",
    "posted_at",
    "keyword",
    "recruiter_name",
    "recruiter_email",
    "post_url",
]

# Load default job data
try:
    df = pd.read_csv("sample_jobs.csv")
except FileNotFoundError:
    df = pd.DataFrame(columns=required_columns)

st.divider()
st.subheader("📤 Upload Job Posts CSV")

uploaded_file = st.file_uploader(
    "Upload your job data CSV",
    type=["csv"],
)

if uploaded_file is not None:
    try:
        uploaded_df = pd.read_csv(uploaded_file)

        missing = [
            col for col in required_columns
            if col not in uploaded_df.columns
        ]

        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            df = uploaded_df.copy()
            st.success(
                f"Uploaded {len(df)} job records successfully!"
            )

    except Exception as e:
        st.error(f"Unable to read CSV: {e}")

# Authorized job API integration
from authorized_job_api import (
    fetch_authorized_jobs,
    KEYWORDS as API_KEYWORDS,
)

with st.expander(
    "🔌 Connect an Authorized Job API",
    expanded=False,
):
    st.caption(
        "Use only a job-data API that you are authorized to access. "
        "This connector does not log in to or scrape LinkedIn."
    )

    api_endpoint = st.text_input(
        "HTTPS API endpoint from your provider documentation",
        placeholder="Paste your real approved provider endpoint here",
        help="The placeholder is not a working API. Do not enter a guessed URL.",
        key="authorized_api_endpoint",
    )

    api_token = st.text_input(
        "API bearer token (not saved)",
        type="password",
        key="authorized_api_token",
    )

    api_hours = st.selectbox(
        "Posted within",
        [24, 48, 72],
        index=0,
        key="authorized_api_hours",
    )

    api_limit = st.slider(
        "Maximum records",
        min_value=10,
        max_value=200,
        value=100,
        step=10,
        key="authorized_api_limit",
    )

    if st.button(
        "Fetch jobs from authorized API",
        type="primary",
    ):
        if not api_endpoint.strip():
            st.warning(
                "Enter your approved provider's HTTPS endpoint."
            )

        elif "your-approved-provider.com" in api_endpoint:
            st.warning(
                "Replace the example placeholder with the real "
                "endpoint supplied by your authorized provider."
            )

        else:
            try:
                with st.spinner(
                    "Fetching authorized job data..."
                ):
                    api_df = fetch_authorized_jobs(
                        api_endpoint.strip(),
                        api_token,
                        API_KEYWORDS,
                        "United States",
                        api_hours,
                        api_limit,
                    )

                st.session_state["authorized_api_jobs"] = api_df

                st.success(
                    f"Fetched {len(api_df)} eligible job posts."
                )

            except Exception as exc:
                st.error(f"API request failed: {exc}")

if "authorized_api_jobs" in st.session_state:
    st.info(
        "Authorized API results are available below "
        "as a selectable data source."
    )

    use_api = st.checkbox(
        "Use authorized API results for dashboard filters",
        value=True,
    )

    if use_api:
        df = st.session_state["authorized_api_jobs"].copy()

        st.caption(
            f"Active data source: authorized API ({len(df)} records)"
        )

        st.download_button(
            "Download authorized API results",
            df.to_csv(index=False).encode("utf-8"),
            "authorized_api_jobs.csv",
            "text/csv",
        )

# Sidebar filters
st.sidebar.header("Job Filters")

keywords = [
    "Java Developer C2C",
    "Bench",
    "Sales",
    "W2",
    "Full-Time",
    "Hotlist",
]

selected = st.sidebar.multiselect(
    "Select keywords",
    keywords,
    default=keywords,
)

us_only = st.sidebar.checkbox(
    "US-based jobs only",
    value=True,
)

last_24 = st.sidebar.checkbox(
    "Last 24 hours only",
    value=True,
)

# Main dashboard
if not df.empty:

    df, data_issues = validate_job_frame(df)

    for issue in data_issues:
        st.warning(issue)

    if df.empty:
        st.error(
            "The uploaded job file has no usable records or is "
            "missing required columns. Please check the CSV template."
        )
        st.stop()

    duplicate_jobs, duplicate_count = find_duplicate_rows(df)

    filtered = filter_jobs(
        df,
        keywords=selected,
        us_only=us_only,
        last_24_hours=last_24,
    )

    # Dashboard metrics
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Job Posts", len(df))
    c2.metric("Matching Jobs", len(filtered))

    valid_contacts = validate_email_addresses(
        filtered["recruiter_email"]
    )

    c3.metric(
        "Recruiter Contacts",
        int(valid_contacts.sum()),
    )

    c4.metric(
        "Duplicate Posts",
        duplicate_count,
    )

    # Analytics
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
            keyword_chart = (
                keyword_counts
                .rename_axis("Keyword")
                .reset_index(name="Job Posts")
                .set_index("Keyword")
            )

            st.bar_chart(
                keyword_chart,
                y="Job Posts",
            )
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
            company_chart = (
                company_counts
                .rename_axis("Company")
                .reset_index(name="Job Posts")
                .set_index("Company")
            )

            st.bar_chart(
                company_chart,
                y="Job Posts",
            )
        else:
            st.info("No company data available.")

    # Analytics report
    from analytics_report import build_analytics_html

    st.download_button(
        "📊 Download Dark HTML Analytics Report",
        build_analytics_html(filtered),
        "analytics_report.html",
        "text/html",
    )

    # Filtered jobs
    st.subheader("📋 Filtered Job Posts")

    if not filtered.empty:

        display_jobs = filtered.drop(
            columns=["_duplicate_key"],
            errors="ignore",
        )

        st.dataframe(
            display_jobs,
            use_container_width=True,
        )

        st.download_button(
            "📥 Download Filtered Jobs CSV",
            display_jobs.to_csv(index=False).encode("utf-8"),
            "filtered_jobs.csv",
            "text/csv",
        )

        # Recruiter contacts
        st.subheader("📇 Recruiter Contacts Export")

        st.caption(
            "Email syntax checks do not confirm that an address "
            "belongs to the named recruiter or can receive mail."
        )

        contacts = filtered.copy()

        contacts["recruiter_email"] = (
            contacts["recruiter_email"]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        contacts = contacts[
            contacts["recruiter_email"].ne("")
        ]

        contacts = contacts.drop_duplicates(
            subset=["recruiter_email"]
        )

        contacts["email_valid"] = validate_email_addresses(
            contacts["recruiter_email"]
        )

        valid_count = int(
            contacts["email_valid"].sum()
        )

        invalid_count = int(
            (~contacts["email_valid"]).sum()
        )

        st.subheader("📧 Email Validation")

        email_col1, email_col2 = st.columns(2)

        email_col1.metric(
            "Valid Email Formats",
            valid_count,
        )

        email_col2.metric(
            "Invalid Email Formats",
            invalid_count,
        )

        if invalid_count > 0:
            st.warning(
                "Some recruiter email addresses have an invalid format."
            )

            st.dataframe(
                contacts.loc[
                    ~contacts["email_valid"],
                    [
                        "recruiter_name",
                        "recruiter_email",
                        "company",
                    ],
                ],
                use_container_width=True,
            )

        else:
            st.success(
                "All listed email addresses pass basic syntax validation. "
                "Ownership and deliverability are not verified."
            )

        contact_columns = [
            "recruiter_name",
            "recruiter_email",
            "company",
            "job_title",
            "location",
            "post_url",
        ]

        contacts = contacts[contact_columns]

        st.metric(
            "Unique Recruiter Emails",
            len(contacts),
        )

        st.download_button(
            "📥 Download Recruiter Contacts CSV",
            contacts.to_csv(index=False).encode("utf-8"),
            "recruiter_contacts.csv",
            "text/csv",
        )

    else:
        st.info("No matching jobs found.")

    # Duplicate detection
    st.divider()
    st.subheader("🔍 Duplicate Job Posts")

    if duplicate_count > 0:
        st.warning(
            f"Found {duplicate_count} duplicate job records."
        )

        st.dataframe(
            duplicate_jobs,
            use_container_width=True,
        )

    else:
        st.success("No duplicate job posts found!")

    # Recruiter email draft
    st.divider()
    st.subheader("✉️ Recruiter Email Draft")

    if not filtered.empty:

        selected_index = st.selectbox(
            "Choose a job",
            filtered.index,
            format_func=lambda i: (
                f"{filtered.loc[i, 'job_title']} - "
                f"{filtered.loc[i, 'company']}"
            ),
            key="selected_email_job",
        )

        job = filtered.loc[selected_index]

        recruiter_name = (
            str(job["recruiter_name"]).strip()
            if pd.notna(job["recruiter_name"])
            and str(job["recruiter_name"]).strip()
            else "Recruiter"
        )

        company_name = str(job["company"]).strip()
        job_title = str(job["job_title"]).strip()

        recruiter_email = (
            str(job["recruiter_email"]).strip()
            if pd.notna(job["recruiter_email"])
            else ""
        )

        subject = f"Inquiry regarding {job_title}"

        message = f"""Hi {recruiter_name},

I came across your job post for {job_title} at {company_name}.
I would like to know more about this opportunity.

Could you please share the job details and application process?

Thank you,
Your Name
"""

        from gmail_sender import send_single_email

        # Different widget keys for each selected job.
        # This prevents the previous job's draft from being reused.
        draft_key = str(selected_index)

        recipient = st.text_input(
            "Recruiter Email",
            value=recruiter_email,
            key=f"draft_recipient_{draft_key}",
        )

        email_subject = st.text_input(
            "Email Subject",
            value=subject,
            key=f"draft_subject_{draft_key}",
        )

        email_body = st.text_area(
            "Email Message",
            value=message,
            height=220,
            key=f"draft_message_{draft_key}",
        )

        approval = st.text_input(
            "Type SEND to approve this one email",
            key=f"email_send_approval_{draft_key}",
        )

        if st.button(
            "Send this reviewed email",
            type="primary",
            key=f"send_reviewed_email_{draft_key}",
        ):

            if approval.strip() != "SEND":
                st.warning(
                    "Type SEND exactly after reviewing the recipient and message."
                )

            elif not recipient.strip():
                st.warning(
                    "Please enter a recruiter email address."
                )

            else:
                try:
                    message_id = send_single_email(
                        recipient.strip(),
                        email_subject,
                        email_body,
                    )

                    st.success(
                        "Email sent and recorded in email_sent_history.csv."
                    )

                    if message_id:
                        st.caption(
                            f"Message ID: {message_id}"
                        )

                except Exception as exc:
                    st.error(
                        f"Email was not sent: {exc}"
                    )

        st.caption(
            "One recipient per explicit approval. The app blocks "
            "duplicate addresses in its send history; verify the "
            "contact and message before sending."
        )

    else:
        st.info(
            "No matching jobs available for an email draft."
        )

else:
    st.warning(
        "No job data found. Upload a valid CSV or add sample_jobs.csv."
    )

# Application notice
st.divider()

st.caption(
    "Demo application using sample or authorized job-post data. "
    "No LinkedIn scraping or bulk email sending. Email delivery "
    "requires explicit one-at-a-time approval and operator Gmail credentials."
)

# Resume matching and AI customization
from resume_ui import render_resume_matcher

render_resume_matcher()

# Recruiter outreach management
from outreach_ui import render_outreach_manager

render_outreach_manager()