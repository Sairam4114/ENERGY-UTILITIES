"""Frontend configuration for OG UTILITIES Streamlit portal."""

import os
from pathlib import Path

from dotenv import load_dotenv

FRONTEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = FRONTEND_DIR.parent

load_dotenv(PROJECT_ROOT / ".env")

APP_NAME = os.getenv("APP_NAME", "OG UTILITIES")
TAGLINE = "Powering Your Energy. Simplifying Your Life."
PORTAL_SUBTITLE = "Electricity & Natural Gas Distribution Management Portal"
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT_SECONDS = 10

ASSETS_DIR = FRONTEND_DIR / "assets" / "images"
LOGO_PATH = ASSETS_DIR / "og_logo.png"
BACKGROUND_PATH = ASSETS_DIR / "bg_energy_grid.png"
STYLES_PATH = FRONTEND_DIR / "styles" / "main.css"
