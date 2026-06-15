"""Shared configuration — supports local .env and Streamlit Cloud secrets."""
import os
from pathlib import Path

# Load .env for local development
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except Exception:
    pass

def _get(key: str, default: str = "") -> str:
    """Read from Streamlit secrets first, then environment variables."""
    try:
        import streamlit as st
        if hasattr(st, "secrets") and key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)

GROQ_API_KEY: str        = _get("GROQ_API_KEY")
GROQ_MODEL: str          = _get("GROQ_MODEL", "llama-3.3-70b-versatile")
NEWS_API_KEY: str        = _get("NEWS_API_KEY", "")
BACKEND_PORT: int        = int(_get("BACKEND_PORT", "8000"))
FRONTEND_PORT: int       = int(_get("FRONTEND_PORT", "8501"))
CEO_CRON: str            = _get("CEO_CRON",          "0 4 * * *")
SAUDI_MARKET_CRON: str   = _get("SAUDI_MARKET_CRON", "30 4 * * *")
PARTNER_CRON: str        = _get("PARTNER_CRON",      "0 5 * * *")

# On Streamlit Cloud the repo may be read-only; use /tmp for the DB
import tempfile
_db_dir = Path(tempfile.gettempdir())
DATABASE_URL: str = _get("DATABASE_URL", f"sqlite:///{_db_dir}/apex_agents.db")

BACKEND_URL: str = f"http://localhost:{BACKEND_PORT}"
