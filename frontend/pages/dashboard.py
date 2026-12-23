"""Protected Dashboard landing screen for OG UTILITIES."""

import html
from typing import Any, Dict, List

import streamlit as st

from components.footer import render_footer
from components.header import render_dashboard_header
from components.ui_components import render_status_banner
from services.auth_service import get_current_profile
from services.plan_service import get_my_plans


def clear_auth_session() -> None:
    """Clear all authentication-related session state keys."""
    for key in (
        "access_token",
        "user",
        "is_authenticated",
        "registration_success",
        "selected_electricity_plan_id",
        "selected_gas_plan_id",
        "dashboard_notice",
    ):
        st.session_state.pop(key, None)
    st.session_state.is_authenticated = False


def navigate_to(page_name: str) -> None:
    """Switch active authenticated page and rerun."""
    st.session_state.current_page = page_name
    st.rerun()


def logout_user() -> None:
    """Log out the current user and redirect to Login."""
    clear_auth_session()
    st.session_state.auth_notice = ("info", "You have been signed out securely.")
    st.session_state.current_page = "login"
    st.rerun()


def _render_subscribed_plan_card(plan: Dict[str, Any]) -> None:
    """Render a single active Electricity or Natural Gas subscription card."""
    is_electricity = plan.get("utility_type") == "ELECTRICITY"
    icon = "⚡" if is_electricity else "🔥"
    category_label = "Electricity Plan" if is_electricity else "Natural Gas Plan"
    accent = "#38BDF8" if is_electricity else "#00D285"
    status_badge = (
        "Grid Status: Operational" if is_electricity else "Pipeline Status: Normal"
    )
    badge_bg = "rgba(0,168,255,0.14)" if is_electricity else "rgba(0,210,133,0.14)"
    badge_border = "rgba(0,168,255,0.35)" if is_electricity else "rgba(0,210,133,0.35)"
    badge_text = "#38BDF8" if is_electricity else "#34D399"

    rate_amount = float(plan.get("rate_amount", 0.0))
    rate_unit = plan.get("rate_unit", "kWh")
    rate_display = f"${rate_amount:.4f}".rstrip("0").rstrip(".") + f" per {rate_unit}"
    end_date = plan.get("end_date")
    contract_line = (
        f"Contract End Date: {end_date}"
        if end_date
        else "Flexible Month-to-Month Plan"
    )

    st.markdown(
        f"""
        <div class="og-feature-card">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.45rem;">
                <div style="font-family:'Space Grotesk',sans-serif;font-size:1.05rem;font-weight:700;color:{accent};">
                    {icon} {html.escape(category_label)}
                </div>
                <span style="font-size:0.72rem;font-weight:700;padding:2px 8px;border-radius:999px;
                             background:rgba(0,210,133,0.16);color:#34D399;border:1px solid rgba(0,210,133,0.38);">
                    {html.escape(str(plan.get("status", "ACTIVE")))}
                </span>
            </div>
            <div style="font-size:0.95rem;font-weight:600;color:#F8FAFC;margin-bottom:0.25rem;">
                {html.escape(str(plan.get("plan_name", "")))}
            </div>
            <div style="font-size:1.4rem;font-weight:700;color:#FFFFFF;margin-bottom:0.3rem;">
                {html.escape(rate_display)}
            </div>
            <div style="font-size:0.82rem;color:#94A3B8;margin-bottom:0.85rem;">
                {html.escape(contract_line)}
            </div>
            <span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:0.74rem;font-weight:600;
                         background:{badge_bg};color:{badge_text};border:1px solid {badge_border};">
                {html.escape(status_badge)}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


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
    user_id = user.get("user_id", "")
    full_name = user.get("full_name", "Valued Customer")

    render_dashboard_header(
        user_full_name=full_name,
        on_logout=logout_user,
        current_page="dashboard",
        on_navigate=navigate_to,
    )

    notice = st.session_state.pop("dashboard_notice", None)
    if notice and isinstance(notice, tuple) and len(notice) == 2:
        render_status_banner(notice[0], notice[1])

    # Compact Hero Welcome & Account Banner
    st.markdown(
        f"""
        <div class="og-hero-card" style="padding:1.05rem 1.45rem;margin-bottom:1.05rem;border-radius:16px;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
                <div>
                    <h2 style="font-family:'Space Grotesk',sans-serif;font-size:1.45rem;font-weight:700;margin:0 0 0.2rem 0;color:#FFFFFF;">
                        Welcome back, {html.escape(full_name)}!
                    </h2>
                    <p style="font-size:0.88rem;color:#CBD5E1;margin:0;">
                        Your smart energy &amp; gas utility management portal.
                    </p>
                </div>
                <div class="og-portal-pill" style="margin-bottom:0;">
                    ⚡ Account #{html.escape(str(user_id))}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Fetch logged-in user's active utility plans from GET /api/my-plans
    with st.spinner("Loading your utility plan information..."):
        plans_result = get_my_plans(access_token)

    st.markdown(
        """
        <div style="font-size:0.78rem;font-weight:700;letter-spacing:0.08em;color:#94A3B8;margin-bottom:0.6rem;">
            PLAN INFORMATION
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not plans_result.success or not plans_result.data:
        render_status_banner("error", plans_result.message)
    else:
        has_plans = bool(plans_result.data.get("has_plans", False))
        subscribed_plans: List[Dict[str, Any]] = plans_result.data.get("plans", [])

        if not has_plans or not subscribed_plans:
            st.markdown(
                """
                <div class="og-feature-card" style="padding:1.65rem 1.75rem;text-align:left;">
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:1.15rem;font-weight:700;color:#FFFFFF;margin-bottom:0.4rem;">
                        You don't have any active utility plans yet.
                    </div>
                    <p style="font-size:0.9rem;color:#94A3B8;line-height:1.55;margin:0;">
                        Choose an electricity or natural gas plan to get started with OG UTILITIES.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="og-primary-btn">', unsafe_allow_html=True)
            if st.button(
                "Explore Available Plans →",
                key="explore_available_plans_btn",
                use_container_width=False,
            ):
                navigate_to("plans")
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            plan_cols = st.columns(len(subscribed_plans))
            for idx, plan_item in enumerate(subscribed_plans):
                with plan_cols[idx]:
                    _render_subscribed_plan_card(plan_item)

    render_footer()
