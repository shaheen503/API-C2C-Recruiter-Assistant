# API C2C Recruiter Assistant

## Project Overview
API C2C Recruiter Assistant is a Python-based dashboard designed to organize, filter, analyze, and manage job-post data. It also provides resume customization suggestions and recruiter outreach tracking.

## Technologies Used
- Python
- Streamlit
- Pandas
- Scikit-learn
- PyPDF

## Features

1. CSV Upload for job-post data.
2. Keyword Filtering: Java Developer C2C, Bench, Sales, W2, Full-Time, and Hotlist.
3. US-based Job Filtering.
4. Last 24 Hours Job Filtering.
5. Duplicate Job Detection.
6. Job Analytics and Charts.
7. Recruiter Contact Export.
8. Recruiter Email Format Validation.
9. Recruiter Email Draft Generation for manual review.
10. Resume Matching using TF-IDF text similarity.
11. Resume Skill Extraction and Job Skill Comparison.
12. Resume Customization Suggestions and Downloadable Notes.
13. Recruiter Outreach Tracking.
14. Follow-up Date Reminders and Contact Status Management.
15. CSV Export.\n16. Optional authorized REST job API connector with a bearer-token field, date/location filtering, normalization, and CSV export.\n17. Downloadable dark-themed HTML analytics report.\n18. One-recipient Gmail sending after explicit SEND confirmation, with duplicate-recipient history.\n19. Gemini-powered resume customization draft with TXT and DOCX exports.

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

Run:

`python -m streamlit run app.py --server.port 8502`

Open:

`http://localhost:8502`

## Project Workflow

1. Upload authorized job-post data using CSV, or expand **Connect an Authorized Job API** and configure an approved HTTPS provider endpoint.
2. Apply job keywords and location/date filters.
3. Review matching posts and analytics.
4. Check duplicate records and recruiter email formats.
5. Export recruiter contacts and filtered job data.
6. Prepare recruiter email drafts for manual review.
7. Upload a resume PDF and enter a job description.
8. Review resume similarity, matched skills, and missing skills.
9. Optionally generate a Gemini-powered review draft and download TXT or DOCX notes.\n10. Review every AI suggestion and transfer only accurate statements to the original resume.\n11. Add recruiter contacts and manage outreach status and follow-up dates.
10. Add recruiter contacts and manage outreach status and follow-up dates.

## Important Limitations

This is a CSV-based demonstration application using fictional sample data or data supplied by an authorized source.

- It does not automatically log in to LinkedIn.
- It does not scrape LinkedIn posts or extract recruiter details through a live LinkedIn API. The optional REST connector works only with a provider-authorized HTTPS endpoint and the provider's documented JSON response format.
- It does not send bulk emails or send without operator confirmation. The optional Gmail sender sends one reviewed message per explicit SEND action and blocks repeat recipients using a local CSV history.
- Resume similarity is a TF-IDF text similarity measure, not an ATS score or hiring probability.
- Resume suggestions are rule-based and must be reviewed for accuracy.
- Real LinkedIn integration requires approved API access and an authorized data source.

Email drafts and resume suggestions must be reviewed before use.

## Project Status

Working demonstration application with job filtering, analytics, duplicate detection, recruiter contact management, email validation, resume matching, customization suggestions, and outreach tracking.
