"""User Login screen for OG UTILITIES."""

import streamlit as st

from components.footer import render_footer
from components.ui_components import (
    render_auth_card_header,
    render_brand_header,
    render_status_banner,
    validate_login_identifier,
)
from services.auth_service import login_user


def render_login_page() -> None:
    """Render the OG UTILITIES User Login UI."""
    render_brand_header()

    _, center_col, _ = st.columns([1, 1.85, 1])

    with center_col:
        notice = st.session_state.pop("auth_notice", None)
        if notice and isinstance(notice, tuple) and len(notice) == 2:
            render_status_banner(notice[0], notice[1])

        render_auth_card_header(
            badge="Secure Portal Access",
            heading="Sign In to Your Account",
            subtitle="Enter your registered email address or 10-digit mobile number.",
        )

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input(
                "Email Address / Mobile Number *",
                max_chars=255,
            )
            password = st.text_input(
                "Password *",
                type="password",
                max_chars=128,
            )

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True,
                disabled=st.session_state.get("is_submitting", False),
            )

            if submitted:
                st.session_state.is_submitting = True
                try:
                    ok_id, msg_id = validate_login_identifier(username)
                    if not ok_id:
                        render_status_banner("error", msg_id)
                    elif not password:
                        render_status_banner("error", "Password is required.")
                    else:
                        with st.spinner("Authenticating with OG UTILITIES..."):
                            result = login_user(username=username, password=password)

                        if result.success and result.data:
                            st.session_state.access_token = result.data.get("access_token")
                            st.session_state.user = result.data.get("user", {})
                            st.session_state.is_authenticated = True
                            st.session_state.current_page = "dashboard"
                            st.rerun()
                        else:
                            render_status_banner("error", result.message)
                finally:
                    st.session_state.is_submitting = False

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

        col_forgot, col_register = st.columns(2)
        with col_forgot:
            if st.button(
                "Forgot Password?",
                key="forgot_password_btn",
                use_container_width=True,
            ):
                st.session_state.show_forgot_notice = True

        with col_register:
            if st.button(
                "New User? Create Account",
                key="nav_to_register_btn",
                use_container_width=True,
            ):
                st.session_state.show_forgot_notice = False
                st.session_state.current_page = "register"
                st.rerun()

        if st.session_state.pop("show_forgot_notice", False):
            render_status_banner(
                "info",
                "Password recovery is coming in a future release. Please contact OG UTILITIES support for assistance.",
            )

    render_footer()
