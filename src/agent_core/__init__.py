"""Plumbing shared by small local agents. Standard library only, and no domain logic.

    paths.py        the local folder of an app (Home): config / state / cache / data
    clock.py        today and now, in one place so tests can set them
    errors.py       InputError: a request that can't be done as asked
    tool_errors.py  friendly_errors: named errors are reported by name, anything else is a bug
    inputs.py       checks on what a tool is given: numbers, dates, months, text
    tables.py       markdown tables and number formatting
    snapshots.py    what a tool server shows, saved and compared

PRINCIPLES.md, beside these files, holds the working rules every project that uses this package
shares.
"""
