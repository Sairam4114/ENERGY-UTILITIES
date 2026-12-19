"""Protected Dashboard landing screen for OG UTILITIES."""

import html

import streamlit as st

from components.footer import render_footer
from components.header import render_dashboard_header
from services.auth_service import get_current_profile


def clear_auth_session() -> None:
    """Clear all authentication-related session state keys."""
    for key in ("access_token", "user", "is_authenticated", "registration_success"):
        st.session_state.pop(key, None)
    st.session_state.is_authenticated = False


def logout_user() -> None:
    """Log out the current user and redirect to Login."""
    clear_auth_session()
    st.session_state.auth_notice = ("info", "You have been signed out securely.")
    st.session_state.current_page = "login"
    st.rerun()


def render_dashboard_page() -> None:
    """Verify JWT authorization via FastAPI /me and render the OG UTILITIES Dashboard."""
    access_token = st.session_state.get("access_token")
    if not access_token:
        clear_auth_session()
        st.session_state.auth_notice = (
            "error",
            "Please sign in to access the OG UTILITIES Dashboard.",
        )
        st.session_state.current_page = "login"
        st.rerun()
        return

    # Always verify token integrity & expiration against the FastAPI backend
    profile_result = get_current_profile(access_token)
    if not profile_result.success or not profile_result.data:
        clear_auth_session()
        st.session_state.auth_notice = ("error", profile_result.message)
        st.session_state.current_page = "login"
        st.rerun()
        return

    user = profile_result.data
    st.session_state.user = user
    full_name = user.get("full_name", "Valued Customer")
    email = user.get("email", "")
    mobile_number = user.get("mobile_number", "")

    render_dashboard_header(user_full_name=full_name, on_logout=logout_user)

    # Hero Welcome Section
    st.markdown(
        f"""
        <div class="og-hero-card">
            <div class="og-portal-pill" style="margin-bottom:0.85rem;">
                ⚡ SMART ENERGY &amp; GAS PORTAL
            </div>
            <h1 style="font-family:'Space Grotesk',sans-serif;font-size:2.1rem;font-weight:700;margin:0 0 0.35rem 0;color:#FFFFFF;">
                Welcome to OG UTILITIES
            </h1>
            <h3 style="font-size:1.3rem;font-weight:600;margin:0 0 0.65rem 0;
                       background:linear-gradient(90deg,#00A8FF 0%,#00D285 100%);
                       -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
                Welcome, {html.escape(full_name)}!
            </h3>
            <p style="font-size:1rem;color:#CBD5E1;margin:0;max-width:680px;">
                Your smart energy and gas utility management portal.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Electricity, Natural Gas, and Account Overview Cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="og-feature-card">
                <div style="font-size:1.5rem;margin-bottom:0.5rem;">⚡</div>
                <div style="font-family:'Space Grotesk',sans-serif;font-size:1.08rem;font-weight:700;color:#38BDF8;margin-bottom:0.35rem;">
                    Electricity Distribution
                </div>
                <p style="font-size:0.86rem;color:#94A3B8;line-height:1.5;margin:0 0 0.85rem 0;">
                    High-voltage transmission network, smart feeder monitoring, and residential &amp; industrial power supply services.
                </p>
                <span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:0.74rem;font-weight:600;
                             background:rgba(0,168,255,0.14);color:#38BDF8;border:1px solid rgba(0,168,255,0.35);">
                    Grid Status: Operational
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="og-feature-card">
                <div style="font-size:1.5rem;margin-bottom:0.5rem;">🔥</div>
                <div style="font-family:'Space Grotesk',sans-serif;font-size:1.08rem;font-weight:700;color:#00D285;margin-bottom:0.35rem;">
                    Natural Gas Network
                </div>
                <p style="font-size:0.86rem;color:#94A3B8;line-height:1.5;margin:0 0 0.85rem 0;">
                    Clean piped natural gas (PNG) distribution, pressure-regulated city gas stations, and safety telemetry.
                </p>
                <span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:0.74rem;font-weight:600;
                             background:rgba(0,210,133,0.14);color:#34D399;border:1px solid rgba(0,210,133,0.35);">
                    Pipeline Status: Normal
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="og-feature-card">
                <div style="font-size:1.5rem;margin-bottom:0.5rem;">🛡️</div>
                <div style="font-family:'Space Grotesk',sans-serif;font-size:1.08rem;font-weight:700;color:#F8FAFC;margin-bottom:0.35rem;">
                    Verified Account Profile
                </div>
                <div style="font-size:0.84rem;color:#CBD5E1;line-height:1.65;">
                    <div><span style="color:#94A3B8;">Email:</span> {html.escape(email)}</div>
                    <div><span style="color:#94A3B8;">Mobile:</span> {html.escape(mobile_number)}</div>
                    <div><span style="color:#94A3B8;">Security:</span> <span style="color:#00D285;">JWT Verified</span></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_footer()
