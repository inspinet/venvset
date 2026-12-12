"""Smoke test for venvset — verifies the module imports and runs in a temp dir."""

import subprocess
import sys
from pathlib import Path

import pytest


def test_import():
    import venvset
    assert venvset.__version__ == "0.1.0"


def test_main_creates_venv(tmp_path: Path):
    """Run venvset in a temp dir and verify key files are created."""
    result = subprocess.run(
        [sys.executable, "-m", "venvset"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / ".venv").exists()
    assert (tmp_path / ".vscode" / "settings.json").exists()
    assert (tmp_path / ".gitignore").exists()
    assert (tmp_path / "pyproject.toml").exists()
    assert (tmp_path / "src" / "tmp" / "__init__.py").exists()
    assert (tmp_path / "src" / "tmp" / "py.typed").exists()
    assert (tmp_path / "tests" / "test_smoke.py").exists()


def test_idempotent(tmp_path: Path):
    """Running venvset twice should not fail."""
    for _ in range(2):
        result = subprocess.run(
            [sys.executable, "-m", "venvset"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert result.returncode == 0, result.stderr   