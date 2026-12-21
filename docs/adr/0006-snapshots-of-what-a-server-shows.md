# ADR-0006: Snapshots of what a server shows

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A project that runs a tool server pins two things in its tests: the server's interface, and the
text a model reads from it. Each project wrote that code itself, and the versions drifted: some
showed the lines that changed and some only said "different"; some guarded the script that
rewrites snapshots against a mistyped call and some did not.

The package has held only runtime code, and only code that needs nothing outside the standard
library (ADR-0001). Reading a server needs a client library.

## Decision

1. **A seventh module, `snapshots`, is added.** It finds a project's server commands, turns a
   connected session into the two things to pin, compares them with what was saved, and writes
   them.
2. **It never imports a client library and never starts a server.** The project opens the
   connection in its own test and hands in the session. The package stays standard library only.
3. **A mismatch is an `AssertionError`** (`SnapshotMismatch`), so it fails a test under any test
   runner without the package depending on one. Its message names the file, shows the lines that
   differ and gives the command that accepts a deliberate change.
4. **Writing is explicit.** `write` takes `replace` by name and has no default. A project's
   updater rewrites the model text and writes an interface snapshot only when none exists, so an
   interface changes by hand, on purpose.
5. **Nothing true, nothing saved.** A server that lists no tools, or a tool with no name or no
   description, is an error.

## Consequences

- This is the first module used by a project's tests and not by its running code. It is here
  because the guarantee it carries, that what a model is told changes only on purpose, is the
  same in every project.
- The package now knows the shape of a tool and a prompt as a client session returns them. That
  is plumbing, not what any project is for; the names it relies on are listed under Known gaps
  in `ARCHITECTURE.md`.
- The saved JSON has a fixed shape and layout. A project that saved a different shape rewrites
  its files once when it adopts this, in format only.
- A strict reader for hand-written config files was considered and left out: it needs a parsing
  library, and the projects' readers differ in what they accept.
