"""Snapshots of what a server shows, so that it changes only on purpose.

A tool server shows two things: its interface (tool names, input schemas, prompt names and their
arguments) and the text a model reads from it (its instructions, each tool's description, each
prompt filled in). A project saves both as JSON files beside its tests, and a test fails when
what the server shows is no longer what was saved.

This module never starts a server and never imports a client library. The project opens the
connection, in its own test, and hands in the session; everything here works on what the
session returns.

    seen = await read_server(session, init)
    check(folder / "items_tools_snapshot.json", seen["interface"], UPDATE_COMMAND)
    check(folder / "items_model_text_snapshot.json", seen["model_text"], UPDATE_COMMAND)
"""

import difflib
import json
import re
from pathlib import Path

_SCRIPTS = re.compile(r"^\[project\.scripts\]\n((?:[^\[\n].*\n?)*)", re.MULTILINE)
_SCRIPT = re.compile(r'\s*([\w.-]+)\s*=\s*"([\w.]+):(\w+)"')


class SnapshotMismatch(AssertionError):
    """What the server shows is not what was saved, or nothing was saved yet."""


def discover_servers(root: Path, pattern: str = "mcp/*/pyproject.toml") -> list[tuple[str, str, str]]:
    """(folder, command, "module:function") for every command a project under `root` declares
    in `[project.scripts]`, in order of folder. A project that declares none adds nothing."""
    found = []
    for pyproject in sorted(Path(root).glob(pattern)):
        scripts = _SCRIPTS.search(pyproject.read_text())
        for line in (scripts.group(1).splitlines() if scripts else []):
            script = _SCRIPT.match(line)
            if script:
                found.append((pyproject.parent.name, script.group(1), f"{script.group(2)}:{script.group(3)}"))
    return found


async def read_server(session, init) -> dict:
    """What a connected server shows: {"interface": ..., "model_text": ...}.

    `session` is the connected client session and `init` what its `initialize()` returned. A
    server that lists no tools, or a tool with no name or no description, is an error: there is
    nothing true to save. Each prompt is filled in with `<name>` for every argument."""
    tools = sorted((await session.list_tools()).tools, key=lambda t: t.name or "")
    if not tools:
        raise ValueError("the server started but lists no tools")
    for t in tools:
        if not t.name:
            raise ValueError("a tool has no name")
        if not t.description:
            raise ValueError(f"the tool {t.name} has no description")
    prompts = sorted((await session.list_prompts()).prompts, key=lambda p: p.name)
    filled = {}
    for p in prompts:
        arguments = {a.name: f"<{a.name}>" for a in (p.arguments or [])}
        got = await session.get_prompt(p.name, arguments)
        filled[p.name] = {"description": p.description, "messages": [m.content.text for m in got.messages]}
    return {"interface": {"tools": {t.name: t.input_schema for t in tools},
                          "prompts": [[p.name, [a.name for a in (p.arguments or [])]] for p in prompts]},
            "model_text": {"instructions": init.instructions,
                           "tools": {t.name: t.description for t in tools},
                           "prompts": filled}}


def check(path: Path, current, update_command: str) -> None:
    """Pass only if `current` equals what is saved at `path`. Otherwise raise SnapshotMismatch
    with the lines that differ and the command that accepts a deliberate change."""
    path = Path(path)
    if not path.exists():
        raise SnapshotMismatch(f"no snapshot at {path.name} yet. To make one, run:\n  {update_command}")
    saved = json.loads(path.read_text())
    if current == saved:
        return
    diff = "\n".join(difflib.unified_diff(_lines(saved), _lines(current), "snapshot", "server", lineterm=""))
    raise SnapshotMismatch(f"What the server shows no longer matches {path.name}. If this is deliberate, run:\n"
                           f"  {update_command}\nand show the diff.\n\n{diff}")


def _lines(value) -> list[str]:
    """JSON with each line of a long text on its own line, so a diff shows the line that changed."""
    return json.dumps(value, indent=1, sort_keys=True).replace("\\n", "\n").splitlines()


def write(path: Path, current, *, replace: bool) -> bool:
    """Save `current` at `path`; True if the file was written. With `replace=False` an existing
    snapshot is left exactly as it is and False is returned."""
    path = Path(path)
    if path.exists() and not replace:
        return False
    path.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n")
    return True


def refuse_arguments(argv: list[str], usage: str = "") -> None:
    """For a script that rewrites snapshots: stop, before anything is written, if it was given
    any argument. A mistyped or exploratory call (`--help`) must never change a file."""
    if len(argv) > 1:
        raise SystemExit(f"{Path(argv[0]).name} takes no arguments (got {' '.join(argv[1:])}); "
                         f"nothing was written.\n{usage}")
