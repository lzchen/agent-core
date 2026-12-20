"""Turn a tool's failure into a small named error the chat model can explain to the user.

An EXPECTED kind of failure declares its public name where it is defined, as a class attribute:

    class NotConnectedError(RuntimeError):
        tool_error = "not_configured"

`friendly_errors` reports that name and the error's message. An exception with no `tool_error` was
not expected by anyone: it is a bug in the agent, reported as "internal_error" and never as the
user's mistake, with its traceback on stderr (stdout is the tool channel).

This module knows no error type by name, so a project adds its own kinds of failure without
touching anything shared.
"""

from __future__ import annotations

import functools
import sys
import traceback


def friendly_errors(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001 - nothing is hidden: named errors are reported by name, the rest as bugs
            name = getattr(exc, "tool_error", None)
            if name:
                return {"error": name, "message": str(exc)}
            traceback.print_exc(file=sys.stderr)
            return {"error": "internal_error",
                    "message": (f"{type(exc).__name__}: {exc}. This is a bug in the agent ({fn.__name__}), not "
                                "something you did: changing the request won't fix it.")}
    return wrapper
