import streamlit as st

from backend.supabase_client import (
    get_supabase_client,
    reset_supabase_client
)


def _save_session(session):
    """Save authentication tokens in the current Streamlit session."""

    if not session:
        return

    st.session_state["supabase_access_token"] = session.access_token
    st.session_state["supabase_refresh_token"] = session.refresh_token
    st.session_state["auth_session_restored"] = True


def _clear_session():
    """Clear authentication state safely."""

    st.session_state.pop("supabase_access_token", None)
    st.session_state.pop("supabase_refresh_token", None)
    st.session_state.pop("auth_session_restored", None)

    reset_supabase_client()


def sign_up(email, password):
    """Register a new user."""

    client = get_supabase_client()

    response = client.auth.sign_up({
        "email": email.strip(),
        "password": password
    })

    if response.session:
        _save_session(response.session)

    return response


def sign_in(email, password):
    """Authenticate an existing user."""

    client = get_supabase_client()

    response = client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password
    })

    if response.session:
        _save_session(response.session)

    return response


def restore_session():
    """Restore authentication using saved session tokens."""

    if st.session_state.get("auth_session_restored"):
        return

    access_token = st.session_state.get("supabase_access_token")
    refresh_token = st.session_state.get("supabase_refresh_token")

    if not access_token or not refresh_token:
        _clear_session()
        return

    try:
        client = get_supabase_client()

        response = client.auth.set_session(
            access_token,
            refresh_token
        )

        if response.session:
            _save_session(response.session)
        else:
            _clear_session()

    except Exception:
        _clear_session()


def get_current_user():
    """Return the authenticated user, or None."""

    restore_session()

    if not st.session_state.get("supabase_access_token"):
        return None

    try:
        response = get_supabase_client().auth.get_user()

        if response.user:
            return response.user

        _clear_session()
        return None

    except Exception:
        _clear_session()
        return None


def sign_out():
    """Log out and clear the current session."""

    try:
        get_supabase_client().auth.sign_out()
    except Exception:
        pass

    _clear_session()