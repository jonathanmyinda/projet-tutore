from datetime import date, datetime, timedelta
from uuid import uuid4


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def today_iso():
    return date.today().isoformat()


def number(prefix):
    return f"{prefix}-{datetime.now():%Y%m%d}-{uuid4().hex[:6].upper()}"


def add_duration(start_iso, duration):
    start = date.fromisoformat(start_iso)
    days = 365 if duration == "Annuel" else 30
    return (start + timedelta(days=days)).isoformat()

