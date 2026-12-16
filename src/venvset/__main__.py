
"""venvset — Set up a Python development environment safely.

Creates missing project setup files, reuses valid existing files,
and preserves user configuration.
"""

import json
import keyword
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
VENV = ROOT / ".venv"
VENV_BIN = VENV / ("Scripts" if sys.platform == "win32" else "bin")
PYTHON = VENV_BIN / ("python.exe" if sys.platform == "win32" else "python")

DEV_PACKAGES = [
    "ruff",
    "black",
    "mypy",
    "pytest",
    "pytest-cov",
]

VSCODE_SETTINGS = {
    "python.defaultInterpreterPath": str(PYTHON),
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
    "mypy-type-checking.args": ["--strict"],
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
select = ["E", "W", "F", "I", "N", "UP", "B", "A", "C4", "SIM", "TCH", "RET", "PL", "RUF"]

[tool.black]
line-length = 80
target-version = ["py310"]

[tool.mypy]
python_version = "3.10"
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "--strict-markers --tb=short -q"

[tool.coverage.run]
source = ["src"]
omit = ["tests/*", ".venv/*"]
"""

# This is intended for the WSL/Linux workflow documented by venvset.
ENVRc = "source .venv/bin/activate\n"


def install_dev_tools() -> str:
    """Install development tools only when they are missing from .venv."""
    missing = []

    for package in DEV_PACKAGES:
        result = subprocess.run(
            [str(PYTHON), "-m", "pip", "show", package],
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            missing.append(package)

    if not missing:
        return "unchanged"

    run([str(PYTHON), "-m", "pip", "install", *missing])
    return "installed"


def run(cmd: list[str], **kwargs) -> None:
    """Run a command in the project directory."""
    print(f"  $ {' '.join(map(str, cmd))}")
    subprocess.run(cmd, check=True, cwd=ROOT, **kwargs)


def project_package_name() -> str:
    """Return a valid Python package name based on the project directory."""
    name = re.sub(r"\W+", "_", ROOT.name.lower()).strip("_")

    if not name:
        name = "my_project"

    if name[0].isdigit():
        name = f"project_{name}"

    if keyword.iskeyword(name):
        name += "_"

    return name


def check_venv_available() -> None:
    """Check that the current Python can create virtual environments."""
    try:
        import venv  # noqa: F401
    except ImportError:
        sys.exit(
            "Python's venv module is unavailable.\n"
            "On Ubuntu/WSL run:\n"
            "  sudo apt install -y python3-venv"
        )


def check_existing_venv() -> bool:
    """Return True if the project's virtual environment is usable."""
    if not VENV.exists():
        return False

    if not PYTHON.is_file():
        sys.exit(
            f"An existing {VENV.name} directory was found, but its Python "
            f"interpreter is missing:\n  {PYTHON}\n"
            "Please inspect or rename that directory, then run venvset again."
        )

    try:
        subprocess.run(
            [str(PYTHON), "-c", "import sys; print(sys.prefix)"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        sys.exit(
            "The existing .venv could not be used. "
            "Please inspect it before removing or recreating it."
        )

    return True


def merge_json_settings(path: Path, defaults: dict) -> str:
    """Add default VS Code settings without replacing user settings."""
    if path.exists():
        try:
            current = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            print(f"  WARNING: {path} is not valid JSON; left unchanged.")
            return "preserved"

        if not isinstance(current, dict):
            print(f"  WARNING: {path} is not a JSON object; left unchanged.")
            return "preserved"

        merged = dict(current)
        for key, value in defaults.items():
            if key not in merged:
                merged[key] = value
            elif isinstance(value, dict) and isinstance(merged[key], dict):
                nested = dict(merged[key])
                for nested_key, nested_value in value.items():
                    nested.setdefault(nested_key, nested_value)
                merged[key] = nested

        if merged == current:
            return "unchanged"

        path.write_text(
            json.dumps(merged, indent=4) + "\n",
            encoding="utf-8",
        )
        return "merged"

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(defaults, indent=4) + "\n",
        encoding="utf-8",
    )
    return "created"


def write_envrc() -> str:
    """Create .envrc if missing; never overwrite an existing one."""
    path = ROOT / ".envrc"

    if path.exists():
        return "preserved"

    path.write_text(ENVRc, encoding="utf-8")
    return "created"


def merge_gitignore() -> str:
    """Add missing venvset ignore entries without duplicating lines."""
    path = ROOT / ".gitignore"
    required = GITIGNORE.splitlines()

    if path.exists():
        existing_text = path.read_text(encoding="utf-8")
        existing_lines = set(existing_text.splitlines())
        missing = [line for line in required if line and line not in existing_lines]

        if not missing:
            return "unchanged"

        separator = "" if not existing_text or existing_text.endswith("\n\n") else "\n"
        path.write_text(
            existing_text + separator + "\n".join(missing) + "\n",
            encoding="utf-8",
        )
        return "updated"

    path.write_text(GITIGNORE, encoding="utf-8")
    return "created"


def ensure_pyproject(name: str) -> str:
    """Create a starter pyproject only when one does not already exist."""
    path = ROOT / "pyproject.toml"

    if path.exists():
        return "preserved"

    path.write_text(PYPROJECT.format(name=name), encoding="utf-8")
    return "created"


def find_or_create_package(name: str) -> tuple[str | None, str]:
    """Reuse one existing src package, or create one if none exists."""
    src_root = ROOT / "src"
    src_root.mkdir(exist_ok=True)

    packages = sorted(
        child.name
        for child in src_root.iterdir()
        if child.is_dir()
        and child.name.isidentifier()
        and not child.name.startswith(".")
        and (child / "__init__.py").exists()
    )

    if len(packages) == 1:
        package_name = packages[0]
        package = src_root / package_name
        (package / "py.typed").touch(exist_ok=True)
        return package_name, "reused"

    if len(packages) > 1:
        print(
            "  Multiple Python packages already exist under src/; "
            "no new package was created."
        )
        return None, "ambiguous"

    package = src_root / name
    package.mkdir(exist_ok=True)
    (package / "__init__.py").touch(exist_ok=True)
    (package / "py.typed").touch(exist_ok=True)
    return name, "created"


def ensure_tests_directory() -> str:
    """Create the tests directory only when it does not already exist."""
    tests_dir = ROOT / "tests"

    if tests_dir.exists():
        return "unchanged"

    tests_dir.mkdir(parents=True)
    return "created"


def main() -> None:
    """Set up or prepare the current project."""
    name = project_package_name()

    print("\n" + "=" * 60)
    print(f"  venvset — Python project setup: {ROOT.name}")
    print("=" * 60)

    check_venv_available()

    # Step 1
    print("\n🔹 [1/7] Virtual environment")
    print("  Checking .venv...")

    if check_existing_venv():
        print("  ♻️  Reused — existing virtual environment is usable.")
    else:
        run([sys.executable, "-m", "venv", str(VENV)])
        print("  ✅ Created — .venv is ready.")

    # Step 2
    print("\n🔹 [2/7] Development tools")
    print("  Checking Ruff, Black, mypy, pytest and pytest-cov...")

    tool_status = install_dev_tools()

    if tool_status == "unchanged":
        print("  ⏭️  No changes needed — all development tools are installed.")
    else:
        print("  ✅ Installed — missing development tools are now available.")

    # Step 3
    print("\n🔹 [3/7] VS Code settings")
    settings_path = ROOT / ".vscode" / "settings.json"
    print(f"  Checking {settings_path.relative_to(ROOT)}...")

    settings_status = merge_json_settings(
        settings_path,
        VSCODE_SETTINGS,
    )

    if settings_status == "created":
        print("  ✅ Created — .vscode/settings.json.")
    elif settings_status == "merged":
        print("  🔧 Updated — added missing default settings; existing settings preserved.")
    elif settings_status == "preserved":
        print("  ⚠️  Preserved — invalid settings file was left unchanged.")
    else:
        print("  ⏭️  No changes needed — settings are already configured.")

    # Step 4
    print("\n🔹 [4/7] Direnv configuration")
    print("  Checking .envrc...")

    envrc_status = write_envrc()

    if envrc_status == "created":
        print("  ✅ Created — .envrc for virtual environment activation.")
    else:
        print("  🛡️  Preserved — existing .envrc was not modified.")

    # Step 5
    print("\n🔹 [5/7] Git configuration")
    print("  Checking .gitignore...")

    gitignore_status = merge_gitignore()

    if gitignore_status == "created":
        print("  ✅ Created — .gitignore with Python development entries.")
    elif gitignore_status == "updated":
        print("  🔧 Updated — added missing entries; existing rules preserved.")
    else:
        print("  ⏭️  No changes needed — required entries already exist.")

    # Step 6
    print("\n🔹 [6/7] Project configuration")
    print("  Checking pyproject.toml...")

    pyproject_status = ensure_pyproject(name)

    if pyproject_status == "created":
        print("  ✅ Created — starter pyproject.toml.")
    else:
        print("  🛡️  Preserved — existing pyproject.toml was not modified.")

    # Step 7
    print("\n🔹 [7/7] Python package structure")
    print("  Checking src/ package...")

    package_name, package_status = find_or_create_package(name)

    if package_status == "created":
        print(f"  ✅ Created — src/{package_name}/.")
    elif package_status == "reused":
        print(f"  ♻️  Reused — existing src/{package_name}/.")
    else:
        print("  ⚠️  Multiple packages found — no new package created.")

    print("  Checking tests/ directory...")
    tests_status = ensure_tests_directory()

    if tests_status == "created":
        print("  ✅ Created — tests/ directory.")
    else:
        print("  ⏭️  No changes needed — tests/ directory already exists.")

    # Completion and activation instructions
    print("\n" + "=" * 60)
    print("  ✅ venvset setup complete!")
    print("=" * 60)

    print("\nHOW TO ACTIVATE YOUR ENVIRONMENT")

    print("\nOption 1 — Manual activation:")
    print("  source .venv/bin/activate")

    print("\nOption 2 — Automatic activation with direnv:")
    print("  One-time setup (WSL/Ubuntu):")

    print("""
  sudo apt install -y direnv

  # Add the Bash hook only if it is not already present
  grep -Fq 'eval "$(direnv hook bash)"' ~/.bashrc || \\
    echo 'eval "$(direnv hook bash)"' >> ~/.bashrc

  # Reload Bash configuration
  source ~/.bashrc

  # Per project: approve this project's .envrc
  direnv allow
""")

    print("Only approve .envrc files from projects you trust.")
    print(
        "For a detailed setup guide, examples and troubleshooting, visit:"
    )
    print(
        "  https://github.com/inspinet/venvset/blob/main/README.md"
    )

    # Project support
    print("\n" + "=" * 60)
    print("  SUPPORT THE PROJECT ☕")
    print("=" * 60)
    print("  GitHub:          https://github.com/inspinet/venvset")
    print("  Buy me a coffee: https://buymeacoffee.com/inspinet")
    print("\n  If venvset saves you time, please consider supporting")
    print("  its continued development. Every coffee helps. Thank you!")
    print("=" * 60)


if __name__ == "__main__":
    main()
