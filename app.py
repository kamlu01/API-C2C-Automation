"""Streamlit dashboard. Run with: streamlit run app.py"""
import requests
import streamlit as st
import config
import database as db
import email_sender as mail
from data_filter import filter_jobs
from job_search import load_sample, fetch_api
from recruiter_extraction import save_results, contacts

st.set_page_config(page_title="API C2C Automation", page_icon="💼", layout="wide")
db.init_db()
if db.query("SELECT COUNT(*) n FROM jobs").n[0] == 0:  # first run: load sample data
    save_results(filter_jobs(load_sample(), us_only=False, last_24h=False))

page = st.sidebar.radio("Go to", ["Dashboard", "Job Search", "Recruiter Details",
                                  "Email Management", "Reports"])
st.sidebar.info("Sample records are fictional, for testing only.")
st.title(page)

jobs = db.query("SELECT * FROM jobs")
people = contacts()
history = db.query("SELECT * FROM emails ORDER BY created_at DESC")

def pending_contacts():
    """Contacts with no sent or simulated email for that job."""
    done = history[history.status.isin(["Sent", "Simulated"])]
    done_keys = set(zip(done.recruiter_email, done.job_url))
    keep = [(e, u) not in done_keys for e, u in zip(people.recruiter_email, people.job_url)]
    return people[keep]

if page == "Dashboard":
    a, b, c, d, e = st.columns(5)
    a.metric("Total job posts", len(jobs))
    b.metric("Total recruiters", people.recruiter_email.nunique())
    c.metric("Filtered (US, 24h)", len(filter_jobs(jobs)))
    d.metric("Emails sent", int((history.status == "Sent").sum()))
    e.metric("Pending emails", len(pending_contacts()))
    st.subheader("Latest US jobs")
    st.dataframe(filter_jobs(jobs).drop(columns="id"), hide_index=True)

elif page == "Job Search":
    source = st.radio("Data source", ["Sample data", "Authorized API"], horizontal=True)
    keyword = st.selectbox("Keyword", config.KEYWORDS)
    custom = st.text_input("Or type your own keyword")
    st.selectbox("Location", ["United States"])
    recent = st.checkbox("Posted in the last 24 hours", value=True)
    if st.button("Search", type="primary"):
        term = custom.strip() or keyword
        try:
            raw = load_sample() if source == "Sample data" else fetch_api(term)
            found = filter_jobs(raw, term, us_only=True, last_24h=recent)
            save_results(found)
            if found.empty:
                st.warning("No matching jobs. Try another keyword or turn off the 24-hour filter.")
            else:
                st.success(f"{len(found)} job(s) found")
                st.dataframe(found, hide_index=True,
                             column_config={"job_url": st.column_config.LinkColumn()})
        except (requests.RequestException, ValueError, OSError) as exc:
            st.error(f"Search failed: {exc}")

elif page == "Recruiter Details":
    text = st.text_input("Filter by name, company or job title")
    view = people
    if text:
        hay = view.recruiter_name + " " + view.company + " " + view.job_title
        view = view[hay.str.contains(text, case=False, regex=False)]
    st.dataframe(view, hide_index=True)
    st.download_button("Download CSV", view.to_csv(index=False), "recruiters.csv")

elif page == "Email Management":
    live = bool(config.SMTP_HOST and config.SMTP_USER and config.SMTP_PASSWORD)
    st.caption(f"{'Live SMTP' if live else 'Simulation mode: nothing is sent'}. "
               f"Used today: {mail.used_today()} of {config.DAILY_LIMIT}")
    with st.expander("Email template"):
        template = st.text_area("First line is the subject",
                                config.TEMPLATE_PATH.read_text(encoding="utf-8"), height=240)
        if st.button("Save template"):
            config.TEMPLATE_PATH.write_text(template, encoding="utf-8")
            st.success("Template saved")
    if "result" in st.session_state:
        status, message = st.session_state.pop("result")
        {"Sent": st.success, "Simulated": st.success, "Failed": st.error}.get(status, st.warning)(message)
    todo = pending_contacts().reset_index(drop=True)
    if todo.empty:
        st.info("No pending emails.")
    else:
        i = st.selectbox("Recipient", todo.index, format_func=lambda n:
                         f"{todo.recruiter_name[n]} ({todo.company[n]}): {todo.job_title[n]}")
        contact = todo.loc[i].to_dict()
        subject, body = mail.render(template, contact)
        key = contact["recruiter_email"] + contact["job_url"]  # resets widgets per recipient
        st.write("To:", contact["recruiter_email"])
        subject = st.text_input("Subject", subject, key="s" + key)
        body = st.text_area("Preview (editable)", body, height=220, key="b" + key)
        ok = st.checkbox("I reviewed this email and have a legitimate reason to send it", key="a" + key)
        if st.button("Send email", type="primary", disabled=not ok):
            st.session_state.result = mail.send_email(
                contact["recruiter_email"], contact["job_url"], subject, body, approved=ok)
            st.rerun()

else:  # Reports
    st.subheader("Jobs by company")
    st.bar_chart(jobs.company.value_counts())
    st.subheader("Email history")
    st.dataframe(history, hide_index=True)
    st.download_button("Download jobs CSV", jobs.to_csv(index=False), "jobs.csv")
    st.download_button("Download email history CSV", history.to_csv(index=False), "emails.csv")
