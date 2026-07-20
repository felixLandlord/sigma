# Quickstart

> Install Sigma, connect a model, and run your first coding session.

This page takes you from nothing to your first Sigma session. It should take a few minutes.

## 1. Install Sigma

Sigma is a Python tool. Install it from GitHub with
[`uv`](https://docs.astral.sh/uv/):

```bash
uv tool install git+https://github.com/felixLandlord/sigma
```

Sigma requires Python 3.12 or newer.

Check it worked:

```bash
sigma --version
```

> **Tip: Don't have uv?**
>
> Install `uv` with `curl -LsSf https://astral.sh/uv/install.sh | sh` (macOS/Linux),
> or see the [uv install docs](https://docs.astral.sh/uv/getting-started/installation/).

### Upgrade Sigma

Reinstall from GitHub to pick up the latest main:

```bash
uv tool install --force git+https://github.com/felixLandlord/sigma
```

If you installed a local checkout with `uv tool install --editable .`, run the
install command again after pulling changes:

```bash
uv tool install --editable --force .
```

Editable installs expose source changes immediately, but installed package
metadata (including the version), dependencies, and entry points are refreshed
only when uv reinstalls the tool.

## 2. Connect a model

Sigma needs an AI model to talk to. A **provider** is the service that hosts the
model (OpenAI, Anthropic, …). Start Sigma and use `/login` to connect one:

```bash
sigma
```

Then run one of these inside Sigma:

```text
/login              # choose a provider
/login openai       # save an OpenAI API key
/login openai-codex # authenticate a Codex/ChatGPT subscription
```

Sigma ships with built-in entries for OpenAI, Anthropic, OpenAI Codex,
OpenRouter, and Hugging Face. See [Providers & models](./guides/providers-and-models.md)
for switching models or adding a custom/local OpenAI-compatible endpoint.

## 3. Start a session

Run Sigma from inside the project you want to work on:

```bash
cd my-project
sigma
```

This opens the interactive terminal UI. Type a request and press **Enter**:

```text
explain what this project does
```

Sigma streams its response, and when it needs to, it reads files and runs commands
to answer you. Try something that changes code:

```text
add a docstring to every function in src/utils.py
```

You'll see each tool call (read, edit, bash) as it happens.

> **Tip: Useful first keys**
>
> **Enter** submits · **Esc** cancels the current run · **Ctrl+K** opens the
> command palette · **Ctrl+D** quits. Full list in
> [Keyboard shortcuts](./reference/keybindings.md).

## 4. Come back later

Sigma saves every session. List them:

```bash
sigma sessions
```

Resume the most recent one for this directory, or pick from a list:

```bash
sigma --resume <session-id>
```

…or open the picker inside the TUI with `/resume`. See
[Sessions](./guides/sessions.md) for resuming, branching, and exporting.

## One-shot mode

Don't need the UI? Run a single prompt and get the result on stdout — handy for
scripts and pipes:

```bash
sigma -p "summarize the changes in the last commit"
```

More in [Print mode & scripting](./guides/print-mode.md).

## Where to go next

- **[Core concepts](./core-concepts.md)** — understand what's actually happening.
- **[The interactive session](./guides/tui.md)** — get fluent in the TUI.
- **[Providers & models](./guides/providers-and-models.md)** — switch models,
  add providers, use local models.
