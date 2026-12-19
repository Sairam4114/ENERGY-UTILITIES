"""Portal footer component."""

import streamlit as st

from config import APP_NAME, TAGLINE


def render_footer() -> None:
    """Render the consistent OG UTILITIES enterprise footer."""
    st.markdown(
        f"""
        <div class="og-footer">
            <strong>{APP_NAME}</strong> &nbsp;|&nbsp; {TAGLINE}
            <br />
            <span style="font-size:0.72rem;color:#64748B;">
                Electricity &amp; Natural Gas Distribution Portal &bull; Secured with JWT &amp; Argon2
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
