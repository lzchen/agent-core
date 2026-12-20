"""The date and time, in one place so tests can set them.

Code calls `clock.today()` through the module (never `from ... import today`), so a test that
replaces `agent_core.clock.today` changes the date everywhere."""

from __future__ import annotations

from datetime import date, datetime, timezone


def today() -> date:
    return date.today()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
