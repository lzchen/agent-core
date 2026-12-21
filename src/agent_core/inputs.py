"""Checks on what a tool is given. Each raises InputError with a message written for the user;
none changes a value into something the user didn't say."""

from __future__ import annotations

import math
import re
from datetime import date

from .errors import InputError

_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
_MONTH = re.compile(r"(\d{4})-(\d{2})")


def check_number(name: str, value, *, above: float | None = None, at_least: float | None = None,
                 at_most: float | None = None, what: str = "") -> None:
    """Refuse a number a tool can't use, naming it and what it must be. None = not given.
    A bad value is an error (bad_request), never silently swapped for another one."""
    if value is None:
        return
    ok = isinstance(value, (int, float)) and not isinstance(value, bool)
    if ok and isinstance(value, float):          # a whole number is always finite, however large
        ok = math.isfinite(value)
    if ok and above is not None:
        ok = value > above
    if ok and at_least is not None:
        ok = value >= at_least
    if ok and at_most is not None:
        ok = value <= at_most
    if not ok:
        raise InputError(f"{name} must be {what}, got {value}")


def day(value, name: str = "date") -> date:
    """A real date written YYYY-MM-DD."""
    if not isinstance(value, str) or not _DAY.fullmatch(value.strip()):
        raise InputError(f"{name} must be a date written YYYY-MM-DD, got {value!r}")
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise InputError(f"{name} is not a real date: {value!r}") from None


def month(value, name: str) -> tuple[int, int]:
    """A calendar month written YYYY-MM, as (year, month)."""
    found = _MONTH.fullmatch(value.strip()) if isinstance(value, str) else None
    if not found or not 1 <= int(found.group(2)) <= 12 or int(found.group(1)) < 1900:
        raise InputError(f"{name} must be a month written YYYY-MM (for example 2026-03), got {value!r}")
    return int(found.group(1)), int(found.group(2))


def text(value, name: str) -> str:
    """Words on one line; not empty."""
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{name} is required")
    return " ".join(value.split())
