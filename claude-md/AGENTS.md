# AGENTS.md

Rules for any coding agent on running Python. `CLAUDE.md` imports this file, so Claude Code reads it too.

## Python environments

- **Never use the Python installed on the computer** (system, Homebrew, python.org, Microsoft Store), not even for a quick one-off command. Create an environment first, and prefer **uv** over venv.
- Don't run bare `python`, `python3`, `py` or `pip`. Use:

| To | Run |
| --- | --- |
| Start a project that has no `pyproject.toml` | `uv init --bare` |
| Create or update the project's environment | `uv sync` |
| Run a script or tool | `uv run python script.py`, `uv run pytest` |
| Add a package | `uv add <package>`, or `uv add --dev <package>` |
| Run a one-off script outside any project | `uv run --no-project --managed-python --with <package> python script.py` |

- If an existing project uses something else (conda, Poetry, `requirements.txt`), use its own environment and ask me before moving it to uv.
- Write commands the same way in READMEs, docs, CI, code messages and replies to me. I use both Windows and macOS: make sure they work in PowerShell too, or give both versions.

## Installing uv

- Check with `uv --version`. If it's missing, install it and tell me:
  - Windows (PowerShell): `winget install --id=astral-sh.uv -e`
  - macOS: `brew install uv`
  - Linux, or macOS without Homebrew: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- If `uv` still isn't found after installing, open a new terminal so that the `PATH` is updated.
- If it can't be installed (e.g. blocked on a work computer), tell me and use a `.venv` in the project instead. Never fall back to installing packages in the computer's Python.
