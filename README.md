# API C2C Recruiter Assistant

A Python and Streamlit demonstration app for organizing authorized job-post data, filtering opportunities, reviewing recruiter contact details, tailoring resume wording, and tracking outreach.

## Features

1. Upload job-post data from CSV.
2. Filter six target keywords across job title, keyword, and job description fields.
3. Filter US locations, including state names and common state abbreviations.
4. Filter posts from the most recent 24, 48, or 72 hours through the authorized API connector; the dashboard's Last 24 Hours filter uses a rolling 24-hour window.
5. Validate required CSV fields and report invalid or missing posting dates.
6. Detect duplicate posts by URL, with a title/company/location fallback.
7. View keyword and company analytics and download filtered CSV and HTML reports.
8. Review recruiter email syntax and export unique contact records.
9. Prepare a recruiter email draft; optional Gmail sending requires operator credentials and one explicit SEND approval per message.
10. Compare a resume PDF with a job description using TF-IDF similarity and skill matching.
11. Generate evidence-grounded Gemini resume customization suggestions and download TXT/DOCX review drafts.
12. Track recruiter outreach, prevent duplicate contact records, and show overdue or due-today follow-ups.
13. Run automated unit tests through GitHub Actions.

## Technology

- Python
- Streamlit
- Pandas
- scikit-learn
- pypdf
- Requests
- python-docx
- GitHub Actions

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8502
```

Open http://localhost:8502.

## CSV format

The CSV must include these columns:

```text
job_title,company,location,posted_at,keyword,recruiter_name,recruiter_email,post_url
```

An optional `job_description` column improves keyword matching. Use ISO 8601 timestamps with timezone offsets where possible, for example `2026-12-22T11:00:00Z`.

## Authorized job API

Expand **Connect an Authorized Job API** and use only the HTTPS endpoint and bearer token supplied in the documentation of a provider you are authorized to use. The connector expects a JSON list or an object containing a list under `jobs`, `results`, `data`, `posts`, or `items`.

The provider response should include job title, company, location, posting timestamp, post URL, and optionally recruiter name/email and description. Provider-specific response mapping may be needed.

The example placeholder URL in the app is not a real API. Do not guess an endpoint or share API tokens.

## Gemini resume customization

Set `GEMINI_API_KEY` in your local environment or enter the key in the password field in the app. The key is not stored by this app. Resume text and the job description are sent to Google's Gemini API only after the user clicks the generation button. Keep the model name aligned with a model available to your Google AI Studio project.

AI output is a review draft, not a finished replacement resume. Verify all dates, tools, projects, and claims before using them.

## Optional Gmail sending

The one-recipient email sender reads `SMTP_EMAIL` and `SMTP_APP_PASSWORD` from local environment variables. Use a Gmail App Password, not your normal account password. Review the recipient, subject, and body, then type `SEND` to approve one message. A local CSV history blocks repeat recipients.

Do not commit credentials or send unsolicited/bulk messages. Email format validation does not verify ownership or deliverability.

## Run tests

```powershell
python -m compileall -q .
python -m unittest discover -s tests -v
```

## Important limitations

- This project does not automatically log in to LinkedIn, scrape LinkedIn posts, reuse browser cookies, or bypass access controls.
- Live job data requires a real provider-authorized API or a CSV file supplied by an authorized source.
- Recruiter contacts are taken from the supplied data; the app does not independently verify a person's identity or email ownership.
- The sample CSV contains fictional demonstration records and must not be used for real outreach.
- Gmail delivery is optional and requires local operator configuration and explicit one-message approval.
- TF-IDF similarity is a text similarity measure, not an ATS score or hiring probability.
- Gemini suggestions must be checked against the candidate's actual experience.
- The app stores outreach history locally in CSV files; it is not a multi-user production database.

## Project status

Working demonstration with local CSV workflows, filtering, analytics, resume customization, outreach tracking, and optional authorized integrations. A real provider API, live email delivery, and final assessment video/Drive submission must be configured and tested separately.
