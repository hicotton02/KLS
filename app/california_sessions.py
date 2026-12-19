from datetime import date, datetime
from zoneinfo import ZoneInfo


def california_feed_year(today: date | None = None) -> int:
    today = today or datetime.now(ZoneInfo("America/Los_Angeles")).date()
    if today.year % 2 == 0 and today.month == 12:
        first = today.replace(day=1)
        first_monday = 1 + (-first.weekday()) % 7
        if today.day >= first_monday:
            return today.year + 1
    return today.year if today.year % 2 else today.year - 1
