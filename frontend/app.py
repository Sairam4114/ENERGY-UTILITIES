"""OG UTILITIES Streamlit Application Entry Point."""

import sys
from pathlib import Path

import streamlit as st

# Ensure frontend directory is on sys.path regardless of working directory
FRONTEND_DIR = Path(__file__).resolve().parent
if str(FRONTEND_DIR) not in sys.path:
    sys.path.insert(0, str(FRONTEND_DIR))

from components.ui_components import apply_theme_and_background  # noqa: E402
from config import APP_NAME, LOGO_PATH  # noqa: E402
from pages.coming_soon import render_coming_soon_page  # noqa: E402
from pages.dashboard import render_dashboard_page  # noqa: E402
from pages.login import render_login_page  # noqa: E402
from pages.plans import render_plans_page  # noqa: E402
from pages.profile import render_profile_page  # noqa: E402
from pages.register import render_register_page  # noqa: E402

st.set_page_config(
    page_title=f"{APP_NAME} | Electricity & Gas Distribution Portal",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _init_session_state() -> None:
    """Initialize required Streamlit session state keys."""
    defaults = {
        "current_page": "login",
        "access_token": None,
        "user": None,
        "is_authenticated": False,
        "is_submitting": False,
        "registration_success": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def main() -> None:
    """Route between Login, Registration, and Protected Dashboard screens."""
    _init_session_state()
    apply_theme_and_background()

    page = st.session_state.get("current_page", "login")

    if page == "register":
        render_register_page()
    elif page == "dashboard":
        render_dashboard_page()
    elif page == "plans":
        render_plans_page()
    elif page == "usage":
        render_coming_soon_page("Usage", "usage")
    elif page == "rewards":
        render_coming_soon_page("Rewards", "rewards")
    elif page == "profile":
        render_profile_page()
    else:
        render_login_page()


if __name__ == "__main__":
    main()
