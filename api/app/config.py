"""Settings read from environment variables, with safe local defaults."""
import os
from pathlib import Path

API_DIR = Path(__file__).resolve().parents[1]

# Where the database and the development key live. Git-ignored.
DATA_DIR = Path(os.environ.get("NIROGI_DATA_DIR", API_DIR / "data"))
ENV = os.environ.get("NIROGI_ENV", "development")
IS_PRODUCTION = ENV == "production"

SESSION_COOKIE = "nirogi_session"
SESSION_DAYS = 14
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
