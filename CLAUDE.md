# agent-core

A small Python package of plumbing shared by several local agent projects, plus the working
principles they share. Read before changing anything:

- `ARCHITECTURE.md`: what each module does, must never do, and where each invariant is enforced
- `docs/adr/`: decisions and why

@src/agent_core/PRINCIPLES.md

@ARCHITECTURE.md

## Hard limits: this repository is public

Every push is readable by anyone at once, and history cannot be taken back.

- **Nothing private, and nothing that ties to what the user does.** No name of a project that
  uses this package, no description of what any of them is for, no wording from their domains.
  Examples use neutral things (an item, a count, `settings.json`) and made-up app names
  (`demo-agent`, `sample-agent`).
- **No provenance.** Docs and commit messages never say where code came from, and never cite
  another repository's commits or documents.
- **No real figures, dates or file contents** from any project, even as an example.
- **No secrets, email addresses or personal paths.** Commits are made under a no-reply address.
- **Commit messages carry no link to a chat or coding session.**
- **Run `uv run pytest` before every push.** `tests/test_privacy.py` scans every tracked file
  and every commit; it catches patterns, not meaning, so the rules above still need a reader.
- **Standard library only, and no domain logic.** A new dependency or a module that knows what
  an app is for does not belong here.
- **The projects that use this package are changed in their own repositories**, each in its own
  approved step. Never from here.

## Run and test

```bash
uv sync                # install the package and pytest
uv run pytest -rs      # all tests
```

## Releasing

A change reaches a project only when that project moves its pin. To publish one: raise `version`
in `pyproject.toml`, push to `main`, wait for the test run to pass, then tag that commit
`v<version>`. A published tag is never moved or deleted.
