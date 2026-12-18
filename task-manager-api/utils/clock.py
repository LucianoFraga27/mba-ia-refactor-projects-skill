from datetime import datetime, timezone


def utc_now():
    # naive UTC, the format already stored in the database
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today_start():
    return utc_now().replace(hour=0, minute=0, second=0, microsecond=0)
