import os

import pytest


@pytest.fixture(autouse=True)
def isolated_home(tmp_path, monkeypatch):
    """Every test runs with the user's home pointed at a temporary folder and with no app's
    override set, so nothing a test writes can land in a real folder."""
    monkeypatch.setenv("HOME", str(tmp_path))
    for name in list(os.environ):
        if name.endswith("_AGENT_HOME"):
            monkeypatch.delenv(name)
    yield tmp_path
