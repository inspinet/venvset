## How It Works

Running `python pykick.py` performs **five sequential steps**:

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

### Step 4: Write/merge `.gitignore`
Adds Python-specific ignores (`.venv/`, `__pycache__/`, `.env`, etc.).
If a `.gitignore` already exists, only missing lines are appended.

### Step 5: Write `pyproject.toml`
Creates a PEP 621 project file with config for all tools:
- `[project]` — name, version, Python version constraint
- `[tool.ruff]` — 80-char lines, strict lint rules (E, W, F, I, N, UP, B, SIM, PL, RUF…)
- `[tool.black]` — 80-char lines
- `[tool.mypy]` — strict mode, no untyped defs, warn on unreachable code
- `[tool.pytest]` — test paths, strict markers, quiet output
- `[tool.coverage]` — source/omit config

### Idempotency
Every step checks if the target already exists before writing.
You can safely re-run the script after pulling new code or switching branches.   