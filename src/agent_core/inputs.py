"""Checks on the numbers a tool is given."""

from __future__ import annotations

import math

from .errors import InputError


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
