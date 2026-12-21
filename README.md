# agent-core

Plumbing shared by small local agents, so each one stops carrying its own copy. Standard library
only; no domain logic.

| Module | What it gives |
|---|---|
| `agent_core.paths` | `Home("demo-agent")`: the app's local folder (`~/.demo-agent`, or where `DEMO_AGENT_HOME` says) with private `config/`, `state/`, `cache/` and `data/` folders; `move_once` |
| `agent_core.clock` | `today()`, `now_iso()`: the date and time in one place, so tests can set them |
| `agent_core.errors` | `InputError`: a request that can't be done as asked |
| `agent_core.tool_errors` | `friendly_errors`: a named error is reported by name, anything else as a bug |
| `agent_core.inputs` | `check_number`, `day`, `month`, `text`: refuse what a tool can't use, by name |
| `agent_core.tables` | `markdown_table`, `money`, `usd`, `pct` |
| `agent_core.snapshots` | `discover_servers`, `read_server`, `check`, `write`, `refuse_arguments`: pin what a tool server shows, for a project's tests |

`src/agent_core/PRINCIPLES.md` holds the working rules the projects share.

## Using it

Depend on a version tag, so a change arrives only when the pin is moved:

```toml
[project]
dependencies = ["lzchen-agent-core==0.3.0"]

[tool.uv.sources]
lzchen-agent-core = { git = "https://github.com/lzchen/agent-core", tag = "v0.3.0" }
```

```python
from agent_core.paths import Home

home = Home("demo-agent")
settings = home.config_dir() / "settings.json"
```

## Developing

```bash
uv sync
uv run pytest -rs
```

See `ARCHITECTURE.md` and `docs/adr/`.
