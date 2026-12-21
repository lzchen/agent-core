"""Where an app keeps its local files. The app's name is a setting: Home("demo-agent") is
~/.demo-agent, or the folder DEMO_AGENT_HOME names. One root, split by who owns a file and whether
it is safe to delete:

    config/  the user's choices                         (the app writes only on request)
    state/   the app's bookkeeping needed for correctness (don't delete)
    cache/   downloaded or derived data, safe to delete at any time
    data/    history worth keeping

Every folder is created when first asked for, readable by the user only; one that can't be made
private is an error. No other code builds these paths itself.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

_NAME = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")


class LayoutConflict(RuntimeError):
    """A file exists at both its old and its new location: we won't guess which one is current."""


def _private(path: Path) -> Path:
    """Create the folder if needed and keep it readable by the user only. A folder that can't be
    made private is an error: nothing is written to one that others could read."""
    path.mkdir(parents=True, exist_ok=True)
    if path.stat().st_mode & 0o777 != 0o700:
        path.chmod(0o700)
    return path


@dataclass(frozen=True)
class Home:
    """The local folder of one app, named by `app`: lowercase words joined by hyphens."""

    app: str

    def __post_init__(self) -> None:
        if not isinstance(self.app, str) or not _NAME.fullmatch(self.app):
            raise ValueError(f"app name must be lowercase words joined by hyphens, like 'demo-agent', "
                             f"got {self.app!r}")

    @property
    def dir_name(self) -> str:
        """The folder's name in the user's home, e.g. ".demo-agent"."""
        return f".{self.app}"

    @property
    def env_var(self) -> str:
        """The environment variable that moves the folder, e.g. "DEMO_AGENT_HOME"."""
        return self.app.upper().replace("-", "_") + "_HOME"

    def state_dir(self) -> Path:
        """The root folder, created (mode 700) if needed."""
        configured = os.environ.get(self.env_var)
        return _private(Path(configured).expanduser() if configured else Path.home() / self.dir_name)

    def config_dir(self) -> Path:
        return _private(self.state_dir() / "config")

    def state_subdir(self) -> Path:
        return _private(self.state_dir() / "state")

    def cache_dir(self) -> Path:
        return _private(self.state_dir() / "cache")

    def data_dir(self) -> Path:
        return _private(self.state_dir() / "data")


def move_once(old: Path, new: Path) -> str | None:
    """Move a file from its old location to its new one, once. Returns a note saying so (None when
    there was nothing to move). Refuses, overwriting nothing, if both exist."""
    if not old.exists():
        return None
    if new.exists():
        raise LayoutConflict(f"Both {old} and {new} exist. Keep the one you want, delete the other, "
                             "and try again.")
    new.parent.mkdir(parents=True, exist_ok=True)
    old.replace(new)
    return f"moved from {old} to {new}"
