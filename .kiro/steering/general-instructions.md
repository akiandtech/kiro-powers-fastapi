# General Instructions

## Terminal Detection

Before running any shell commands, check the user's default terminal and adjust syntax accordingly.

**How to check:**
- On Windows: inspect `$env:TERM_PROGRAM`, `$PSVersionTable`, or presence of `powershell.exe` / `cmd.exe`
- On macOS/Linux: inspect `$SHELL` (e.g., `/bin/zsh`, `/bin/bash`)

**Rules:**
- PowerShell → use `$env:VAR`, backtick (`` ` ``) for line continuation, `$null`, semicolons to chain commands
- Bash/Zsh → use `$VAR`, backslash for line continuation, `/dev/null`, `&&` / `||` to chain
- Never mix syntax across shells
- When uncertain, ask before running multi-step commands

## Python Virtual Environment

Always run Python commands inside a virtual environment.

**Before any `python` / `pip` / `pytest` call:**

1. Check if a virtual environment exists in the repo root:
   - Look for `venv/`, `.venv/`, `env/`, or `.env/` directories
2. If none exists, create one:
   - PowerShell / Windows: `python -m venv .venv`
   - Bash/Zsh: `python3 -m venv .venv`
3. Activate before running commands:
   - PowerShell: `.venv\Scripts\Activate.ps1`
   - Bash/Zsh: `source .venv/bin/activate`
4. Install dependencies if `requirements.txt` or `requirements-dev.txt` exists and packages are missing

**Never run `python`, `pip install`, or test commands outside an activated virtual environment.**
