"""Save jobs and the recruiter details supplied by the dataset or API."""
import re
import database as db

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")

def valid_email(value):
    return bool(EMAIL_RE.match(str(value).strip()))

def save_results(df):
    for r in df.to_dict("records"):
        db.run("INSERT OR IGNORE INTO jobs(job_title,company,location,country,posted_date,"
               "job_url,keywords) VALUES(?,?,?,?,?,?,?)",
               [r[c] for c in ("job_title", "company", "location", "country",
                               "posted_date", "job_url", "keywords")])
        if valid_email(r["recruiter_email"]):
            db.run("INSERT OR IGNORE INTO recruiters VALUES(?,?,?)",
                   (r["recruiter_email"].strip().lower(), r["recruiter_name"], r["company"]))

def contacts():
    """One row per job + recruiter, matched on company."""
    return db.query("SELECT r.name recruiter_name, r.email recruiter_email, j.company,"
                    " j.job_title, j.job_url, j.location, j.posted_date"
                    " FROM recruiters r JOIN jobs j ON j.company = r.company")
