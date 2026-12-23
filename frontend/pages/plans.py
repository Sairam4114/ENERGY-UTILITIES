"""Plans selection and subscription page for OG UTILITIES."""

import html
from typing import Any, Dict, List, Optional

import streamlit as st

from components.footer import render_footer
from components.header import render_dashboard_header
from components.ui_components import render_status_banner
from pages.dashboard import clear_auth_session, logout_user, navigate_to
from services.auth_service import get_current_profile
from services.plan_service import get_available_plans, get_my_plans, subscribe_to_plans


def _format_rate(rate_amount: float, rate_unit: str) -> str:
    """Format rate amount cleanly (e.g. $0.102 / kWh)."""
    return f"${rate_amount:.4f}".rstrip("0").rstrip(".") + f" / {rate_unit}"


def _render_plan_category(
    title: str,
    icon: str,
    accent_color: str,
    plans: List[Dict[str, Any]],
    state_key: str,
    already_active_plan: Optional[Dict[str, Any]],
) -> None:
    """Render a utility plan category (Electricity or Natural Gas) with selectable cards."""
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;justify-content:space-between;margin:1.2rem 0 0.75rem 0;">
            <div style="display:flex;align-items:center;gap:10px;">
                <span style="font-size:1.35rem;">{icon}</span>
                <span style="font-family:'Space Grotesk',sans-serif;font-size:1.22rem;font-weight:700;color:#F8FAFC;">
                    {html.escape(title)}
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if already_active_plan:
        active_name = html.escape(str(already_active_plan.get("plan_name", "")))
        render_status_banner(
            "info",
            f"You already have an active subscription in this category: {active_name}.",
        )

    if not plans:
        st.info(f"No active {title.lower()} are currently available.")
        return

    cols = st.columns(min(len(plans), 3))
    selected_id = st.session_state.get(state_key)

    for idx, plan in enumerate(plans):
        plan_id = plan["id"]
        is_selected = selected_id == plan_id
        duration = plan.get("contract_duration_months")
        duration_text = f"{duration} Months" if duration else "Month-to-Month"
        rate_str = _format_rate(float(plan["rate_amount"]), plan["rate_unit"])

        border_color = accent_color if is_selected else "rgba(56,189,248,0.22)"
        bg_style = (
            "rgba(0,168,255,0.14)"
            if is_selected and accent_color == "#38BDF8"
            else "rgba(0,210,133,0.14)"
            if is_selected
            else "rgba(12,28,56,0.84)"
        )
        badge_html = (
            f'<span style="padding:3px 10px;border-radius:999px;font-size:0.72rem;font-weight:700;'
            f'background:{accent_color};color:#061024;">✓ SELECTED</span>'
            if is_selected
            else f'<span style="padding:3px 10px;border-radius:999px;font-size:0.72rem;font-weight:600;'
            f'background:rgba(148,163,184,0.14);color:#CBD5E1;">{html.escape(duration_text)}</span>'
        )

        with cols[idx % len(cols)]:
            st.markdown(
                f"""
                <div style="background:{bg_style};border:1.5px solid {border_color};
                            border-radius:16px;padding:1.25rem 1.3rem;min-height:220px;
                            backdrop-filter:blur(12px);margin-bottom:0.55rem;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.65rem;">
                        <span style="font-size:0.74rem;font-weight:700;letter-spacing:0.06em;color:{accent_color};">
                            {html.escape(plan.get("plan_code", ""))}
                        </span>
                        {badge_html}
                    </div>
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:1.1rem;font-weight:700;color:#FFFFFF;margin-bottom:0.4rem;">
                        {html.escape(plan.get("plan_name", ""))}
                    </div>
                    <div style="font-size:1.45rem;font-weight:700;color:{accent_color};margin-bottom:0.55rem;">
                        {html.escape(rate_str)}
                    </div>
                    <p style="font-size:0.84rem;color:#94A3B8;line-height:1.48;margin:0 0 0.75rem 0;">
                        {html.escape(plan.get("description") or "")}
                    </p>
                    <div style="font-size:0.78rem;color:#CBD5E1;">
                        Contract: <strong>{html.escape(duration_text)}</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            btn_label = "Deselect Plan" if is_selected else "Select Plan"
            if st.button(
                btn_label,
                key=f"select_plan_{plan_id}",
                use_container_width=True,
                disabled=bool(already_active_plan),
            ):
                st.session_state[state_key] = None if is_selected else plan_id
                st.rerun()


def render_plans_page() -> None:
    """Render the OG UTILITIES Plans selection and subscription screen."""
    access_token = st.session_state.get("access_token")
    if not access_token:
        clear_auth_session()
        st.session_state.auth_notice = (
            "error",
            "Please sign in to browse and subscribe to utility plans.",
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
        current_page="plans",
        on_navigate=navigate_to,
    )

    st.markdown(
        """
        <div class="og-hero-card" style="padding:1.5rem 1.8rem;">
            <div class="og-portal-pill" style="margin-bottom:0.6rem;">
                ⚡ UTILITY PLANS CATALOG
            </div>
            <h2 style="font-family:'Space Grotesk',sans-serif;font-size:1.75rem;font-weight:700;margin:0 0 0.3rem 0;color:#FFFFFF;">
                Choose Your Electricity &amp; Natural Gas Plans
            </h2>
            <p style="font-size:0.94rem;color:#CBD5E1;margin:0;">
                Select an Electricity plan, a Natural Gas plan, or both to activate service on your OG UTILITIES account.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "selected_electricity_plan_id" not in st.session_state:
        st.session_state.selected_electricity_plan_id = None
    if "selected_gas_plan_id" not in st.session_state:
        st.session_state.selected_gas_plan_id = None

    with st.spinner("Loading available utility plans..."):
        plans_res = get_available_plans()
        my_plans_res = get_my_plans(access_token)

    if not plans_res.success or not plans_res.data:
        render_status_banner("error", plans_res.message)
        render_footer()
        return

    all_plans: List[Dict[str, Any]] = plans_res.data.get("plans", [])
    electricity_plans = [p for p in all_plans if p.get("utility_type") == "ELECTRICITY"]
    gas_plans = [p for p in all_plans if p.get("utility_type") == "NATURAL_GAS"]

    active_my_plans = (
        my_plans_res.data.get("plans", [])
        if my_plans_res.success and my_plans_res.data
        else []
    )
    active_elec = next(
        (p for p in active_my_plans if p.get("utility_type") == "ELECTRICITY"), None
    )
    active_gas = next(
        (p for p in active_my_plans if p.get("utility_type") == "NATURAL_GAS"), None
    )

    _render_plan_category(
        title="Electricity Plans",
        icon="⚡",
        accent_color="#38BDF8",
        plans=electricity_plans,
        state_key="selected_electricity_plan_id",
        already_active_plan=active_elec,
    )

    _render_plan_category(
        title="Natural Gas Plans",
        icon="🔥",
        accent_color="#00D285",
        plans=gas_plans,
        state_key="selected_gas_plan_id",
        already_active_plan=active_gas,
    )

    # Bottom Summary & Subscribe Bar
    selected_ids: List[int] = []
    selected_names: List[str] = []
    plans_by_id = {p["id"]: p for p in all_plans}

    for key in ("selected_electricity_plan_id", "selected_gas_plan_id"):
        pid = st.session_state.get(key)
        if pid and pid in plans_by_id:
            selected_ids.append(pid)
            p = plans_by_id[pid]
            selected_names.append(
                f"{p['plan_name']} ({_format_rate(float(p['rate_amount']), p['rate_unit'])})"
            )

    summary_text = (
        " • ".join(selected_names)
        if selected_names
        else "No plans selected yet. Choose one or both categories above."
    )

    st.markdown(
        f"""
        <div class="og-feature-card" style="margin-top:1.4rem;padding:1.25rem 1.5rem;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
                <div>
                    <div style="font-size:0.78rem;font-weight:700;letter-spacing:0.06em;color:#38BDF8;text-transform:uppercase;">
                        Selected Plans Summary ({len(selected_ids)} Selected)
                    </div>
                    <div style="font-size:0.95rem;color:#F8FAFC;margin-top:0.25rem;">
                        {html.escape(summary_text)}
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    col_back, col_sub = st.columns([1, 2], vertical_alignment="center")
    with col_back:
        if st.button("← Back to Dashboard", key="plans_back_btn", use_container_width=True):
            navigate_to("dashboard")

    with col_sub:
        subscribe_clicked = st.button(
            "Subscribe to Selected Plan(s)",
            key="subscribe_plans_btn",
            use_container_width=True,
            disabled=(
                len(selected_ids) == 0
                or st.session_state.get("is_submitting_plans", False)
            ),
        )

    if subscribe_clicked and selected_ids:
        st.session_state.is_submitting_plans = True
        try:
            with st.spinner("Activating your selected utility plan(s)..."):
                sub_res = subscribe_to_plans(
                    access_token=access_token, plan_ids=selected_ids
                )
            if sub_res.success:
                st.session_state.selected_electricity_plan_id = None
                st.session_state.selected_gas_plan_id = None
                st.session_state.dashboard_notice = ("success", sub_res.message)
                st.session_state.current_page = "dashboard"
                st.rerun()
            else:
                render_status_banner("error", sub_res.message)
        finally:
            st.session_state.is_submitting_plans = False

    render_footer()
