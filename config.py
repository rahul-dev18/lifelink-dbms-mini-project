"""Configuration and UI theme constants for LifeLink."""

import json
import os
from pathlib import Path

APP_NAME = "LifeLink"
APP_SUBTITLE = "Blood Bank & Donor Management System"
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent
DB_CONFIG_FILE = BASE_DIR / "db_config.json"

DEFAULT_DB_CONFIG = {
    "host": os.environ.get("LIFELINK_DB_HOST", "localhost"),
    "port": int(os.environ.get("LIFELINK_DB_PORT", "3306")),
    "database": os.environ.get("LIFELINK_DB_NAME", "lifelink_db"),
    "user": os.environ.get("LIFELINK_DB_USER", "root"),
    "password": os.environ.get("LIFELINK_DB_PASSWORD", ""),
}

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
GENDERS = [("M", "Male (M)"), ("F", "Female (F)"), ("O", "Other (O)")]
URGENCIES = ["Normal", "Urgent", "Critical"]
REQUEST_STATUSES = ["Pending", "Fulfilled", "Rejected"]
UNIT_STATUSES = ["Available", "Issued", "Expired"]

# Color palette — modern medical navy + clinical light-grey + blood-red accent
COLORS = {
    "sidebar_bg": "#0F1F3D",
    "sidebar_hover": "#1A325C",
    "sidebar_active": "#DC2626",
    "sidebar_text": "#CBD5E1",
    "sidebar_text_active": "#FFFFFF",
    "sidebar_muted": "#64748B",
    "bg": "#F4F6F9",
    "surface": "#FFFFFF",
    "surface_alt": "#F8FAFC",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#64748B",
    "primary": "#DC2626",
    "primary_hover": "#B91C1C",
    "primary_soft": "#FEE2E2",
    "primary_text": "#991B1B",
    "navy": "#0F1F3D",
    "navy_hover": "#1E3A6D",
    "info": "#2563EB",
    "info_soft": "#DBEAFE",
    "info_text": "#1E40AF",
    "success": "#059669",
    "success_soft": "#D1FAE5",
    "success_text": "#065F46",
    "warning": "#D97706",
    "warning_soft": "#FEF3C7",
    "warning_text": "#92400E",
    "danger": "#DC2626",
    "danger_soft": "#FEE2E2",
    "danger_text": "#991B1B",
    "neutral_soft": "#F1F5F9",
    "neutral_text": "#334155",
    "row_stripe": "#F8FAFC",
    "row_select": "#DBEAFE",
}

FONTS = {
    "brand": ("Segoe UI", 16, "bold"),
    "brand_sub": ("Segoe UI", 8),
    "page_title": ("Segoe UI", 18, "bold"),
    "page_sub": ("Segoe UI", 9),
    "section": ("Segoe UI", 11, "bold"),
    "card_value": ("Segoe UI", 22, "bold"),
    "card_label": ("Segoe UI", 9),
    "body": ("Segoe UI", 10),
    "body_bold": ("Segoe UI", 10, "bold"),
    "small": ("Segoe UI", 9),
    "small_bold": ("Segoe UI", 9, "bold"),
    "nav": ("Segoe UI", 10),
    "nav_bold": ("Segoe UI", 10, "bold"),
    "mono": ("Consolas", 9),
}


def load_db_config() -> dict:
    """Load database connection settings (env defaults overlaid by db_config.json)."""
    cfg = dict(DEFAULT_DB_CONFIG)
    if DB_CONFIG_FILE.exists():
        try:
            saved = json.loads(DB_CONFIG_FILE.read_text(encoding="utf-8"))
            for key in ("host", "port", "database", "user", "password"):
                if key in saved and saved[key] is not None:
                    cfg[key] = int(saved[key]) if key == "port" else saved[key]
        except Exception:
            pass
    return cfg


def save_db_config(cfg: dict, include_password: bool = False) -> None:
    """Persist database connection settings to db_config.json."""
    to_save = {
        "host": str(cfg.get("host", "localhost")).strip() or "localhost",
        "port": int(cfg.get("port", 3306)),
        "database": str(cfg.get("database", "lifelink_db")).strip() or "lifelink_db",
        "user": str(cfg.get("user", "root")).strip() or "root",
    }
    if include_password:
        to_save["password"] = str(cfg.get("password", ""))
    DB_CONFIG_FILE.write_text(json.dumps(to_save, indent=2), encoding="utf-8")
