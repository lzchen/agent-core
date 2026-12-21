# Architecture

One package, `agent_core` (installed as `lzchen-agent-core`), with seven modules that do not know
what any app is for. Projects depend on it at a pinned version tag.

## Modules

| Module | Responsible for | Must never |
|---|---|---|
| `paths.py` | The local folder of an app named by a setting (`Home`): the root, its override variable, and four private folders. `move_once` for a file whose location changed. | Know a particular app's name. Overwrite a file. |
| `clock.py` | The date and the time, read in one place. | Be bypassed: code reads the date through the module so a test can set it. |
| `errors.py` | `InputError`, the user's mistake, named `bad_request`. | Hold an error type that belongs to one project. |
| `tool_errors.py` | `friendly_errors`: turns a tool's failure into `{"error", "message"}`. | Report an unnamed error as the user's mistake. Write to stdout. Know an error type by name. |
| `inputs.py` | Checks on what a tool is given: `check_number` (a number and its bounds), `day` (a real date), `month`, `text` (words on one line). The last three return the value they checked. | Change a value into one the user didn't give: nothing is rounded, guessed or defaulted. Hold a check that only one project's domain needs. |
| `tables.py` | `markdown_table`; `money` (to the cent), `usd` (whole dollars), `pct`: the same text for the same values. | Show an unknown value as a number. |
| `snapshots.py` | What a tool server shows, saved and compared: `discover_servers`, `read_server` (the interface and the text a model reads), `check` (fails with the lines that differ), `write`, `refuse_arguments`. Used by a project's tests. | Start a server or import a client library: the project hands in the session. Overwrite a snapshot unless told to. |
| `PRINCIPLES.md` | The working rules every project shares. Ships inside the package. | Hold a rule only some projects want. |

Nothing in the package imports anything outside the standard library, and no module imports a
project that uses it.

## Invariants

| # | Guarantee | Enforced in | Proved by |
|---|---|---|---|
| 1 | The package imports only the standard library and declares no dependencies. | `pyproject.toml`, `src/agent_core/` | `test_boundaries.py::test_every_import_is_from_the_standard_library`, `::test_the_installed_package_has_this_name_and_no_dependencies` |
| 2 | The package is exactly the seven modules: nothing else is added without a decision. | `src/agent_core/` | `test_boundaries.py::test_the_package_holds_exactly_these_modules` |
| 3 | An app's folder and override variable come only from its name; one app's override never moves another's folder. | `paths.Home` | `test_paths.py::test_the_folder_and_its_override_come_from_the_app_name`, `::test_one_apps_override_does_not_move_another_app` |
| 4 | An app name that is not lowercase words joined by hyphens is refused, so a name can never reach outside the user's home. | `paths.Home.__post_init__` | `test_paths.py::test_a_name_that_is_not_lowercase_words_joined_by_hyphens_is_refused` |
| 5 | The root and its four folders are created readable by the user only, and one left open is closed. A folder that can't be made private is an error, never used as it is. | `paths._private` | `test_paths.py::test_each_part_is_a_private_folder_under_the_root`, `::test_a_folder_that_was_left_open_is_made_private`, `::test_a_folder_that_cannot_be_made_private_is_an_error` |
| 6 | `move_once` never overwrites: if both files exist it refuses and changes nothing. | `paths.move_once` | `test_paths.py::test_move_once_refuses_when_both_exist_and_overwrites_nothing` |
| 7 | An error with no `tool_error` name is reported as a bug (`internal_error`), never as the user's mistake, and its traceback goes to stderr, never stdout. | `tool_errors.friendly_errors` | `test_tool_errors.py::test_an_error_with_no_name_is_a_bug_whatever_its_type` |
| 8 | A number that is not finite, not a number, or outside its bounds is refused as `bad_request`; nothing is rounded or replaced. | `inputs.check_number` | `test_inputs.py` |
| 12 | A date, a month or a piece of text that is not written as asked is refused as `bad_request`, naming it; what is returned is the value that was given, never another one: a date or a month is read as written, and text keeps its words in their order, joined onto one line with a single space between them. | `inputs.day`, `inputs.month`, `inputs.text` | `test_inputs.py` |
| 13 | A snapshot check passes only when what the server shows equals what was saved; a missing snapshot or any difference fails, naming the file, the lines that differ and the command that accepts a deliberate change. A server with no tools, or a tool with no name or description, is an error, never a snapshot. | `snapshots.check`, `snapshots.read_server` | `test_snapshots.py::test_any_difference_at_all_fails`, `::test_a_missing_snapshot_fails_and_says_how_to_make_one`, `::test_a_difference_fails_and_shows_the_lines_that_changed`, `::test_a_tool_with_no_name_or_no_description_is_an_error_not_a_snapshot` |
| 14 | A snapshot is never overwritten unless the caller says `replace=True`, and a script that rewrites snapshots stops before writing if it was given any argument. | `snapshots.write`, `snapshots.refuse_arguments` | `test_snapshots.py::test_writing_without_replace_never_overwrites`, `::test_replace_must_be_said_out_loud`, `::test_an_updater_given_an_argument_stops_before_writing` |
| 9 | No test can write to a real home folder. | `tests/conftest.py::isolated_home` | `test_paths.py::test_the_default_is_a_private_folder_in_the_users_home` |
| 10 | No tracked file and no commit message holds a project name outside the made-up list, an email address, a key or a personal path; every commit is made under a no-reply address. | `tests/test_privacy.py::findings` | `test_privacy.py` (the scan, and one case per kind proving the scanner catches it) |
| 11 | The principles file is inside the built package. | `src/agent_core/PRINCIPLES.md` | `test_boundaries.py::test_the_principles_ship_inside_the_package`; the wheel check in `.github/workflows/tests.yml` |

## Known gaps

- Invariant 5 says nothing where the system has no such permissions at all and setting them
  does not fail: there the folder is used, and is only as private as that system makes it.
- `check_number` called without `what` gives a message with a hole in it ("x must be , got 5").
- `snapshots.read_server` relies on the names a client session gives things (`name`, `description`,
  `input_schema`, `instructions`) without importing the library that defines them. If that library
  renames one, a project's test fails with an attribute error, not a clear message.
- Invariant 10 catches patterns, not meaning: wording that describes what a project does is
  kept out by the rules in `CLAUDE.md` and by review.
