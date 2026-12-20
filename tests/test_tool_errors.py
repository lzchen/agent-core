"""Each expected kind of failure declares its own public name where it is defined (`tool_error`);
the handler reports that name. An error with no name is a bug, and is never reported as the user's
mistake."""

import pytest

from agent_core.errors import InputError
from agent_core.tool_errors import friendly_errors


class Named(Exception):
    tool_error = "something_expected"


def test_an_error_that_declares_a_name_is_reported_under_that_name():
    @friendly_errors
    def tool():
        raise Named("the reason, in words")
    assert tool() == {"error": "something_expected", "message": "the reason, in words"}


def test_bad_input_is_a_bad_request():
    @friendly_errors
    def tool():
        raise InputError("count must be 1 or more, got 0")
    assert InputError.tool_error == "bad_request" and issubclass(InputError, ValueError)
    assert tool() == {"error": "bad_request", "message": "count must be 1 or more, got 0"}


@pytest.mark.parametrize("bug", [KeyError("missing"), ValueError("not a number"), RuntimeError("anything"),
                                 ZeroDivisionError("division by zero"), AttributeError("no such field")])
def test_an_error_with_no_name_is_a_bug_whatever_its_type(bug, capsys):
    @friendly_errors
    def some_tool():
        raise bug
    result = some_tool()
    assert result["error"] == "internal_error"
    assert type(bug).__name__ in result["message"] and "bug in the agent (some_tool)" in result["message"]
    assert "not something you did" in result["message"]
    captured = capsys.readouterr()
    assert "Traceback" in captured.err and type(bug).__name__ in captured.err
    assert captured.out == ""                        # stdout is the tool channel: nothing goes there


def test_a_result_passes_through_untouched_and_the_tool_keeps_its_name_and_description():
    @friendly_errors
    def tool(x: int) -> dict:
        """What the model reads."""
        return {"x": x}
    assert tool(3) == {"x": 3} and tool(x=4) == {"x": 4}
    assert (tool.__name__, tool.__doc__) == ("tool", "What the model reads.")


def test_stopping_the_program_is_not_turned_into_a_result():
    @friendly_errors
    def tool():
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        tool()
