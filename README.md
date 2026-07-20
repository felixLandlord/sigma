<p align="center">
  <img src="assets/sigma-header.svg" alt="Sigma — a minimalist Python coding-agent harness" width="100%" />
</p>

<p align="center">
  <strong>A small, A minimalist coding-agent harness.</strong>
</p>

---

## What is Sigma?

**Sigma is a coding agent that lives in your terminal.** You ask it to explain a repo, add tests, or fix a stack trace; it can read and edit files, run shell commands, and keep a durable session history while streaming what it is doing.

The codebase is a small harness you can study end-to-end: provider adapters, an agent loop, a stateful harness, coding tools, sessions, a Textual TUI, and an extension API.

Requires **Python 3.12+**. License: Apache-2.0.

---

## Screenshots

<p align="center">
  <img src="screenshots/interface1.png" alt="Sigma interactive TUI — session sidebar, tools, and streaming reply" width="100%" />
</p>
<p align="center"><sub>Interactive session — sidebar, tools, skills, and streaming replies</sub></p>

<p align="center">
  <img src="screenshots/interface2.png" alt="Sigma TUI writing a file and explaining the result" width="100%" />
</p>
<p align="center"><sub>Tools in action — read, write, and explain in one turn</sub></p>

<p align="center">
  <img src="screenshots/model_options_selector.png" alt="Sigma model picker" width="48%" />
  &nbsp;
  <img src="screenshots/at-command.png" alt="Sigma @ file autocomplete" width="48%" />
</p>
<p align="center"><sub>Model picker · <code>@</code> file autocomplete</sub></p>

---

## Quickstart

