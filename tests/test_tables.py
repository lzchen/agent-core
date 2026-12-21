"""Markdown tables and number formatting, the same every time."""

from decimal import Decimal

import pytest

from agent_core.tables import markdown_table, money, pct, usd


def test_a_table_has_a_header_a_rule_and_one_line_per_row():
    assert markdown_table(["A", "B"], [[1, "x"], [2, "y"]]).splitlines() == [
        "| A | B |", "| --- | --- |", "| 1 | x |", "| 2 | y |"]


def test_a_cell_cannot_break_the_table_and_an_unknown_value_is_an_empty_cell():
    table = markdown_table(["Id", "Size"], [["b | c", None], ["two\nlines", 0]])
    assert table.splitlines() == ["| Id | Size |", "| --- | --- |", "| b / c |  |", "| two lines | 0 |"]


def test_a_table_with_no_rows_is_just_its_header():
    assert markdown_table(["A"], []) == "| A |\n| --- |"


@pytest.mark.parametrize("value, text", [(1234.4, "$1,234"), (-1234.4, "-$1,234"), (0, "$0"), (-0.2, "$0"),
                                         (999.5, "$1,000"), (2_500_000, "$2,500,000"), (None, "")])
def test_usd_is_whole_dollars_and_unknown_is_blank(value, text):
    assert usd(value) == text


@pytest.mark.parametrize("value, text", [(12.4, "12%"), (12.6, "13%"), (-3.2, "-3%"), (-0.2, "0%"), (0, "0%"),
                                         (None, "")])
def test_pct_is_whole_percent_never_minus_zero_and_unknown_is_blank(value, text):
    assert pct(value) == text


@pytest.mark.parametrize("value, text", [
    (Decimal("320"), "$320"), (Decimal("320.00"), "$320"), (Decimal("1208.45"), "$1,208.45"),
    (Decimal("41.07"), "$41.07"), (Decimal("0.5"), "$0.50"), (0, "$0"), (56000, "$56,000"),
    (Decimal("-41.5"), "-$41.50"), (Decimal("-900"), "-$900"), (None, ""),
])
def test_money_keeps_the_cents_and_shows_unknown_as_blank(value, text):
    assert money(value) == text
