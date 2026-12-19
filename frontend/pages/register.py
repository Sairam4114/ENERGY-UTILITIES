"""User Registration screen for OG UTILITIES."""

import streamlit as st

from components.footer import render_footer
from components.ui_components import (
    render_auth_card_header,
    render_brand_header,
    render_password_strength,
    render_status_banner,
    validate_email,
    validate_full_name,
    validate_mobile_number,
    validate_password_policy,
)
from services.auth_service import register_user


def render_register_page() -> None:
    """Render the OG UTILITIES User Registration UI."""
    render_brand_header()

    _, center_col, _ = st.columns([1, 2.1, 1])

    with center_col:
        render_auth_card_header(
            badge="Customer & Operator Portal",
            heading="Create Your Account",
            subtitle="Sign up to manage your electricity and natural gas utility services.",
        )

        # Show success state if registration just completed
        if st.session_state.get("registration_success"):
            with st.form("register_success_form"):
                render_status_banner(
                    "success", "Your account has been created successfully!"
                )
                st.markdown(
                    "<p style='color:#CBD5E1;font-size:0.9rem;margin:0.4rem 0 1rem 0;'>"
                    "Your OG UTILITIES credentials are active. Sign in now to access your portal dashboard."
                    "</p>",
                    unsafe_allow_html=True,
                )
                go_login = st.form_submit_button("Proceed to Login →", use_container_width=True)
                if go_login:
                    st.session_state.registration_success = False
                    st.session_state.current_page = "login"
                    st.rerun()
        else:
            with st.form("register_form", clear_on_submit=False):
                full_name = st.text_input(
                    "Full Name *",
                    max_chars=120,
                )

                col_email, col_mobile = st.columns(2)
                with col_email:
                    email = st.text_input(
                        "Email Address *",
                        max_chars=255,
                    )
                with col_mobile:
                    mobile_number = st.text_input(
                        "Mobile Number *",
                        max_chars=10,
                    )

                password = st.text_input(
                    "Password *",
                    type="password",
                    max_chars=128,
                )

                render_password_strength(password)

                confirm_password = st.text_input(
                    "Confirm Password *",
                    type="password",
                    max_chars=128,
                )

                submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=True,
                    disabled=st.session_state.get("is_submitting", False),
                )

                if submitted:
                    st.session_state.is_submitting = True
                    try:
                        errors = []
                        ok_name, msg_name = validate_full_name(full_name)
                        if not ok_name:
                            errors.append(msg_name)

                        ok_email, msg_email = validate_email(email)
                        if not ok_email:
                            errors.append(msg_email)

                        ok_mobile, msg_mobile = validate_mobile_number(mobile_number)
                        if not ok_mobile:
                            errors.append(msg_mobile)

                        ok_pw, msg_pw = validate_password_policy(password)
                        if not ok_pw:
                            errors.append(msg_pw)

                        if password != confirm_password:
                            errors.append("Confirm Password does not match Password.")

                        if errors:
                            render_status_banner("error", errors[0])
                        else:
                            with st.spinner("Creating your OG UTILITIES account..."):
                                result = register_user(
                                    full_name=full_name,
                                    email=email,
                                    mobile_number=mobile_number,
                                    password=password,
                                )
                            if result.success:
                                st.session_state.registration_success = True
                                st.session_state.auth_notice = (
                                    "success",
                                    "Your account has been created successfully! Please sign in.",
                                )
                                st.rerun()
                            else:
                                render_status_banner("error", result.message)
                    finally:
                        st.session_state.is_submitting = False

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        if st.button(
            "Already have an account? Login",
            key="nav_to_login_btn",
            use_container_width=True,
        ):
            st.session_state.registration_success = False
            st.session_state.current_page = "login"
            st.rerun()

    render_footer()
