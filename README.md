# API C2C Recruiter Assistant

## Project Overview
API C2C Recruiter Assistant is a Python-based dashboard designed to organize, filter, analyze, and manage job-post data. It helps users identify relevant job opportunities, review recruiter contact information, validate email formats, and prepare recruiter email drafts.

## Technologies Used
- Python
- Streamlit
- Pandas

## Features

1. **CSV Upload** – Upload job-post data using a CSV file.
2. **Keyword Filtering** – Filter posts by Java Developer C2C, Bench, Sales, W2, Full-Time, and Hotlist.
3. **US Job Filtering** – Focus on job posts located in the United States.
4. **Last 24 Hours Filter** – Identify recently posted opportunities.
5. **Duplicate Detection** – Detect duplicate job posts using post URLs or job details.
6. **Job Analytics** – Visualize keyword-wise and company-wise job distribution.
7. **Recruiter Contacts Export** – Export unique recruiter contact details to CSV.
8. **Email Validation** – Check recruiter email address formats and identify invalid entries.
9. **Email Draft Generation** – Prepare recruiter-specific email drafts for manual review.
10. **CSV Download** – Download filtered job-post data.

## Required CSV Columns

- job_title
- company
- location
- posted_at
- keyword
- recruiter_name
- recruiter_email
- post_url

## Installation

1. Clone or download the project.
2. Open the project directory in PowerShell.
3. Create a virtual environment:

   `python -m venv .venv`

4. Activate the virtual environment:

   `.\.venv\Scripts\Activate.ps1`

5. Install dependencies:

   `python -m pip install -r requirements.txt`

## Run Application

Run the following command:

`python -m streamlit run app.py`

Open the following URL in your browser:

`http://localhost:8501`

## Project Workflow

1. Upload a CSV file containing job-post information.
2. Select the required keywords and filters.
3. Review matching job posts and analytics.
4. Check duplicate records.
5. Review and validate recruiter email addresses.
6. Export recruiter contacts or filtered job data.
7. Prepare email drafts for manual review.

## Important Limitations

This is a CSV-based demonstration application using fictional sample data or data supplied by an authorized source.

- It does not automatically log in to LinkedIn.
- It does not scrape LinkedIn posts or extract recruiter details through a live LinkedIn API.
- It does not automatically send emails.
- Real LinkedIn integration requires approved API access and an authorized data source.

Email drafts are provided for manual review and sending.

## Project Status

Working CSV-based demonstration application with job filtering, analytics, duplicate detection, recruiter contact export, email validation, and email draft preparation.
