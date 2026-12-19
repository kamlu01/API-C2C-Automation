"""Load jobs from the sample CSV or from an authorized REST API."""
import pandas as pd
import requests
import config

COLUMNS = ["job_title", "company", "location", "country", "posted_date", "job_url",
           "keywords", "recruiter_name", "recruiter_email"]

def load_sample():
    """Sample CSV stores 'hours_ago', so the 24-hour filter always has data to show."""
    df = pd.read_csv(config.SAMPLE_CSV).fillna("")
    now = pd.Timestamp.now(tz="UTC")
    df["posted_date"] = (now - pd.to_timedelta(df.pop("hours_ago"), unit="h")).astype(str)
    return df[COLUMNS]

def fetch_api(keyword):
    """Expects a JSON list of objects using the COLUMNS names.
    Adjust this function to match your provider's documented format."""
    if not (config.JOB_API_URL and config.JOB_API_KEY):
        raise ValueError("Set JOB_API_URL and JOB_API_KEY in .env first.")
    r = requests.get(config.JOB_API_URL, params={"q": keyword, "location": "United States"},
                     headers={"Authorization": f"Bearer {config.JOB_API_KEY}"}, timeout=15)
    r.raise_for_status()  # includes 429 rate limits: we stop, never work around them
    data = r.json()
    if not isinstance(data, list):
        raise ValueError("Unexpected API response: expected a list of jobs.")
    return pd.DataFrame(data).reindex(columns=COLUMNS).fillna("")
