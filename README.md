# venvset

> **Set up a professional Python development environment in one command.**

## Why?

Every Python project needs the same basic setup: a virtual environment,
development tools, VS Code settings, a `.gitignore`, and a project
structure.

**venvset** automates that setup, while protecting existing project
files and configuration.

**`venvset`** is designed for a simple workflow: `git clone` → `venvset` → start coding.

## Quick Start

```bash
# One-time setup (WSL/Ubuntu)
sudo apt update && sudo apt install -y python3 python3-venv python3-pip python3-dev

# Install venvset
pip install venvset

# Move into your cloned project
cd my-project

# Set up the project
venvset
```
That's it. Your Python development environment is ready.


## Requirements

Before installing venvset, make sure you have:

- **Python 3.10 or newer**
- **pip**
- **python3-venv** (to create virtual environments)
- **Git** (recommended for managing your projects)
- **direnv** (optional, for automatic virtual environment activation)

On Ubuntu or Debian, install the required Python tools with:

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv python3-dev
```

For automatic activation with direnv, install it separately:

```bash
sudo apt install -y direnv
```

See the [Automatic Virtual Environment Activation](#automatic-virtual-environment-activation) section for setup instructions.

## Tool Defaults

venvset configures a practical set of development tools for Python projects.

| Tool | Purpose |
|---|---|
| [Ruff](https://docs.astral.sh/ruff/) | Fast Python linting and code formatting checks |
| [Black](https://black.readthedocs.io/) | Python code formatting |
| [Mypy](https://mypy.readthedocs.io/) | Static type checking |
| [Pytest](https://docs.pytest.org/) | Automated testing |
| [Pytest-Cov](https://pytest-cov.readthedocs.io/) | Test coverage reporting |

`venvset` installs any of these tools that are missing from the project's `.venv`. Already-installed tools are left unchanged; venvset does not automatically upgrade them.


## How It Works

Running `venvset` checks your project and prepares the development
environment in seven steps.

### Step 1: Create or reuse `.venv/`

- Creates `.venv` if it does not exist.
- Reuses it if its Python interpreter is present and usable.
- Reports an error if an existing environment appears incomplete.
- Does not automatically delete or replace an existing environment.

### Step 2: Install development tools

Installs any missing development tools inside `.venv`. Already-installed tools are left unchanged.

- `ruff` — linter and formatter
- `black` — code formatter
- `mypy` — static type checker
- `pytest` — test runner
- `pytest-cov` — test coverage

### Step 3: Configure VS Code

Creates `.vscode/settings.json` if missing.

If the file already exists, venvset adds missing settings while
preserving your existing settings.

Invalid JSON is left unchanged and reported.

### Step 4: Create `.envrc`

Creates `.envrc` for direnv auto-activation if it does not exist.

An existing `.envrc` is preserved. Review it yourself if you want
to use venvset's recommended activation command.

### Step 5: Update `.gitignore`

Creates `.gitignore` if missing.

If it already exists, venvset adds missing Python development
ignore entries without removing your existing entries.

### Step 6: Create or preserve `pyproject.toml`

Creates a starter `pyproject.toml` if one does not exist.

An existing `pyproject.toml` is never overwritten or automatically
modified. This protects your project metadata and tool configuration.

### Step 7: Prepare the Python package structure

- Creates `src/` if missing.
- Reuses a single existing Python package under `src/`, or creates one if none exists.
- Does not create another package if multiple packages already exist.
- Creates missing `__init__.py` and `py.typed` files.
- Creates the `tests/` directory if it does not exist.
- Does not create or modify test files.

Existing package files and tests are preserved.

## Safe to Run Again

**`venvset`** is designed to be run repeatedly.

It creates missing files, reuses existing configuration where possible,
and preserves files it does not own.

venvset does not automatically edit your shell configuration.

## Auto-activate (optional)

venvset creates a `.envrc` file for use with [direnv](https://direnv.net/).

### One-time setup (WSL/Linux)

Install direnv:

```bash
sudo apt install -y direnv
```

Add the Bash hook to `~/.bashrc` once:

```bash
echo 'eval "$(direnv hook bash)"' >> ~/.bashrc
```

If the hook is already present, do not add it again.

Open a new terminal or reload your shell.

### Per-project setup

From your project directory, run:

```bash
direnv allow
```

After approval, direnv automatically activates the project's virtual environment when you enter the directory and deactivates it when you leave.

Only approve `.envrc` files from projects you trust.

venvset does not add a custom prompt function or automatically edit your shell configuration.



---

## Support venvset ☕

If venvset saves you time or makes Python project setup easier,
please consider supporting its continued development.

Every contribution helps with maintenance, improvements, and new features.

- ⭐ **Star the project on GitHub:** https://github.com/inspinet/venvset
- ☕ **Buy me a coffee:** https://buymeacoffee.com/inspinet

Thank you for using and supporting venvset!