Install from GitHub with [`uv`](https://docs.astral.sh/uv/):

```bash
uv tool install git+https://github.com/felixLandlord/sigma
```

Or work from a local checkout:

```bash
git clone https://github.com/felixLandlord/sigma
cd sigma
uv sync
export OPENAI_API_KEY=...   # or configure another provider
uv run sigma setup          # writes ~/.sigma/providers.json from the catalog
uv run sigma                # interactive TUI
uv run sigma -p "summarize this repo"   # one-shot print mode
```

```bash
sigma "fix the flaky test"              # TUI with an initial prompt
sigma -p "list top-level files" -o json # structured print output
sigma --provider anthropic -m claude-sonnet-4-5
sigma --resume <session-id>
```

Upgrade a tool install by reinstalling from GitHub:

```bash
uv tool install --force git+https://github.com/felixLandlord/sigma
```

---

## Features

| Area | What you get |
|------|----------------|
| **Modes** | Textual TUI by default; `-p` / `--prompt` for non-interactive print mode (`text`, `json`, or `transcript`) |
| **Tools** | Built-in `read`, `write`, `edit`, `bash` |
| **Sessions** | Append-only JSONL with branching (`/tree`), resume, export to HTML/JSONL |
| **Providers** | Catalog-driven (OpenAI-compatible, Anthropic, Google, Mistral, Codex, Copilot, and many gateways) |
| **Auth** | API keys via env / `credentials.json`; OAuth for Anthropic, GitHub Copilot, OpenAI Codex (`/login`, `/logout`) |
| **Skills & prompts** | Markdown skills and prompt templates under `~/.sigma` / `.sigma` / `.agents` |
| **Context** | Discovers `AGENTS.md` from user and project trees into the system prompt |
| **Thinking** | Levels `off` → `xhigh`; cycle in the TUI |
| **Compaction** | Manual `/compact` and automatic context compaction when the window fills |
| **Extensions** | Python modules with `setup(sigma)` — tools, commands, hooks, UI prompts |

---

## Architecture

Sigma is three packages with a clear stack:

```
sigma_coding   CLI, TUI, CodingSession, tools, skills, OAuth, extensions
      ↓
sigma_agent    AgentHarness, run_agent_loop, messages, session JSONL, events
      ↓
sigma_ai       ModelProvider adapters + streaming (OpenAI, Anthropic, Google, …)
```

- **`sigma_ai`** — HTTP/streaming adapters that implement `ModelProvider`. Swap providers without touching the loop.
- **`sigma_agent`** — Portable core: turn loop, tool execution, harness state (messages, cancel, steer/follow-up queues), Pi-compatible event shapes.
- **`sigma_coding`** — The product: coding tools, system prompt, session manager, slash commands, Textual UI, print renderers, catalog, extensions.

**Flow:** the CLI builds a `CodingSession`, which wraps an `AgentHarness`. Each prompt runs `run_agent_loop`, which streams provider events, executes tools, and emits agent events (`agent_start` / `turn_*` / `message_*` / `tool_execution_*`). The TUI and print renderers subscribe to those events.

```python
from sigma_agent import AgentHarness, AgentHarnessConfig
from sigma_coding.tools import create_coding_tools

# harness = AgentHarness(AgentHarnessConfig(
#     provider=provider, model="gpt-5.4",
#     system="You are Sigma.", tools=create_coding_tools(cwd="."),
# ))
# async for event in harness.prompt("Refactor foo.py"):
#     ...
```

Higher-level: `CodingSession.load(CodingSessionConfig(...))` then `async for event in session.prompt(...)`.

---

## Design decisions

- **Readable harness, not a black box.** Coding policy (tools, prompts, UI) stays in `sigma_coding`; `sigma_agent` stays provider-neutral.
- **Pi-compatible wire shapes.** Messages, sessions, and agent events use camelCase aliases so session JSONL and event streams stay interoperable with that ecosystem. Old Sigma-v1 JSONL is migrated on read only.
- **Catalog-driven providers.** Builtin `catalog.toml` plus optional `~/.sigma/catalog.toml` — models, base URLs, and auth kinds without hard-coding every vendor in Python.
- **Extensions are opt-in for project code.** User `~/.sigma/extensions` loads by default; project `.sigma/extensions` only with `--project-extensions` (untrusted code at startup).
- **Hooks over monkey-patches.** Extensions register tools/commands and subscribe to lifecycle events (`tool_call`, `tool_result`, `input`, agent events) instead of forking the loop.
- **Sessions are trees, not flat logs.** Parent IDs + a leaf pointer support branching and `/tree` without rewriting history.

---

## Tools

| Tool | Role |
|------|------|
| `read` | Read text (offset/limit) or images (jpg/png/gif/webp) |
| `write` | Create or overwrite a UTF-8 file |
| `edit` | Exact `oldText` → `newText` replacements |
| `bash` | Run a shell command in the session cwd (optional timeout / prefix) |

Created via `create_coding_tools(cwd=...)`.

---

## Sessions

Sessions live under `~/.sigma/sessions/` as **append-only JSONL**, indexed by `index.jsonl`.

Entry types include messages, model/thinking changes, compactations, branch summaries, labels, and leaf pointers. Branching keeps alternate leaves; `/tree` jumps the active leaf. Resume with `sigma --resume <id>` or `/resume`. Export with:

```bash
sigma export <session-id> --format html ./session.html
sigma export <session-id> --format jsonl
```

Slash commands also cover `/new`, `/session`, `/name`, `/compact`, `/export`.

---

## Extensions

An extension is a Python module that defines `setup(sigma: ExtensionAPI)`:

```python
from sigma_coding.extensions import ExtensionAPI, ToolCallHookEvent, ToolCallHookResult

def setup(sigma: ExtensionAPI) -> None:
    sigma.on("tool_call", _gate)

def _gate(event: ToolCallHookEvent, context) -> ToolCallHookResult | None:
    if event.tool_name == "bash" and "rm -rf" in str(event.arguments.get("command", "")):
        return ToolCallHookResult(block=True, reason="blocked by extension")
    return None
```

**API surface:** `register_tool`, `register_command`, `add_prompt_guideline`, `on(...)`, `send_user_message` / `send_custom_message`, `register_message_renderer`, `notify`, plus `ui` helpers (confirm/select/input).

**Load paths:**

```bash
sigma -x extensions/hello_tool.py          # explicit file/dir (repeatable)
sigma --no-extensions                      # skip directory discovery
sigma --project-extensions                 # also load .sigma/extensions
```

Examples in `extensions/`: `hello_tool.py` (custom tool) and `permission_gate.py` (`tool_call` guard).

---

## Configuration & paths

| Path | Purpose |
|------|---------|
| `~/.sigma/` | Sigma home |
| `~/.sigma/providers.json` | Provider preferences |
| `~/.sigma/catalog.toml` | User catalog overlay |
| `~/.sigma/credentials.json` | API keys / OAuth tokens |
| `~/.sigma/settings.json` | Shell settings (e.g. command prefix) |
| `~/.sigma/sessions/` | Session JSONL + index |
| `~/.sigma/skills`, `prompts`, `extensions` | User resources |
| `~/.agents/skills`, `prompts` | Shared Agent Skills layout |
| `.sigma/`, `.agents/` | Project skills, prompts, `AGENTS.md` |

Default provider/model: `openai` / `gpt-5.4` (override with `--provider` / `-m` or `/model`).

Useful slash commands: `/model`, `/scoped-models`, `/theme`, `/login`, `/logout`, `/skill:<name>`, `/reload`, `/system`, `/hotkeys`, `/quit`.

---

## CLI reference

```bash
sigma                              # TUI
sigma "initial prompt"             # TUI + first message
sigma -p "..." [-o text|json|transcript]
sigma --cwd /path/to/project
sigma --resume <id> | --new-session
sigma --auto-compact-threshold N
sigma -x path/to/ext.py
sigma --version

sigma setup [--provider] [--base-url] [--api-key-env] [-m] ...
sigma providers
sigma sessions
sigma export <id-or-jsonl> [--format html|jsonl] [output]
```

---

## Tests

Dev tools: `pytest`, `ruff`, `ty` (see `[dependency-groups]` in `pyproject.toml`).

```bash
uv sync
uv run pytest
```

Coverage is organized around the stack:

| Area | Examples |
|------|----------|
| **Agent core** | loop, harness, types, Pi event protocol |
| **Providers** | `sigma_ai` adapters, HTTP/proxy, catalog, config, runtime |
| **Sessions & tools** | coding session, built-in tools, session manager/export, slash commands |
| **CLI & rendering** | print modes, package metadata |
| **Context** | `AGENTS.md` discovery, context window, thinking, system prompt |
| **Skills / resources** | skills, prompt templates, paths, shell config |
| **Auth** | credentials, OAuth flows, OAuth TUI |
| **Extensions** | loader/runtime + example modules |
| **TUI** | app (large), adapter, autocomplete, components, config, terminal title |

Most tests are unit/integration with `FakeProvider`; TUI tests drive the Textual app; extension examples are loaded as real modules.

---

## Documentation

User docs live in [`docs/`](docs/).

Useful entry points:

- [What is Sigma?](docs/what-is-sigma.md)
- [Quickstart](docs/quickstart.md)
- [Core concepts](docs/core-concepts.md)
- [Architecture overview](docs/internals/architecture.md)
- [The agent loop & events](docs/internals/agent-loop.md)
- [CLI reference](docs/reference/cli.md)

---

## Project layout

```
src/sigma_ai/        provider adapters + streaming
src/sigma_agent/     agent loop, harness, messages, session JSONL
src/sigma_coding/    CLI, TUI, tools, sessions, catalog, extensions
extensions/          example extensions
tests/               pytest suite
assets/              header artwork
```

## License

Sigma is released under the [Apache-2.0 License](LICENSE).