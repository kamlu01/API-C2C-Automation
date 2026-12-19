"""Send ONE approved email at a time, with duplicate and daily-limit protection."""
import smtplib
import ssl
from email.message import EmailMessage
from string import Template
import config
import database as db
from recruiter_extraction import valid_email

def render(template, contact):
    """First line is the subject; the rest is the body. $name style placeholders."""
    subject, _, body = Template(template).safe_substitute(contact).partition("\n")
    return subject.removeprefix("Subject:").strip(), body.strip()

def used_today():
    return int(db.query("SELECT COUNT(*) n FROM emails WHERE status IN ('Sent','Simulated')"
                        " AND date(created_at)=date('now')").n[0])

def send_email(to, job_url, subject, body, approved=False):
    """Returns (status, message). Without SMTP settings it only simulates."""
    if not approved:
        return "Blocked", "Tick the approval box first."
    if not valid_email(to) or not subject.strip() or not body.strip():
        return "Blocked", "A valid address, subject and message are required."
    live = bool(config.SMTP_HOST and config.SMTP_USER and config.SMTP_PASSWORD)
    old = db.query("SELECT status FROM emails WHERE recruiter_email=? AND job_url=?", (to, job_url))
    # A failed email can be retried; a simulated one can be sent for real later
    if len(old) and (old.status[0] == "Sent" or (old.status[0] == "Simulated" and not live)):
        return "Blocked", "Already emailed about this job."
    if used_today() >= config.DAILY_LIMIT:
        return "Blocked", "Daily sending limit reached."

    status, error = "Simulated", ""
    if live:
        try:
            msg = EmailMessage()
            msg["From"], msg["To"], msg["Subject"] = config.SMTP_USER, to, subject
            msg.set_content(body)
            with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=20) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
                server.send_message(msg)
            status = "Sent"  # accepted by the server; not proof of inbox delivery
        except (smtplib.SMTPException, OSError, ValueError) as exc:
            status, error = "Failed", str(exc)
    db.run("INSERT OR REPLACE INTO emails(recruiter_email,job_url,subject,status,error)"
           " VALUES(?,?,?,?,?)", (to, job_url, subject, status, error))
    return status, error or f"Email {status.lower()}."
