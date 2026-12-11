"""Settings read from environment variables, with safe local defaults."""
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]

# Where the development encryption key lives. Git-ignored.
DATA_DIR = Path(os.environ.get("NIROGI_DATA_DIR", BACKEND_DIR / "data"))

# PostgreSQL. Locally: a database called "nirogi" on this machine.
DATABASE_URL = os.environ.get("NIROGI_DATABASE_URL", "postgresql+psycopg:///nirogi")
ENV = os.environ.get("NIROGI_ENV", "development")
IS_PRODUCTION = ENV == "production"

SESSION_COOKIE = "nirogi_session"
SESSION_DAYS = 14
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
