"""Keyword, US, last-24-hours and duplicate filtering."""
import re
import pandas as pd

def remove_duplicates(df):
    """Same title + company + location (ignoring case and spaces) is one job."""
    key = df[["job_title", "company", "location"]].apply(lambda c: c.str.strip().str.lower())
    return df[~key.duplicated()]

def filter_jobs(df, keyword="", us_only=True, last_24h=True):
    if keyword:
        text = df["job_title"] + " " + df["keywords"]
        # Every word must appear as a whole word, in any order
        for word in keyword.split():
            pattern = rf"(?<!\w){re.escape(word)}(?!\w)"
            text = text[text.str.contains(pattern, case=False, regex=True)]
        df = df.loc[text.index]
    if us_only:
        df = df[df["country"].str.strip().str.upper().isin(["US", "USA", "UNITED STATES"])]
    if last_24h:
        posted = pd.to_datetime(df["posted_date"], errors="coerce", utc=True, format="mixed")
        df = df[posted >= pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=24)]
    return remove_duplicates(df)
