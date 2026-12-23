"""Verified Account Profile screen for OG UTILITIES."""

import html

import streamlit as st

from components.footer import render_footer
from components.header import render_dashboard_header
from pages.dashboard import clear_auth_session, logout_user, navigate_to
from services.auth_service import get_current_profile


def render_profile_page() -> None:
    """Render the authenticated user's Verified Account Profile page."""
    access_token = st.session_state.get("access_token")
    if not access_token:
        clear_auth_session()
        st.session_state.auth_notice = (
            "error",
            "Please sign in to view your account profile.",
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
    user_id = str(user.get("user_id", ""))
    full_name = str(user.get("full_name", "Valued Customer"))
    email = str(user.get("email", ""))
    mobile_number = str(user.get("mobile_number", ""))
    is_active = bool(user.get("is_active", True))
    created_at = user.get("created_at")
    created_display = str(created_at)[:10] if created_at else "Active"

    render_dashboard_header(
        user_full_name=full_name,
        on_logout=logout_user,
        current_page="profile",
        on_navigate=navigate_to,
    )

    _, center_col, _ = st.columns([0.8, 2.2, 0.8])

    with center_col:
        st.markdown(
            f"""
            <div class="og-hero-card" style="padding:1.6rem 1.85rem;">
                <div class="og-portal-pill" style="margin-bottom:0.75rem;">
                    🛡️ VERIFIED ACCOUNT PROFILE
                </div>
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:1rem;">
                    <div>
                        <h2 style="font-family:'Space Grotesk',sans-serif;font-size:1.55rem;font-weight:700;margin:0 0 0.2rem 0;color:#FFFFFF;">
                            {html.escape(full_name)}
                        </h2>
                        <div style="font-size:0.9rem;color:#38BDF8;font-weight:600;">
                            Account #{html.escape(user_id)}
                        </div>
                    </div>
                    <span style="padding:4px 12px;border-radius:999px;font-size:0.75rem;font-weight:700;
                                 background:rgba(0,210,133,0.16);color:#34D399;border:1px solid rgba(0,210,133,0.38);">
                        {"JWT Verified • Active" if is_active else "Inactive"}
                    </span>
                </div>
                <div class="og-feature-card" style="padding:1.2rem 1.35rem;">
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px 20px;font-size:0.9rem;">
                        <div>
                            <div style="font-size:0.74rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;">Account ID</div>
                            <div style="color:#F8FAFC;font-weight:600;margin-top:2px;">#{html.escape(user_id)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.74rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;">Full Name</div>
                            <div style="color:#F8FAFC;font-weight:600;margin-top:2px;">{html.escape(full_name)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.74rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;">Email Address</div>
                            <div style="color:#F8FAFC;font-weight:600;margin-top:2px;">{html.escape(email)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.74rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;">Mobile Number</div>
                            <div style="color:#F8FAFC;font-weight:600;margin-top:2px;">{html.escape(mobile_number)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.74rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;">Member Since</div>
                            <div style="color:#F8FAFC;font-weight:600;margin-top:2px;">{html.escape(created_display)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.74rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;">Security</div>
                            <div style="color:#00D285;font-weight:600;margin-top:2px;">JWT Verified • Secure Portal Access</div>
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_back, col_logout = st.columns(2)
        with col_back:
            if st.button("← Back to Dashboard", key="profile_back_btn", use_container_width=True):
                navigate_to("dashboard")
        with col_logout:
            if st.button("⏻ Logout", key="profile_logout_btn", use_container_width=True):
                logout_user()

    render_footer()
