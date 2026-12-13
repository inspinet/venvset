# venvset

> Set up a professional Python venv in one command.

## Why?

Every Python project needs the same setup: a virtual environment, a
linter, a formatter, a type checker, a test runner, VS Code settings,
and a `.gitignore`. **venvset** does all of that with one command —
inside an *existing* cloned repo.

## Quick Start

```bash
# One-time (per WSL distro)
sudo apt install -y python3-venv python3-pip python3-dev

# Install venvset
pip install venvset

# In your cloned repo
cd my-project
venvset
```

That's it. VS Code will auto-detect the environment and apply all settings.



## How It Works

Running `venvset` performs **seven sequential steps**:

### Step 1: Create `.venv/`
Runs `python -m venv .venv` using the current interpreter (`sys.executable`).
If `.venv/` already exists, this step is skipped.

### Step 2: Install dev tools
Upgrades `pip`, `setuptools`, and `wheel` inside the new venv, then installs:
- `ruff` — linter + formatter (replaces flake8, isort, pyupgrade, etc.)
- `black` — code formatter (80-char lines)
- `mypy` — static type checker (strict mode)
- `pytest` + `pytest-cov` — test runner + coverage

### Step 3: Write `.vscode/settings.json`
Configures VS Code to:
- Auto-select `.venv/bin/python` as the interpreter
- Show a vertical ruler at column 80
- Use 4-space indentation (no tabs)
- Run Ruff on save (format + auto-fix)
- Run mypy type checking in the background
- Set `PYTHONPATH` to the workspace folder

### Step 4: Write .envrc
Creates a `.envrc` file containing `source .venv/bin/activate` for use with
direnv — see Auto-activate below.

### Step 5: Write/merge `.gitignore`
Adds Python-specific ignores (`.venv/`, `__pycache__/`, `.env`, etc.).
If a `.gitignore` already exists, only missing lines are appended.

### Step 6: Write `pyproject.toml`
Creates a PEP 621 project file with config for all tools:
- `[project]` — name, version, Python version constraint
- `[tool.ruff]` — 80-char lines, strict lint rules (E, W, F, I, N, UP, B, SIM, PL, RUF…)
- `[tool.black]` — 80-char lines
- `[tool.mypy]` — strict mode, no untyped defs, warn on unreachable code
- `[tool.pytest]` — test paths, strict markers, quiet output
- `[tool.coverage]` — source/omit config

### Step 7: Create package structure
Generates:  
- `src/<name>/__init__.py`
- `src/<name>/py.typed` (marks the package as typed for mypy)
- `tests/test_smoke.py` (verifies the package imports)


### Idempotency
Every step checks if the target already exists before writing.
You can safely re-run the script after pulling new code or switching branches.


# Auto-activate (optional, one-time)
venvset writes a `.envrc` file. To get auto-activate/deactivate when
`cd`-ing into/out of the project:

```Python
# One-time (per WSL distro)
sudo apt install direnv
echo 'eval "$(direnv hook bash)"' >> ~/.bashrc
source ~/.bashrc
```

After that:
- `cd my-project/` → venv activates automatically
- `cd ..` → venv deactivates automatically



# Tool defaults  
| Tool    | Config |
| ------- | ------- |
| Ruff    | 80-char lines, strict lint rules (E, W, F, I, N, UP, B, SIM, PL, RUF…) |
| Black   | 80-char lines     |
| mypy    | `--strict`, no untyped defs, warn on unreachable code    |
| pytest  | `src/` layout, strict markers, quiet output |
| VS Code | Ruler at col 80, 4-space indent, format-on-save, ruff as default formatter |


venvset is designed for the workflow: `git clone` → `venvset` → code.


# Requirements
- Python 3.10+
- `python3-venv` (Debian/Ubuntu: `sudo apt install python3-venv`)
- Optional: direnv for auto-activate