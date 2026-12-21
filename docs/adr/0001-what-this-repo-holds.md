# ADR-0001: What this repository holds

- **Status:** Accepted. A seventh module, `snapshots`, was added by ADR-0006.
- **Date:** 2026-12-20

## Context

Several local agent projects each carried a hand-made copy of the same small plumbing and of the
same working rules. The copies drifted: a fix made in one did not reach the others.

## Decision

1. **One package with six modules:** `paths`, `clock`, `errors`, `tool_errors`, `inputs`,
   `tables`. It imports only the standard library and holds no domain logic.
2. **Two names.** It is installed as `lzchen-agent-core`, a name prefixed with its owner so that a
   stranger's package on a public index can never be fetched in its place. It is imported as
   `agent_core`.
3. **One principles file,** `PRINCIPLES.md`, with the working rules that are the same in every
   project. It lives inside the package so that a project pinned to a version can check its own
   copy against that version. A project keeps its domain rules and hard limits in its own
   `CLAUDE.md`; a rule only some projects want stays out of the shared file.
4. **Anything else is added by a decision,** recorded in a new ADR. A test fails if a module
   appears that is not on the list.

## Consequences

- A fix is made once, here, and reaches a project when that project moves its pin.
- The package cannot grow a dependency or a domain helper without a test failing first.
- What two projects do differently stays in those projects until it is decided, case by case,
  whether it is an improvement for everyone or belongs to one of them.
