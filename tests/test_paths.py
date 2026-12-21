"""The local folder of an app. The app's name is a setting: Home("demo-agent") keeps its files in
~/.demo-agent, or wherever DEMO_AGENT_HOME says. One root, four private folders under it."""

import stat
from pathlib import Path

import pytest

from agent_core import paths
from agent_core.paths import Home

PARTS = ["config_dir", "state_subdir", "cache_dir", "data_dir"]
FOLDER = {"config_dir": "config", "state_subdir": "state", "cache_dir": "cache", "data_dir": "data"}


def mode(path):
    return stat.S_IMODE(path.stat().st_mode)


@pytest.mark.parametrize("app, folder, variable", [("demo-agent", ".demo-agent", "DEMO_AGENT_HOME"),
                                                   ("sample-agent", ".sample-agent", "SAMPLE_AGENT_HOME"),
                                                   ("notes2", ".notes2", "NOTES2_HOME")])
def test_the_folder_and_its_override_come_from_the_app_name(app, folder, variable):
    home = Home(app)
    assert (home.app, home.dir_name, home.env_var) == (app, folder, variable)


@pytest.mark.parametrize("app", ["demo-agent", "sample-agent"])
def test_the_default_is_a_private_folder_in_the_users_home(isolated_home, app):
    d = Home(app).state_dir()
    assert d == isolated_home / f".{app}" and d.is_dir()
    assert mode(d) == 0o700


def test_the_override_moves_the_folder_and_the_default_is_not_created(isolated_home, monkeypatch):
    monkeypatch.setenv("DEMO_AGENT_HOME", str(isolated_home / "custom"))
    assert Home("demo-agent").state_dir() == isolated_home / "custom"
    assert (isolated_home / "custom").is_dir() and not (isolated_home / ".demo-agent").exists()


def test_one_apps_override_does_not_move_another_app(isolated_home, monkeypatch):
    monkeypatch.setenv("DEMO_AGENT_HOME", str(isolated_home / "custom"))
    assert Home("sample-agent").state_dir() == isolated_home / ".sample-agent"


def test_an_override_may_start_with_the_users_home(isolated_home, monkeypatch):
    monkeypatch.setenv("DEMO_AGENT_HOME", "~/elsewhere")
    assert Home("demo-agent").state_dir() == isolated_home / "elsewhere"


def test_an_empty_override_means_the_default(isolated_home, monkeypatch):
    monkeypatch.setenv("DEMO_AGENT_HOME", "")
    assert Home("demo-agent").state_dir() == isolated_home / ".demo-agent"


@pytest.mark.parametrize("app", ["", "Demo-Agent", "demo agent", "demo_agent", "-demo", "demo-", "demo--agent",
                                 "2demo", "../demo", "demo/agent", ".demo", None, 7])
def test_a_name_that_is_not_lowercase_words_joined_by_hyphens_is_refused(app):
    with pytest.raises(ValueError, match="app name"):
        Home(app)


def test_two_homes_with_the_same_name_are_equal_and_a_home_cannot_be_renamed():
    home = Home("demo-agent")
    assert home == Home("demo-agent") and home != Home("sample-agent")
    with pytest.raises(AttributeError):
        home.app = "sample-agent"


@pytest.mark.parametrize("part", PARTS)
def test_each_part_is_a_private_folder_under_the_root(isolated_home, part):
    d = getattr(Home("demo-agent"), part)()
    assert d == isolated_home / ".demo-agent" / FOLDER[part] and d.is_dir()
    assert mode(d) == 0o700


def test_a_folder_that_was_left_open_is_made_private(isolated_home):
    (isolated_home / ".demo-agent" / "config").mkdir(parents=True, mode=0o755)
    assert mode(Home("demo-agent").config_dir()) == 0o700


def test_a_folder_that_cannot_be_made_private_is_an_error(isolated_home, monkeypatch):
    def refuse(self, mode):                          # a disk that has no permissions to set
        raise PermissionError(f"cannot change the mode of {self}")
    monkeypatch.setattr(Path, "chmod", refuse)
    with pytest.raises(OSError, match="cannot change the mode"):
        Home("demo-agent").config_dir()


def test_a_folder_that_is_already_private_is_left_alone(isolated_home, monkeypatch):
    private = Home("demo-agent").config_dir()
    monkeypatch.setattr(Path, "chmod", lambda self, mode: pytest.fail("the mode was set again"))
    assert Home("demo-agent").config_dir() == private


def test_move_once_moves_the_old_file_and_says_so(isolated_home):
    home = Home("demo-agent")
    old, new = home.state_dir() / "settings.json", home.config_dir() / "settings.json"
    old.write_text('{"limit": 60}')
    note = paths.move_once(old, new)
    assert not old.exists() and new.read_text() == '{"limit": 60}'
    assert "moved from" in note and str(old) in note and str(new) in note


def test_move_once_does_nothing_without_an_old_file(isolated_home):
    home = Home("demo-agent")
    assert paths.move_once(home.state_dir() / "settings.json", home.config_dir() / "settings.json") is None


def test_move_once_creates_the_new_files_folder(isolated_home):
    old, new = isolated_home / "settings.json", isolated_home / "a" / "b" / "settings.json"
    old.write_text("x")
    paths.move_once(old, new)
    assert new.read_text() == "x"


def test_move_once_refuses_when_both_exist_and_overwrites_nothing(isolated_home):
    home = Home("demo-agent")
    old, new = home.state_dir() / "settings.json", home.config_dir() / "settings.json"
    old.write_text("old")
    new.write_text("new")
    with pytest.raises(paths.LayoutConflict) as err:
        paths.move_once(old, new)
    assert str(old) in str(err.value) and str(new) in str(err.value)
    assert old.read_text() == "old" and new.read_text() == "new"
