"""Checks on what a tool is given: a bad value is refused by name, never swapped for another."""

from datetime import date

import pytest

from agent_core.errors import InputError
from agent_core.inputs import check_number, day, month, text


def test_a_number_that_was_not_given_is_fine():
    check_number("x", None, above=0, what="above 0")


@pytest.mark.parametrize("value", [0.5, 1, 1.0, 0.0001])
def test_a_number_inside_the_bounds_is_fine(value):
    check_number("x", value, above=0, at_most=1, what="between 0 and 1")


def test_a_number_with_no_bounds_only_has_to_be_a_number():
    check_number("x", -3, what="a number")
    check_number("x", 10**400, what="a number")


@pytest.mark.parametrize("value, bounds", [
    (0, {"above": 0}), (-1, {"above": 0}),
    (0.99, {"at_least": 1}),
    (1.01, {"at_most": 1}), (5, {"above": 0, "at_most": 1}),
])
def test_a_number_outside_a_bound_is_refused(value, bounds):
    with pytest.raises(InputError):
        check_number("x", value, what="in range", **bounds)


def test_the_bounds_themselves_are_allowed_where_they_say_so():
    check_number("x", 1, at_least=1, at_most=1, what="exactly 1")


@pytest.mark.parametrize("value", [True, False, "5", [5], float("nan"), float("inf"), float("-inf")])
def test_what_is_not_a_finite_number_is_refused(value):
    with pytest.raises(InputError):
        check_number("x", value, what="a number")


def test_a_whole_number_too_large_for_a_float_is_the_users_mistake_not_a_bug():
    with pytest.raises(InputError, match="x must be between 1 and 100"):
        check_number("x", 10**400, at_least=1, at_most=100, what="between 1 and 100")


def test_the_message_names_the_number_what_it_must_be_and_what_was_given():
    with pytest.raises(InputError, match="^x must be between 0 and 1, got 5$"):
        check_number("x", 5, above=0, at_most=1, what="between 0 and 1")


def test_a_day_is_a_real_date_written_year_month_day():
    assert day("2031-04-09") == date(2031, 4, 9)
    assert day(" 2031-04-09 ") == date(2031, 4, 9)


@pytest.mark.parametrize("value", ["09/04/2031", "2031-4-9", "20310409", "tomorrow", "", None, 20310409,
                                   date(2031, 4, 9)])
def test_a_day_written_any_other_way_is_refused(value):
    with pytest.raises(InputError, match="^start must be a date written YYYY-MM-DD, got "):
        day(value, "start")


@pytest.mark.parametrize("value", ["2031-02-30", "2031-13-01", "2031-00-10"])
def test_a_day_that_is_not_on_the_calendar_is_refused(value):
    with pytest.raises(InputError, match=f"^start is not a real date: '{value}'$"):
        day(value, "start")


def test_a_day_is_called_date_unless_named():
    with pytest.raises(InputError, match="^date must be a date written YYYY-MM-DD"):
        day("soon")


def test_a_month_is_a_year_and_a_month():
    assert month("2031-04", "from") == (2031, 4) and month(" 2031-12 ", "from") == (2031, 12)


@pytest.mark.parametrize("value", ["2031-13", "2031-00", "2031-4", "2031-04-09", "1899-12", "April", "", None,
                                   203104])
def test_a_month_written_any_other_way_is_refused(value):
    with pytest.raises(InputError, match="^from must be a month written YYYY-MM .for example 2026-03., got "):
        month(value, "from")


def test_text_is_words_on_one_line():
    assert text("  two   words\n and more ", "note") == "two words and more"


@pytest.mark.parametrize("value", ["", "   ", "\n\t", None, 5, ["words"]])
def test_text_that_is_empty_or_not_text_is_refused(value):
    with pytest.raises(InputError, match="^note is required$"):
        text(value, "note")
