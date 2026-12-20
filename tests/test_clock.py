"""The date and time, in one place so tests can set them."""

import re
from datetime import date, datetime, timezone

from agent_core import clock


def test_today_is_todays_date():
    assert clock.today() == date.today()


def test_now_is_utc_to_the_second():
    text = clock.now_iso()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00", text), text
    assert abs((datetime.now(timezone.utc) - datetime.fromisoformat(text)).total_seconds()) < 5


def test_a_test_that_replaces_today_changes_it_for_code_that_calls_through_the_module(monkeypatch):
    def days_left(until: date) -> int:               # how code is meant to read the date
        return (until - clock.today()).days
    monkeypatch.setattr(clock, "today", lambda: date(2001, 2, 3))
    assert days_left(date(2001, 2, 10)) == 7
