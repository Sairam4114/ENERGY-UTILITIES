"""Reusable UI components, theme loader, and frontend input validators."""

import base64
import html
import re
from functools import lru_cache
from pathlib import Path
from typing import Tuple

import streamlit as st

from config import APP_NAME, BACKGROUND_PATH, LOGO_PATH, STYLES_PATH, TAGLINE

NAME_REGEX = re.compile(r"^[A-Za-z][A-Za-z\s.\-']{1,119}$")
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
INDIAN_MOBILE_REGEX = re.compile(r"^[6-9]\d{9}$")


@lru_cache(maxsize=4)
def _file_to_base64(path_str: str) -> str:
    """Read a binary asset and return its base64-encoded string."""
    path = Path(path_str)
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def get_logo_data_uri() -> str:
    """Return data URI for the OG UTILITIES emblem logo."""
    encoded = _file_to_base64(str(LOGO_PATH))
    return f"data:image/png;base64,{encoded}" if encoded else ""


def apply_theme_and_background() -> None:
    """Inject custom CSS and the enhanced electricity & gas background image."""
    css_text = STYLES_PATH.read_text(encoding="utf-8") if STYLES_PATH.exists() else ""
    bg_b64 = _file_to_base64(str(BACKGROUND_PATH))

    bg_css = ""
    if bg_b64:
        bg_css = f"""
        .stApp {{
            background-image:
                linear-gradient(135deg, rgba(6, 16, 36, 0.72) 0%, rgba(10, 24, 48, 0.62) 50%, rgba(6, 16, 36, 0.78) 100%),
                url("data:image/png;base64,{bg_b64}");
            background-size: cover;
            background-position: center center;
            background-attachment: fixed;
            background-repeat: no-repeat;
        }}
        """
    else:
        bg_css = """
        .stApp {
            background: radial-gradient(circle at top left, #0E2954 0%, #061024 65%);
        }
        """

    st.markdown(f"<style>{css_text}\n{bg_css}</style>", unsafe_allow_html=True)


def render_brand_header() -> None:
    """Render the centered OG UTILITIES logo, title, and tagline."""
    logo_uri = get_logo_data_uri()
    logo_html = (
        f'<img src="{logo_uri}" alt="OG UTILITIES Logo" class="og-brand-logo" />'
        if logo_uri
        else ""
    )

    st.markdown(
        f"""
        <div class="og-brand-header">
            <div class="og-brand-row">
                {logo_html}
                <div class="og-brand-title">OG <span>UTILITIES</span></div>
            </div>
            <div class="og-brand-tagline">{html.escape(TAGLINE)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_auth_card_header(badge: str, heading: str, subtitle: str) -> None:
    """Render the glassmorphic top section of an authentication card."""
    st.markdown(
        f"""
        <div class="og-auth-card-header">
            <div class="og-portal-pill">⚡ {html.escape(badge)}</div>
            <h2 class="og-card-heading">{html.escape(heading)}</h2>
            <p class="og-card-sub">{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_banner(kind: str, message: str) -> None:
    """Render a styled success, error, or info notification banner."""
    safe_msg = html.escape(message)
    if kind == "success":
        cls, icon = "og-banner-success", "✓"
    elif kind == "error":
        cls, icon = "og-banner-error", "✕"
    else:
        cls, icon = "og-banner-info", "ℹ"

    st.markdown(
        f'<div class="og-banner {cls}"><strong>{icon}</strong><span>{safe_msg}</span></div>',
        unsafe_allow_html=True,
    )


def render_password_strength(password: str) -> None:
    """Display an interactive password policy checklist and strength bar."""
    checks = [
        ("8+ characters", len(password) >= 8),
        ("Uppercase (A-Z)", bool(re.search(r"[A-Z]", password))),
        ("Lowercase (a-z)", bool(re.search(r"[a-z]", password))),
        ("Number (0-9)", bool(re.search(r"\d", password))),
        ("Special char (!@#$...)", bool(re.search(r"[^A-Za-z0-9]", password))),
    ]
    passed = sum(1 for _, ok in checks)
    pct = int((passed / len(checks)) * 100)

    if not password:
        label, color = "Enter a password", "#64748B"
    elif passed <= 2:
        label, color = "Weak", "#F87171"
    elif passed <= 4:
        label, color = "Moderate", "#FBBF24"
    else:
        label, color = "Strong", "#00D285"

    items_html = "".join(
        f'<div style="color: {"#34D399" if ok else "#94A3B8"};">'
        f'{"●" if ok else "○"} {label_text}</div>'
        for label_text, ok in checks
    )

    st.markdown(
        f"""
        <div class="og-pw-box">
            <div style="display:flex;justify-content:space-between;font-size:0.8rem;font-weight:600;">
                <span style="color:#CBD5E1;">Password Policy</span>
                <span style="color:{color};">{label}</span>
            </div>
            <div class="og-pw-bar-track">
                <div style="width:{pct}%;height:100%;background:{color};transition:width 0.25s ease;"></div>
            </div>
            <div class="og-pw-grid">{items_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def validate_full_name(full_name: str) -> Tuple[bool, str]:
    cleaned = " ".join(full_name.strip().split())
    if not cleaned:
        return False, "Full name is required."
    if len(cleaned) < 2:
        return False, "Full name must be at least 2 characters."
    if not NAME_REGEX.match(cleaned):
        return False, "Full name can only contain letters, spaces, dots, hyphens, or apostrophes."
    return True, ""


def validate_email(email: str) -> Tuple[bool, str]:
    cleaned = email.strip()
    if not cleaned:
        return False, "Email address is required."
    if not EMAIL_REGEX.match(cleaned):
        return False, "Please enter a valid email address (e.g., name@example.com)."
    return True, ""


def validate_mobile_number(mobile: str) -> Tuple[bool, str]:
    cleaned = mobile.strip()
    if not cleaned:
        return False, "Mobile number is required."
    if not INDIAN_MOBILE_REGEX.match(cleaned):
        return False, "Enter a valid 10-digit Indian mobile number starting with 6, 7, 8, or 9."
    return True, ""


def validate_password_policy(password: str) -> Tuple[bool, str]:
    if not password:
        return False, "Password is required."
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must include at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must include at least one lowercase letter."
    if not re.search(r"\d", password):
        return False, "Password must include at least one number."
    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password must include at least one special character."
    return True, ""


def validate_login_identifier(identifier: str) -> Tuple[bool, str]:
    cleaned = identifier.strip()
    if not cleaned:
        return False, "Email address or mobile number is required."
    if EMAIL_REGEX.match(cleaned) or INDIAN_MOBILE_REGEX.match(cleaned):
        return True, ""
    return False, "Enter a valid email address or 10-digit Indian mobile number."
