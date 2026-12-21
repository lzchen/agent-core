"""Snapshots of what a server shows: what is read from it, how a difference is reported, and what
may be written. The server is the outside world, so a made-up session stands in for it."""

import asyncio
import json
from types import SimpleNamespace as Obj

import pytest

from agent_core.snapshots import (SnapshotMismatch, check, discover_servers, read_server, refuse_arguments,
                                  write)

UPDATE = "run the updater"


class Session:
    """What a connected client offers: the tools, the prompts, and one prompt filled in."""

    def __init__(self, tools, prompts=()):
        self.tools, self.prompts = list(tools), list(prompts)

    async def list_tools(self):
        return Obj(tools=self.tools)

    async def list_prompts(self):
        return Obj(prompts=self.prompts)

    async def get_prompt(self, name, arguments):
        return Obj(messages=[Obj(content=Obj(text=f"{name} with {sorted(arguments.items())}"))])


def tool(name, description, schema=None):
    return Obj(name=name, description=description, input_schema=schema or {"type": "object"})


def prompt(name, description, *arguments):
    return Obj(name=name, description=description, arguments=[Obj(name=a) for a in arguments] or None)


SESSION = Session([tool("list_items", "Lists the items."), tool("count_items", "Counts them.", {"type": "object", "required": ["kind"]})],
                  [prompt("review", "Review one item.", "item"), prompt("daily", "The daily look.")])
INIT = Obj(instructions="Be exact.")


def test_the_servers_are_found_from_each_projects_scripts(tmp_path):
    for folder, scripts in [("items", 'demo-agent-items = "demo_items.server:main"\n'),
                            ("counts", 'demo-agent-counts = "demo_counts.server:main"\ndemo-counts-cli = "demo_counts.cli:run"\n'),
                            ("empty", "")]:
        (tmp_path / "mcp" / folder).mkdir(parents=True)
        body = f'[project]\nname = "x"\n\n[project.scripts]\n{scripts}\n[tool.other]\nnot-a-script = "a.b:c"\n'
        (tmp_path / "mcp" / folder / "pyproject.toml").write_text(body if scripts else '[project]\nname = "x"\n')
    assert discover_servers(tmp_path) == [("counts", "demo-agent-counts", "demo_counts.server:main"),
                                          ("counts", "demo-counts-cli", "demo_counts.cli:run"),
                                          ("items", "demo-agent-items", "demo_items.server:main")]


def test_the_interface_is_every_tools_schema_and_every_prompts_arguments():
    seen = asyncio.run(read_server(SESSION, INIT))
    assert seen["interface"] == {"tools": {"count_items": {"type": "object", "required": ["kind"]},
                                           "list_items": {"type": "object"}},
                                 "prompts": [["daily", []], ["review", ["item"]]]}


def test_the_model_text_is_the_instructions_each_description_and_each_prompt_filled_in():
    seen = asyncio.run(read_server(SESSION, INIT))
    assert seen["model_text"] == {
        "instructions": "Be exact.",
        "tools": {"count_items": "Counts them.", "list_items": "Lists the items."},
        "prompts": {"daily": {"description": "The daily look.", "messages": ["daily with []"]},
                    "review": {"description": "Review one item.", "messages": ["review with [('item', '<item>')]"]}}}


def test_a_server_with_no_prompts_has_empty_prompt_parts():
    seen = asyncio.run(read_server(Session([tool("list_items", "Lists the items.")]), INIT))
    assert seen["interface"]["prompts"] == [] and seen["model_text"]["prompts"] == {}


@pytest.mark.parametrize("broken", [tool("", "Has no name."), tool("list_items", ""), tool("list_items", None)])
def test_a_tool_with_no_name_or_no_description_is_an_error_not_a_snapshot(broken):
    with pytest.raises(ValueError, match="no name|no description"):
        asyncio.run(read_server(Session([broken]), INIT))


def test_a_server_that_lists_no_tools_is_an_error():
    with pytest.raises(ValueError, match="lists no tools"):
        asyncio.run(read_server(Session([]), INIT))


def test_what_was_written_is_what_passes(tmp_path):
    seen = asyncio.run(read_server(SESSION, INIT))
    for kind in ("interface", "model_text"):
        path = tmp_path / f"items_{kind}.json"
        assert write(path, seen[kind], replace=False) is True
        check(path, seen[kind], UPDATE)
        assert path.read_text() == json.dumps(seen[kind], indent=2, sort_keys=True) + "\n"


def test_a_missing_snapshot_fails_and_says_how_to_make_one(tmp_path):
    with pytest.raises(SnapshotMismatch, match="(?s)no snapshot .*items.json.*run the updater"):
        check(tmp_path / "items.json", {"tools": {}}, UPDATE)


def test_a_difference_fails_and_shows_the_lines_that_changed(tmp_path):
    path = tmp_path / "items_text.json"
    write(path, {"instructions": "Be exact.", "tools": {"list_items": "Lists the items.\nNewest first."}}, replace=False)
    with pytest.raises(SnapshotMismatch) as err:
        check(path, {"instructions": "Be exact.", "tools": {"list_items": "Lists the items.\nOldest first."}}, UPDATE)
    message = str(err.value)
    assert "items_text.json" in message and UPDATE in message
    assert "-Newest first." in message and "+Oldest first." in message          # one line each, not one long string
    assert "Be exact." not in message.split("--- snapshot")[0]


@pytest.mark.parametrize("current", [{"tools": {"a": 1, "b": 2}}, {"tools": {}}, {"tools": {"a": 2}}, {"tools": {"a": "1"}}])
def test_any_difference_at_all_fails(tmp_path, current):
    path = tmp_path / "items.json"
    write(path, {"tools": {"a": 1}}, replace=False)
    with pytest.raises(SnapshotMismatch):
        check(path, current, UPDATE)


def test_an_assertion_is_what_a_mismatch_is():
    assert issubclass(SnapshotMismatch, AssertionError)


def test_writing_without_replace_never_overwrites(tmp_path):
    path = tmp_path / "items.json"
    write(path, {"tools": {"a": 1}}, replace=False)
    assert write(path, {"tools": {"a": 2}}, replace=False) is False
    assert json.loads(path.read_text()) == {"tools": {"a": 1}}
    assert write(path, {"tools": {"a": 2}}, replace=True) is True
    assert json.loads(path.read_text()) == {"tools": {"a": 2}}


def test_replace_must_be_said_out_loud(tmp_path):
    with pytest.raises(TypeError):
        write(tmp_path / "items.json", {})


@pytest.mark.parametrize("argv", [["update.py", "--help"], ["update.py", "items", "-n"]])
def test_an_updater_given_an_argument_stops_before_writing(argv):
    with pytest.raises(SystemExit) as err:
        refuse_arguments(argv, "How to use it.")
    message = str(err.value)
    assert "takes no arguments" in message and "nothing was written" in message
    assert " ".join(argv[1:]) in message and "How to use it." in message


def test_an_updater_given_no_argument_goes_on():
    assert refuse_arguments(["update.py"], "How to use it.") is None
