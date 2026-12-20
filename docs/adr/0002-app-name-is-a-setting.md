# ADR-0002: The app's name is a setting

- **Status:** Accepted
- **Date:** 2026-12-20

## Context

Each project keeps its files in its own folder in the user's home, with its own environment
variable to move it. The code was the same in every copy apart from two constants.

## Decision

`paths.Home(app)` is the folder of one app. From the name `demo-agent` it derives the folder
`~/.demo-agent` and the override variable `DEMO_AGENT_HOME`; nothing else is configurable. A
project creates one `Home` in one place and asks it for `state_dir()` (the root), `config_dir()`,
`state_subdir()`, `cache_dir()` and `data_dir()`.

The name must be lowercase words joined by hyphens. Anything else is a `ValueError`, so a typo or
a path can never become a folder name.

## Alternatives

- **A module-level `configure(app)` call.** Rejected: it is hidden state for the whole process.
  Every entry point and every test run would have to remember to set it first, and forgetting
  would only show at the first file access.
- **The name as an argument to every function.** Rejected: the name would be repeated at every
  call, and one misspelled call would quietly use a different folder.

## Consequences

- The same code serves every app, and a test shows two apps side by side without touching each
  other.
- The method names are kept as they were in the copies, including the pair `state_dir` (the root)
  and `state_subdir` (the `state/` folder), so that moving a project onto the package is a
  search and replace.
