# ADR-0003: A public repository, used at a pinned tag

- **Status:** Accepted
- **Date:** 2026-12-20

## Context

The projects that use this package are private. They need to fetch it in their test runs and in
cloud sessions. A private package would need a token in every project's test run, renewed when
it expires, and would have to be attached to every session.

## Decision

1. **The repository is public.** It holds plumbing and working rules only, so fetching it needs
   no token.
2. **A project depends on a version tag,** never on a branch:

   ```toml
   [project]
   dependencies = ["lzchen-agent-core==0.1.0"]

   [tool.uv.sources]
   lzchen-agent-core = { git = "https://github.com/lzchen/agent-core", tag = "v0.1.0" }
   ```

   The lock file records the commit, and `==` makes the install fail if a tag and the package's
   version ever disagree. With a git source the public package index is never asked for this name.
3. **Because it is public, guard rails are part of the code.** `tests/test_privacy.py` scans every
   tracked file and every commit for project names outside a made-up list, email addresses, keys
   and personal paths, and checks that every commit is made under a no-reply address. The rules a
   scan cannot judge (no domain wording, no provenance, no real figures) are hard limits in
   `CLAUDE.md`.

## Consequences

- A change reaches a project only when its pin is moved and its own tests pass.
- Anything pushed is permanent. The privacy tests run before every push, and again on GitHub.
- A published tag is never moved or deleted.
