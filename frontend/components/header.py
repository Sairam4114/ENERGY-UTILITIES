"""Authenticated dashboard header component."""

import html
from typing import Callable

import streamlit as st

from components.ui_components import get_logo_data_uri
from config import APP_NAME


def render_dashboard_header(user_full_name: str, on_logout: Callable[[], None]) -> None:
    """Render the top OG UTILITIES navigation bar with user greeting and Logout button."""
    logo_uri = get_logo_data_uri()
    logo_html = (
        f'<img src="{logo_uri}" alt="OG UTILITIES" '
        'style="width:42px;height:42px;border-radius:10px;border:1px solid rgba(0,168,255,0.45);" />'
        if logo_uri
        else ""
    )

    col_brand, col_actions = st.columns([4, 1.35], vertical_alignment="center")

    with col_brand:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:14px;padding:6px 0;">
                {logo_html}
                <div>
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:1.35rem;font-weight:700;letter-spacing:0.05em;color:#FFFFFF;">
                        {html.escape(APP_NAME)}
                    </div>
                    <div style="font-size:0.78rem;color:#94A3B8;">
                        Welcome, <strong style="color:#38BDF8;">{html.escape(user_full_name)}</strong>
                        &nbsp;•&nbsp; <span style="color:#00D285;">● Authenticated Session</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_actions:
        if st.button("⏻ Logout", key="dashboard_logout_btn", use_container_width=True):
            on_logout()

    st.markdown(
        '<hr style="border:none;height:1px;background:rgba(56,189,248,0.22);margin:0.4rem 0 1.3rem 0;" />',
        unsafe_allow_html=True,
    )
