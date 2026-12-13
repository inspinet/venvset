"""
venvset — Set up a professional Python venv in one command.

Creates: .venv, .vscode/settings.json, .gitignore, pyproject.toml,
         src/<name>/__init__.py, src/<name>/py.typed, tests/test_smoke.py
Installs: ruff, black, mypy, pytest
"""

import json
import subprocess
import sys
from pathlib import Path

# Operate on CWD (the user's project), NOT the installed package location
ROOT = Path.cwd()
VENV = ROOT / ".venv"
VENV_BIN = VENV / "bin" if sys.platform != "win32" else VENV / "Scripts"
PYTHON = VENV_BIN / ("python" if sys.platform != "win32" else "python.exe")

DEV_PACKAGES = [
    "ruff",
    "black",
    "mypy",
    "pytest",
    "pytest-cov",
]

VSCODE_SETTINGS = {
    "python.defaultInterpreterPath": str(VENV_BIN / "python"),
    "editor.formatOnSave": True,
    "editor.rulers": [80],
    "editor.tabSize": 4,
    "editor.insertSpaces": True,
    "editor.detectIndentation": False,
    "[python]": {
        "editor.defaultFormatter": "charliermarsh.ruff",
        "editor.formatOnSave": True,
    },
    "ruff.lineLength": 80,
    "ruff.fixOnSave": True,
    "mypy-type-checking.args": [
        "--strict",
    ],
}

GITIGNORE = """\
# Virtual environment
.venv/
venv/
env/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
dist/
*.egg-info/
*.egg

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# Type checkers
.mypy_cache/
.dmypy.json
dmypy.json

# Linters
.ruff_cache/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Environment
.env
.env.local
"""

PYPROJECT = """\
[project]
name = "{name}"
version = "0.1.0"
description = ""
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
dev = [
    "ruff>=0.4",
    "black>=24.0",
    "mypy>=1.10",
    "pytest>=8.0",
    "pytest-cov>=5.0",
]

[tool.ruff]
line-length = 80
target-version = "py310"
src = ["src"]

[tool.ruff.lint]
select = [
    "E",
    "W",
    "F",
    "I",
    "N",
    "UP",
    "B",
    "A",
    "C4",
    "SIM",
    "TCH",
    "RET",
    "PL",
    "RUF",
]

[tool.ruff.lint.isort]
known-first-party = ["{name}"]

[tool.black]
line-length = 80
target-version = ["py310"]

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_ignores = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unreachable = true
line_length = 80

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "--strict-markers --tb=short -q"
markers = [
    "slow: marks tests as slow (deselect with '-m \\"not slow\\"')",
]

[tool.coverage.run]
source = ["src"]
omit = ["tests/*", ".venv/*"]
"""

ENVRc = "source .venv/bin/activate\nunset PS1\n"     

def write_envrc() -> None:
    """Write .envrc for direnv auto-activate/deactivate."""
    envrc = ROOT / ".envrc"
    if not envrc.exists():
        envrc.write_text(ENVRc)
        print("  .envrc written (requires direnv for auto-activate).")
    else:
        print("  .envrc already exists, skipping.")   


def run(cmd: list[str], **kw) -> None:
    print(f"  $ {' '.join(cmd)}")
    subprocess.run(cmd, check=True, cwd=ROOT, **kw)


def check_venv_available() -> None:
    try:
        import venv  # noqa: F401
    except ImportError:
        sys.exit(
            "❌ python3-venv is not installed.\n"
            "   Run:  sudo apt install -y python3-venv\n"
            "   (or:  sudo dnf install python3-venv  on Fedora)"
        )


def create_package_structure(name: str) -> None:
    """Create src/<name>/__init__.py, py.typed, and a smoke test."""
    src = ROOT / "src" / name
    src.mkdir(parents=True, exist_ok=True)
    (src / "__init__.py").touch(exist_ok=True)
    (src / "py.typed").touch(exist_ok=True)

    tests = ROOT / "tests"
    tests.mkdir(exist_ok=True)
    smoke = tests / "test_smoke.py"
    if not smoke.exists():
        smoke.write_text(
            f"def test_import():\n"
            f"    import {name}\n"
            f"    assert {name} is not None\n"
        )


def main() -> None:
    # Sanitise project name for use in pyproject.toml / package dir
    name = ROOT.name.replace("-", "_").replace(" ", "_").lower()

    print(f"Setting up project: {name}\n")

    check_venv_available()

    # 1. Create venv
    print("🟢 [1/7] Creating virtual environment (.venv) ...")
    if VENV.exists():
        print("  .venv already exists, skipping creation.")
    else:
        run([sys.executable, "-m", "venv", str(VENV)])   

    # 2. Upgrade pip + install dev tools
    print("🟢 [2/7] Upgrading pip and installing dev tools ...")
    run([str(PYTHON), "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])
    run([str(PYTHON), "-m", "pip", "install", "--only-binary", ":all:", *DEV_PACKAGES])

    # 3. VS Code settings
    print("🟢 [3/7] Writing .vscode/settings.json ...")
    vscode_dir = ROOT / ".vscode"
    vscode_dir.mkdir(exist_ok=True)
    settings_path = vscode_dir / "settings.json"
    settings_path.write_text(json.dumps(VSCODE_SETTINGS, indent=2) + "\n")

    # 4. .envrc (for direnv)
    print("🟢 [4/7] Writing .envrc ...")
    write_envrc()   

    # 4. .gitignore (append if exists)
    print("🟢 [5/7] Writing .gitignore ...")
    gitignore_path = ROOT / ".gitignore"
    if gitignore_path.exists():
        existing = gitignore_path.read_text()
        new_lines = [l for l in GITIGNORE.splitlines() if l not in existing]
        if new_lines:
            gitignore_path.write_text(
                existing.rstrip() + "\n" + "\n".join(new_lines) + "\n"
            )
        else:
            print("  .gitignore already up to date.")
    else:
        gitignore_path.write_text(GITIGNORE)

    # 5. pyproject.toml (only if missing)
    print("🟢 [6/7] Writing pyproject.toml ...")
    pyproject_path = ROOT / "pyproject.toml"
    if pyproject_path.exists():
        print("  pyproject.toml already exists, skipping.")
    else:
        pyproject_path.write_text(PYPROJECT.format(name=name))

    # 6. Package structure
    print("🟢 [7/7] Creating package structure (src/, py.typed, smoke test) ...")
    create_package_structure(name)

    print(f"\n✅ venvset complete: {name}")
    print()
    print("   Manual activate:")
    print("       source .venv/bin/activate")
    print()
    print("   Auto-activate (one-time setup):")
    print()
    print("       sudo apt install direnv")
    print('       echo \'eval "$(direnv hook bash)"\' >> ~/.bashrc')
    print("       cat >> ~/.bashrc << 'EOF'")
    print("       # venvset: show venv name in prompt when direnv is active")
    print("       show_virtual_env() {")
    print('           if [[ -n "$VIRTUAL_ENV" && -n "$DIRENV_DIR" ]]; then')
    print('               echo "($(basename $VIRTUAL_ENV))"')
    print("           fi")
    print("       }")
    print("       export -f show_virtual_env")
    print("       PS1='$(show_virtual_env) '$PS1")
    print("EOF")
    print("       source ~/.bashrc")
    print()
    print("   Per-project (first time + after any .envrc change):")
    print("       direnv allow")
    print()
    print("   Then open the folder in VS Code — settings apply automatically.")
    print()
    print("   Repo:   https://github.com/inspinet/venvset")
    print("   Support: https://buymeacoffee.com/inspinet")   