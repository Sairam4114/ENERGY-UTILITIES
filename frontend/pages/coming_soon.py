"""Placeholder Coming Soon screen for upcoming OG UTILITIES modules."""

import html

import streamlit as st

from components.footer import render_footer
from components.header import render_dashboard_header
from pages.dashboard import clear_auth_session, logout_user, navigate_to
from services.auth_service import get_current_profile


def render_coming_soon_page(module_name: str, page_key: str) -> None:
    """Render a centered coming-soon message without dashboard plan cards."""
    access_token = st.session_state.get("access_token")
    if not access_token:
        clear_auth_session()
        st.session_state.auth_notice = (
            "error",
            "Please sign in to access OG UTILITIES.",
        )
        st.session_state.current_page = "login"
        st.rerun()
        return

    profile_result = get_current_profile(access_token)
    if not profile_result.success or not profile_result.data:
        clear_auth_session()
        st.session_state.auth_notice = ("error", profile_result.message)
        st.session_state.current_page = "login"
        st.rerun()
        return

    user = profile_result.data
    st.session_state.user = user

    render_dashboard_header(
        user_full_name=user.get("full_name", "Valued Customer"),
        on_logout=logout_user,
        current_page=page_key,
        on_navigate=navigate_to,
    )

    st.markdown(
        f"""
        <div style="display:flex;justify-content:center;align-items:center;min-height:48vh;text-align:center;">
            <div style="font-family:'Space Grotesk',sans-serif;font-size:1.55rem;font-weight:600;color:#CBD5E1;">
                {html.escape(module_name)} coming soon...
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_footer()
