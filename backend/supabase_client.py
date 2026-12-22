import streamlit as st
from supabase import create_client, Client


def get_supabase_client() -> Client:
    """
    Return one Supabase client per Streamlit user session.
    """

    if "supabase_client" not in st.session_state:

        url = st.secrets.get("SUPABASE_URL")
        key = st.secrets.get("SUPABASE_KEY")

        if not url or not key:
            raise RuntimeError(
                "Supabase credentials are missing. "
                "Check .streamlit/secrets.toml."
            )

        client = create_client(url, key)

        st.session_state["supabase_client"] = client

    return st.session_state["supabase_client"]


def reset_supabase_client():
    """
    Clear the current user's Supabase client from Streamlit session.
    """

    if "supabase_client" in st.session_state:
        del st.session_state["supabase_client"]