"""What this package is allowed to be: standard library only, installed under a name no one else
can publish, importable as agent_core, with the shared principles inside it."""

import ast
import sys
from importlib import metadata, resources
from pathlib import Path

import agent_core

SOURCE = Path(agent_core.__file__).resolve().parent
MODULES = {"__init__", "paths", "clock", "errors", "tool_errors", "inputs", "tables", "snapshots"}


def imported_modules(path: Path) -> set[str]:
    """The top-level name of everything a file imports from outside its own package."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            found |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            found.add((node.module or "").split(".")[0])
    return found


def test_the_package_holds_exactly_these_modules():
    assert {p.stem for p in SOURCE.glob("*.py")} == MODULES
    assert not [p for p in SOURCE.iterdir() if p.is_dir() and p.name != "__pycache__"]


def test_every_import_is_from_the_standard_library():
    for path in SOURCE.glob("*.py"):
        outside = imported_modules(path) - set(sys.stdlib_module_names)
        assert not outside, (path.name, outside)


def test_the_installed_package_has_this_name_and_no_dependencies():
    assert metadata.metadata("lzchen-agent-core")["Name"] == "lzchen-agent-core"
    assert not metadata.requires("lzchen-agent-core")


def test_the_principles_ship_inside_the_package():
    text = (resources.files("agent_core") / "PRINCIPLES.md").read_text()
    rules = [line for line in text.splitlines() if line[:1].isdigit()]
    assert len(rules) == 9 and rules[0].startswith("1. **Plan first")
