"""Error types every component shares."""


class InputError(ValueError):
    """The request can't be done as asked: an id that doesn't exist, a number out of range. The
    message is written for the user.

    Tools report this as "bad_request". Any other exception without a name is a bug and is
    reported as one: a programming mistake must never look like the user's mistake."""

    tool_error = "bad_request"
