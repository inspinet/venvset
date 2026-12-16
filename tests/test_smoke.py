import json

import venvset.__main__ as app


def test_project_package_name_is_valid():
    name = app.project_package_name()
    assert name.isidentifier()


def test_existing_pyproject_is_preserved(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)
    path = tmp_path / "pyproject.toml"
    original = '[project]\nname = "my-existing-project"\n'
    path.write_text(original, encoding="utf-8")

    result = app.ensure_pyproject("new_name")

    assert result == "preserved"
    assert path.read_text(encoding="utf-8") == original


def test_missing_pyproject_is_created(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)

    result = app.ensure_pyproject("sample_project")

    path = tmp_path / "pyproject.toml"
    assert result == "created"
    assert path.exists()
    assert 'name = "sample_project"' in path.read_text(encoding="utf-8")


def test_existing_vscode_settings_are_merged(tmp_path):
    path = tmp_path / ".vscode" / "settings.json"
    path.parent.mkdir()
    original = {
        "editor.fontSize": 15,
        "python.defaultInterpreterPath": "/my/custom/python",
    }
    path.write_text(json.dumps(original), encoding="utf-8")

    result = app.merge_json_settings(
        path,
        {
            "python.defaultInterpreterPath": "/venv/python",
            "editor.formatOnSave": True,
        },
    )

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert result == "merged"
    assert saved["editor.fontSize"] == 15
    assert saved["python.defaultInterpreterPath"] == "/my/custom/python"
    assert saved["editor.formatOnSave"] is True


def test_invalid_vscode_settings_are_preserved(tmp_path):
    path = tmp_path / "settings.json"
    original = "{ invalid json"
    path.write_text(original, encoding="utf-8")

    result = app.merge_json_settings(path, {"editor.formatOnSave": True})

    assert result == "preserved"
    assert path.read_text(encoding="utf-8") == original


def test_existing_envrc_is_preserved(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)
    path = tmp_path / ".envrc"
    original = "echo my existing configuration\n"
    path.write_text(original, encoding="utf-8")

    result = app.write_envrc()

    assert result == "preserved"
    assert path.read_text(encoding="utf-8") == original


def test_missing_envrc_is_created(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)

    result = app.write_envrc()

    assert result == "created"
    assert (tmp_path / ".envrc").exists()


def test_gitignore_adds_missing_entries_without_duplicates(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(app, "ROOT", tmp_path)
    path = tmp_path / ".gitignore"
    path.write_text("my-custom-file.txt\n.venv/\n", encoding="utf-8")

    result = app.merge_gitignore()

    content = path.read_text(encoding="utf-8")
    assert result == "updated"
    assert "my-custom-file.txt" in content
    assert content.splitlines().count(".venv/") == 1


def test_existing_src_package_is_reused(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)
    package = tmp_path / "src" / "existing_package"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")

    result, status = app.find_or_create_package("new_package")

    assert result == "existing_package"
    assert status == "reused"
    assert not (tmp_path / "src" / "new_package").exists()
    assert (package / "py.typed").exists()


def test_new_src_package_is_created(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)

    result, status = app.find_or_create_package("sample_project")

    package = tmp_path / "src" / "sample_project"
    assert result == "sample_project"
    assert status == "created"
    assert (package / "__init__.py").exists()
    assert (package / "py.typed").exists()


def test_existing_tests_directory_is_preserved(tmp_path, monkeypatch):
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    existing_test = tests_dir / "test_example.py"
    existing_test.write_text("def test_example():\n    assert True\n")

    monkeypatch.setattr(app, "ROOT", tmp_path)

    assert app.ensure_tests_directory() == "unchanged"
    assert existing_test.exists()


def test_missing_tests_directory_is_created(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "ROOT", tmp_path)

    assert app.ensure_tests_directory() == "created"
    assert (tmp_path / "tests").is_dir()
    assert list((tmp_path / "tests").iterdir()) == []