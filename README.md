# API C2C Automation System
### Job Search & Recruiter Email Automation

## Overview
A Python dashboard that helps a staffing team search job posts, filter them, organize recruiter contacts and send reviewed emails, using authorized APIs or sample data. It does not log in to or scrape LinkedIn.

## Features
- Search: Java Developer C2C, Bench, Sales, W2, Full-Time, Hotlist, or your own keyword
- Filters: last 24 hours, United States, keyword, duplicate removal
- Recruiter list with CSV export
- Email template, preview, manual approval, status tracking, daily limit
- Dashboard and reports

## Technology
Python, Streamlit, Pandas, Requests, SQLite, SMTP

## Structure
    app.py                   dashboard and pages
    job_search.py            sample CSV and API loading
    data_filter.py           filters and duplicate removal
    recruiter_extraction.py  saves jobs and recruiters
    email_sender.py          preview and safe sending
    database.py              SQLite tables
    config.py                settings from .env
    data/sample_jobs.csv     SAMPLE DATA (fictional)
    templates/email_template.txt

## Run in VS Code
Needs Python 3.10+. Open the folder (File > Open Folder), then open Terminal > New Terminal.

    python -m venv venv
    venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    streamlit run app.py

The app opens at http://localhost:8501. No credentials are needed.

## Credentials (optional)
Copy `.env.example` to `.env` and restart the app after editing.

- Job API: set `JOB_API_URL` and `JOB_API_KEY`. The code sends `q` and `location` with a Bearer token and expects a JSON list whose fields match the CSV column names (with `posted_date` instead of `hours_ago`, and `country`). Change `fetch_api()` to suit your provider.
- Email: set `SMTP_HOST`, `SMTP_PORT` (587, STARTTLS), `SMTP_USER`, `SMTP_PASSWORD`. For Gmail this is an App Password. **Once these are set, emails are really sent.**

## Sample input and output
Input: keyword `Java Developer C2C`, location United States, last 24 hours.
Output: 3 jobs (Northstar Tech, BlueOak Systems, Maple Softworks). The duplicate and the Canada post are removed.

## Testing
1. Run the search above and check for 3 jobs.
2. Search `W2` with the 24-hour box off; the older Lakeview Corp job appears.
3. In Email Management, approve and send one email. Its status is `Simulated` and it leaves the pending list.
4. Check the history on the Reports page.
5. To reset, stop the app and delete `c2c.db`.

## Security
Secrets stay in `.env`, which Git ignores. Emails go one at a time after approval. Follow anti-spam law and honor opt-outs.

## Future Enhancements
More job APIs, recruiter analytics, Excel export, user login, opt-out list.

## Author
MCA Student | Python Developer

## License
For educational and internship demonstration purposes.
