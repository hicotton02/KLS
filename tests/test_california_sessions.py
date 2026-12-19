from datetime import date, datetime

import httpx
import pytest

from app import california_bulk
from app.california_sessions import california_feed_year
from app.sync_service import _guard_california_archive_dates


def test_california_feed_rolls_on_first_monday_in_december_of_even_years():
    assert california_feed_year(date(2026, 12, 6)) == 2025
    assert california_feed_year(date(2026, 12, 7)) == 2027
    assert california_feed_year(date(2027, 12, 15)) == 2027
    assert california_feed_year(date(2028, 1, 1)) == 2027
    assert california_feed_year(date(2028, 12, 4)) == 2029


def test_california_uses_daily_export_for_the_new_session(monkeypatch):
    class December(datetime):
        @classmethod
        def now(cls):
            return cls(2026, 12, 19, 12)

    monkeypatch.setattr(california_bulk, "datetime", December)
    html = """<table><tr><td></td><td><a href="pubinfo_daily_Sat.zip">daily</a></td>
        <td>2026-12-19 04:20</td></tr></table>"""
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200, text=html))) as client:
        assert california_bulk.archive_url(client, 2027).endswith("/pubinfo_daily_Sat.zip")
        assert california_bulk.archive_url(client, 2026).endswith("/pubinfo_2025.zip")


def test_old_california_archive_cannot_overwrite_later_actions():
    item = {"billNum": "AB-101", "sourceArchive": "official", "lastActionDate": "2026-11-23"}
    existing = {(2026, -1, "AB-101"): {"last_action_date": "2026-11-30"}}
    with pytest.raises(ValueError, match="archive is older"):
        _guard_california_archive_dates(2026, [item], existing)
    _guard_california_archive_dates(2026, [{**item, "lastActionDate": "2026-11-30"}], existing)
