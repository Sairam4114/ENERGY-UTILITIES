"""Authenticated dashboard header component with navigation and user profile chip."""

import html
from typing import Callable, Optional

import streamlit as st

from components.ui_components import get_logo_data_uri
from config import APP_NAME


def render_dashboard_header(
    user_full_name: str,
    on_logout: Callable[[], None],
    current_page: str = "dashboard",
    on_navigate: Optional[Callable[[str], None]] = None,
) -> None:
    """Render the top OG UTILITIES navigation bar with colored menu chips and profile chip."""
    logo_uri = get_logo_data_uri()
    logo_html = (
        f'<img src="{logo_uri}" alt="OG UTILITIES" '
        'style="width:40px;height:40px;border-radius:10px;border:1px solid rgba(0,168,255,0.45);" />'
        if logo_uri
        else ""
    )

    display_name = user_full_name.strip() or "User"
    first_name = display_name.split()[0]

    col_brand, col_home, col_plans, col_usage, col_rewards, col_profile = st.columns(
        [2.75, 0.72, 0.78, 0.78, 0.88, 1.35], vertical_alignment="center"
    )

    with col_brand:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:12px;padding:4px 0;">
                {logo_html}
                <div>
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:1.25rem;font-weight:700;letter-spacing:0.05em;color:#FFFFFF;">
                        {html.escape(APP_NAME)}
                    </div>
                    <div style="font-size:0.75rem;color:#94A3B8;">
                        Welcome, <strong style="color:#38BDF8;">{html.escape(first_name)}</strong>
                        &nbsp;•&nbsp; <span style="color:#00D285;">● Authenticated Session</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_home:
        home_label = "• Home" if current_page == "dashboard" else "Home"
        if st.button(home_label, key="nav_home_btn", use_container_width=True):
            if on_navigate:
                on_navigate("dashboard")

    with col_plans:
        plans_label = "• ⚡ Plans" if current_page == "plans" else "⚡ Plans"
        if st.button(plans_label, key="nav_plans_btn", use_container_width=True):
            if on_navigate:
                on_navigate("plans")

    with col_usage:
        usage_label = "• 📊 Usage" if current_page == "usage" else "📊 Usage"
        if st.button(usage_label, key="nav_usage_btn", use_container_width=True):
            if on_navigate:
                on_navigate("usage")

    with col_rewards:
        rewards_label = "• 🎁 Rewards" if current_page == "rewards" else "🎁 Rewards"
        if st.button(rewards_label, key="nav_rewards_btn", use_container_width=True):
            if on_navigate:
                on_navigate("rewards")

    with col_profile:
        chip_label = f"👤 {display_name}"
        if current_page == "profile":
            chip_label = f"• 👤 {display_name}"
        if st.button(chip_label, key="nav_profile_chip_btn", use_container_width=True):
            if on_navigate:
                on_navigate("profile")

    st.markdown(
        '<hr style="border:none;height:1px;background:rgba(56,189,248,0.22);margin:0.35rem 0 1rem 0;" />',
        unsafe_allow_html=True,
    )
