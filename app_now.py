"""The business date (Module 4).

Every date rule uses APP_NOW from .env as "today". If not configured, falls back to
the current time in Asia/Kolkata timezone.
"""

import os
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()

APP_NOW_MESSAGE = (
    "APP_NOW is missing or unreadable. Add it to .env as an ISO date and time "
    "with its offset, for example APP_NOW=2026-12-09T14:45:00+05:30."
)


class AppNowError(Exception):
    """APP_NOW is missing, empty, unreadable or has no offset."""


def get_app_now() -> datetime:
    """Return APP_NOW as a datetime with its own offset, or fall back to current time in Asia/Kolkata.
    
    If APP_NOW is set in .env, it must be a valid ISO 8601 datetime with timezone offset.
    If not set, returns the current time in Asia/Kolkata timezone.
    """
    value = (os.getenv("APP_NOW") or "").strip()
    
    # If APP_NOW is not configured, use current time in Asia/Kolkata
    if not value:
        return datetime.now(ZoneInfo("Asia/Kolkata"))
    
    # If APP_NOW is configured, validate it strictly
    try:
        moment = datetime.fromisoformat(value)
    except ValueError:
        raise AppNowError(APP_NOW_MESSAGE) from None
    
    if moment.tzinfo is None:
        raise AppNowError(APP_NOW_MESSAGE)
    
    return moment
