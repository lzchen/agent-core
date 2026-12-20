# Working principles

The working rules shared by every project that uses this package. A project's own `CLAUDE.md`
adds its domain rules and hard limits on top; it never loosens these. A rule that only some
projects want does not belong here.

The user reviews at the level of boundaries, contracts and behavior, not line by line. Work so
that review stays possible.

1. **Plan first, then wait.** For any non-trivial task, propose a plan (files touched, components
   affected, risks) and wait for approval before writing code. Every plan and step summary starts
   with the project tree, marked: unmarked = unchanged, `+` = added, `~` = changed,
   `(planned)` = later.
2. **Stay in scope.** One step at a time, in small, focused commits, pushed once approved. No
   unrequested refactors, new dependencies or new abstractions: ask first.
3. **Tests are the spec.** For a behavior change, write or update the test first. Never delete,
   skip or weaken a test (looser assertion, wider tolerance, removed case) without flagging it
   explicitly in the step summary. Don't mock the logic under test: fake only the outside world
   (the network, other services, the clock).
4. **Fail loudly.** No bare `except`, no `except Exception` that hides a failure, no invented
   defaults or fallbacks for missing data. Raise, or return an explicit error that names what is
   missing. A confident wrong answer is worse than an error.
5. **Guarantees live in code, not prompts.** Anything that must always or never happen is a code
   path with a test that proves it, never only an instruction to a model. Record each guarantee
   in `ARCHITECTURE.md` under Invariants, with where it is enforced and the test.
6. **Never commit secrets or personal data.** No keys, tokens or `.env` files, nothing from the
   app's local folder, no real names, addresses, account details or figures. Fixtures and
   examples are always made up. Each project lists what counts as personal data for it.
7. **Keys come from the environment.** Never ask the user to paste a key into chat, and never
   write one to a file in the repository.
8. **Keep the docs current.** A change to a component's responsibility, a contract or an
   invariant updates `ARCHITECTURE.md` in the same step, and a decision gets an ADR in
   `docs/adr/`.
9. **End every step with a short summary:** the marked project tree, what changed and why, tests
   added, changed or removed and what they prove, risks, and commands to verify by hand. The
   test run on GitHub, not the chat summary, is the record of "tests pass".
