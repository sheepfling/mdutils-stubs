"""Validation tests for the native typing-fixture configuration."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import cast

import pytest

from tests import check_typing_fixtures
from tests.check_typing_fixtures import (
    FixtureConfig,
    _command,
    _diagnostic_lines,
    _parse_config,
)


def _document() -> dict[str, object]:
    return {
        "verification": {
            "positive_fixture": "tests/fixtures/positive.py",
            "negative_fixture": "tests/fixtures/negative.py",
            "typing_checkers": ["mypy", "pyright", "ty"],
            "negative_expected_count": 7,
            "mypy_diagnostics": ['Argument "file_name"'],
            "pyright_diagnostics": ['parameter "file_name"'],
            "ty_diagnostics": ["Expected `str`, found `Literal[42]`"],
        }
    }


def test_parse_config_returns_validated_fixture_config() -> None:
    config = _parse_config(_document())

    assert isinstance(config, FixtureConfig)
    assert config.positive_fixture == Path("tests/fixtures/positive.py")
    assert config.negative_fixture == Path("tests/fixtures/negative.py")
    assert config.typing_checkers == ("mypy", "pyright", "ty")
    assert config.negative_expected_count == 7
    assert config.mypy_diagnostics == ('Argument "file_name"',)
    assert config.pyright_diagnostics == ('parameter "file_name"',)
    assert config.ty_diagnostics == ("Expected `str`, found `Literal[42]`",)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("positive_fixture", "", "non-empty relative path"),
        ("negative_fixture", "/tmp/negative.py", "stay inside the repository"),
        ("negative_fixture", "../negative.py", "stay inside the repository"),
        ("typing_checkers", ["mypy", "mypy"], "once each"),
        ("typing_checkers", ["other"], "mypy, pyright, and/or ty"),
        ("negative_expected_count", True, "positive integer"),
        ("mypy_diagnostics", [1], "list of strings"),
        ("ty_diagnostics", [1], "list of strings"),
    ],
)
def test_parse_config_rejects_invalid_values(field: str, value: object, message: str) -> None:
    document = _document()
    verification = cast(dict[str, object], document["verification"])
    verification[field] = value

    with pytest.raises(ValueError, match=message):
        _parse_config(document)


def test_ty_command_uses_installed_target_python_and_project_config(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def find_checker(name: str, path: str) -> str:
        assert name == "ty"
        assert Path(path) == Path(sys.executable).parent
        return str(Path(path) / "ty")

    monkeypatch.setattr(check_typing_fixtures.shutil, "which", find_checker)
    command = _command(
        "ty",
        Path("tests/fixtures/positive.py"),
        Path("/repo/pyproject.toml"),
        Path("/target/python"),
        "3.15",
    )

    assert command[0] == str(Path(sys.executable).parent / "ty")
    assert Path(command[0]).name.startswith("ty")
    assert command[1:3] == ["check", "--project"]
    assert command[3] == "/repo"
    assert command[command.index("--python") + 1] == "/target/python"
    assert command[command.index("--python-version") + 1] == "3.15"
    assert command[-1] == "tests/fixtures/positive.py"


def test_ty_diagnostic_lines_capture_rule_errors_only() -> None:
    output = (
        "tests/fixtures/negative.py:6:15: "
        "error[invalid-argument-type] Argument is incorrect\n"
        "Found 1 diagnostic"
    )

    assert _diagnostic_lines("ty", output, "negative.py") == {6: [output.splitlines()[0]]}


@pytest.mark.parametrize("omitted", ["mypy", "pyright", "ty"])
def test_required_checker_fails_before_target_or_checker_execution(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    omitted: str,
) -> None:
    document = _document()
    verification = cast(dict[str, object], document["verification"])
    verification["typing_checkers"] = [
        checker for checker in ("mypy", "pyright", "ty") if checker != omitted
    ]
    (tmp_path / "stub-quality.json").write_text(json.dumps(document), encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "check_typing_fixtures",
            "--root",
            str(tmp_path),
            "--require-checker",
            "mypy",
            "--require-checker",
            "pyright",
            "--require-checker",
            "ty",
        ],
    )

    def unexpected_target(target: Path) -> str:
        pytest.fail("target must not execute when a required checker is omitted")

    monkeypatch.setattr(check_typing_fixtures, "_target_version", unexpected_target)
    with pytest.raises(SystemExit) as error:
        check_typing_fixtures.main()
    assert error.value.code == 2
    assert f"required typing checkers missing from configuration: ['{omitted}']" in (
        capsys.readouterr().err
    )


def test_required_checkers_execute_complete_config(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (tmp_path / "stub-quality.json").write_text(json.dumps(_document()), encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "check_typing_fixtures",
            "--root",
            str(tmp_path),
            "--require-checker",
            "mypy",
            "--require-checker",
            "pyright",
            "--require-checker",
            "ty",
        ],
    )
    monkeypatch.setattr(check_typing_fixtures, "_target_version", lambda target: "3.12")
    calls: list[str] = []

    def check(root: Path, config: FixtureConfig, checker: str, target: Path, version: str) -> bool:
        calls.append(checker)
        return True

    monkeypatch.setattr(check_typing_fixtures, "_check", check)
    assert check_typing_fixtures.main() == 0
    assert calls == ["mypy", "pyright", "ty"]
