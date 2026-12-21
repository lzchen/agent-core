"""Markdown tables and number formatting shared by every tool."""

from __future__ import annotations

from decimal import Decimal


def markdown_table(headers: list[str], rows: list[list]) -> str:
    """A markdown table the chat model can show as-is (same format every time). A value that
    isn't known is an empty cell."""
    def cell(v) -> str:
        return ("" if v is None else str(v)).replace("|", "/").replace("\n", " ")
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def money(x: Decimal | int | None) -> str:
    """Dollars as written: whole dollars without cents, anything else to the cent. Not known = ""."""
    if x is None:
        return ""
    x = Decimal(x)
    text = f"{abs(x):,.0f}" if x == x.to_integral_value() else f"{abs(x):,.2f}"
    return f"-${text}" if x < 0 else f"${text}"


def usd(x: float | None) -> str:
    """Whole dollars, rounded. Not known = ""."""
    if x is None:
        return ""
    x = round(x)
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def pct(x: float | None) -> str:
    """Whole percent, never "-0%". Not known = ""."""
    return "" if x is None else f"{round(x) + 0:.0f}%"
