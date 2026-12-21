import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Environment variable first
configured_path = os.getenv("KINLOGIC_DB_PATH")

# If not set, check Streamlit Cloud Secrets
if not configured_path:
    try:
        import streamlit as st
        configured_path = st.secrets.get("KINLOGIC_DB_PATH")
    except Exception:
        configured_path = None

# Local default database
if not configured_path:
    configured_path = str(BASE_DIR / "database" / "kinlogic.db")

DB_PATH = Path(configured_path)

if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH