"""SQLite storage for jobs, recruiters and email history."""
import sqlite3
from contextlib import closing
import pandas as pd
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, job_title TEXT, company TEXT,
 location TEXT, country TEXT, posted_date TEXT, job_url TEXT, keywords TEXT,
 UNIQUE(job_title, company, location));
CREATE TABLE IF NOT EXISTS recruiters(email TEXT PRIMARY KEY, name TEXT, company TEXT);
CREATE TABLE IF NOT EXISTS emails(id INTEGER PRIMARY KEY, recruiter_email TEXT,
 job_url TEXT, subject TEXT, status TEXT, error TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(recruiter_email, job_url));
"""

def run(sql, params=()):
    """Run one statement. '?' placeholders prevent SQL injection."""
    with closing(sqlite3.connect(config.DB_PATH)) as con, con:
        con.execute(sql, params)

def query(sql, params=()):
    with closing(sqlite3.connect(config.DB_PATH)) as con:
        return pd.read_sql_query(sql, con, params=params)

def init_db():
    with closing(sqlite3.connect(config.DB_PATH)) as con:
        con.executescript(SCHEMA)
