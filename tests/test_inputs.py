"""Checks on the numbers a tool is given: a bad one is refused by name, never swapped for another."""

import pytest

from agent_core.errors import InputError
from agent_core.inputs import check_number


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
