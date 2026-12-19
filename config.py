"""Settings come from environment variables (.env). No secrets live in code."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")

DB_PATH = BASE / "c2c.db"
SAMPLE_CSV = BASE / "data" / "sample_jobs.csv"
TEMPLATE_PATH = BASE / "templates" / "email_template.txt"
KEYWORDS = ["Java Developer C2C", "Bench", "Sales", "W2", "Full-Time", "Hotlist"]

JOB_API_URL = os.getenv("JOB_API_URL", "")
JOB_API_KEY = os.getenv("JOB_API_KEY", "")
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT") or 587)
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
DAILY_LIMIT = int(os.getenv("DAILY_EMAIL_LIMIT") or 20)
