# ADR-0005: Checks that return the value, and money to the cent

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

`inputs` held one check, for numbers. Tools also take dates, months and short text, and each
project was checking those in its own way. `tables` formatted dollars only as whole dollars.

## Decision

1. **`inputs.day`, `inputs.month` and `inputs.text` are added.** Each takes the value and its
   name, refuses a bad value with an `InputError` that names it, and returns the checked value: a
   `date`, a `(year, month)` pair, or the words on one line. Nothing is guessed: a date must be
   written `YYYY-MM-DD` and exist, a month `YYYY-MM`, and text must not be empty.
2. **`tables.money` is added** beside `usd`: whole dollars are shown without cents, anything else
   to the cent, from a `Decimal` or a whole number. `usd` still rounds to whole dollars.
3. **A check that explains one project's rule stays in that project.** Only checks whose message
   makes sense anywhere belong here.

## Consequences

- `check_number` is unchanged, including that it returns nothing.
- The messages are part of the contract: projects' tests assert them, so a change of wording is a
  change of behavior and needs a new version.
