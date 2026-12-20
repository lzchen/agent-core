"""This repository is public. Nothing in it may name a private project, a person or a key.

`findings` is the scanner. It is run over every tracked file, every commit message and every
commit's author, and the cases below prove that it catches each kind of thing it is meant to.

A project name is checked against a short list of made-up names (an allowlist), so this file never
has to spell out a real one. The examples a check must catch are built from pieces, so that this
file passes its own scan.
"""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Made-up names used in examples, plus the owner prefix of this package's installable name.
MADE_UP = {"demo", "sample", "other", "name", "lzchen"}
OWN_PACKAGE = {"agent"}                                    # agent_core, this package
NO_REPLY = {"noreply@anthropic.com", "noreply@github.com"}
NO_REPLY_DOMAIN = "@users.noreply.github.com"

PROJECT_NAMES = [
    (re.compile(r"(?<![a-z0-9])([a-z0-9]+)-agent(?![a-z0-9])", re.I), MADE_UP),
    (re.compile(r"(?<![a-z0-9])([a-z0-9]+)_agent_home(?![a-z0-9])", re.I), MADE_UP),
    (re.compile(r"(?<![a-z0-9])([a-z0-9]+)_core(?![a-z0-9])", re.I), OWN_PACKAGE),
]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}(?![\w-])", re.I)
KEYS = re.compile(r"gh[pousr]_[A-Za-z0-9]{36}|github_pat_\w{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}"
                  r"|xox[abprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
PERSONAL_PATH = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+")


def allowed_email(address: str) -> bool:
    address = address.lower()
    return address in NO_REPLY or address.endswith(NO_REPLY_DOMAIN)


def findings(text: str) -> list[str]:
    """Everything in a text that must not be published, each with what kind of thing it is."""
    found = []
    for pattern, allowed in PROJECT_NAMES:
        found += [f"project name: {m.group(0)}" for m in pattern.finditer(text)
                  if m.group(1).lower() not in allowed]
    found += [f"email address: {m.group(0)}" for m in EMAIL.finditer(text) if not allowed_email(m.group(0))]
    found += [f"key: {m.group(0)[:8]}..." for m in KEYS.finditer(text)]
    found += [f"personal path: {m.group(0)}" for m in PERSONAL_PATH.finditer(text)]
    return found


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def test_no_tracked_file_names_a_private_project_a_person_or_a_key():
    files = git("ls-files").split()
    assert files, "git lists no files: the scan would prove nothing"
    problems = {name: found for name in files if (found := findings((ROOT / name).read_text()))}
    assert not problems, problems


def test_no_commit_message_does_either():
    assert not findings(git("log", "--format=%B"))


def test_every_commit_is_made_under_a_no_reply_address():
    addresses = set(git("log", "--format=%ae%n%ce").split())
    assert addresses, "git lists no commits: the check would prove nothing"
    assert not {a for a in addresses if not allowed_email(a)}


SOMEONE = "someone" + "@" + "example.org"


@pytest.mark.parametrize("text, kind", [
    ("the " + "zebra" + "-agent repository", "project name"),
    ("files live in ~/." + "zebra" + "-agent/config", "project name"),
    ("set " + "ZEBRA" + "_AGENT_HOME to move it", "project name"),
    ("from " + "zebra" + "_core import paths", "project name"),
    ("write to " + SOMEONE, "email address"),
    ("token " + "gh" + "p_" + "a" * 36, "key"),
    ("AK" + "IA" + "A" * 16, "key"),
    ("-----BEGIN " + "RSA PRIVATE KEY-----", "key"),
    ("saved in /" + "home/" + "someone/notes", "personal path"),
    ("saved in /" + "Users/" + "someone/notes", "personal path"),
])
def test_the_scanner_catches_each_kind(text, kind):
    assert [f for f in findings(text) if f.startswith(kind)], (text, findings(text))


@pytest.mark.parametrize("text", [
    "Home('demo-agent') keeps its files in ~/.demo-agent, or where DEMO_AGENT_HOME says",
    "pip name lzchen-agent-core, import name agent_core",
    "uses: actions/checkout@v4",
    "Co-Authored-By: Someone <noreply@anthropic.com>",
    "12345+someone@users.noreply.github.com",
])
def test_the_scanner_lets_made_up_names_and_no_reply_addresses_through(text):
    assert findings(text) == []
