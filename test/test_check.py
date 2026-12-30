"""Proste testy dla scripts/check.py (uruchom: pytest)."""

import subprocess
import sys
from pathlib import Path

import pytest

from scripts import check

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check.py"


def test_build_steps_check_mode():
    steps = {s.name: s.cmd for s in check.build_steps(fix=False)}
    assert "--check" in steps["ruff format"]
    assert "--fix" not in steps["ruff check"]
    assert "-check" in steps["terraform fmt"]


def test_build_steps_fix_mode():
    steps = {s.name: s.cmd for s in check.build_steps(fix=True)}
    assert "--fix" in steps["ruff check"]
    assert "--check" not in steps["ruff format"]
    assert "-check" not in steps["terraform fmt"]


def test_run_skips_missing_tool(capsys):
    step = check.Step("fake", "ruff", ["x"], "narzedzie-ktorego-nie-ma-xyz")
    assert check.run(step) is True
    assert "SKIP" in capsys.readouterr().out


def test_help_exits_zero():
    result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "--fix" in result.stdout


def test_check_mode_only_reads_files(monkeypatch, tmp_path):
    monkeypatch.setattr(check, "ROOT", tmp_path)
    assert check.build_steps(fix=False) == [
        check.Step("ruff check", "ruff", ["ruff", "check", "scripts"], "ruff"),
        check.Step("ruff format", "ruff", ["ruff", "format", "scripts", "--check"], "ruff"),
        check.Step(
            "terraform fmt",
            "terraform",
            ["terraform", "fmt", "-recursive", "-check", "-diff"],
            "terraform",
        ),
    ]


def test_validate_runs_only_after_init(monkeypatch, tmp_path):
    monkeypatch.setattr(check, "ROOT", tmp_path)
    (tmp_path / ".terraform").mkdir()
    assert check.build_steps(fix=True)[-1] == check.Step(
        "terraform validate", "terraform", ["terraform", "validate"], "terraform"
    )


def python_step(code):
    return check.Step("krok", "ruff", [sys.executable, "-c", code], sys.executable)


def test_run_success_is_quiet_and_uses_project_root(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(check, "ROOT", tmp_path)
    assert check.run(python_step("open('slad', 'w').close(); print('szum')")) is True
    assert (tmp_path / "slad").exists()
    assert capsys.readouterr().out == "OK    krok\n"


def test_run_failure_shows_stdout_and_stderr(capsys):
    step = python_step("import sys; print('na stdout'); sys.exit('na stderr')")
    assert check.run(step) is False
    assert capsys.readouterr().out == "FAIL  krok\nna stdout\nna stderr\n"


@pytest.fixture
def run_main(monkeypatch):
    """Uruchamia main() z atrapą run() i zwraca (kod wyjścia, nazwy kroków, użyte polecenia)."""

    def call(*args, failing=()):
        steps = []
        monkeypatch.setattr(sys, "argv", ["check.py", *args])
        monkeypatch.setattr(check, "run", lambda s: steps.append(s) or s.name not in failing)
        code = check.main()
        return code, [s.name for s in steps], [s.cmd for s in steps]

    return call


def test_main_runs_all_steps(run_main, capsys):
    code, names, commands = run_main()
    assert code == 0
    assert names[:3] == ["ruff check", "ruff format", "terraform fmt"]
    assert ["ruff", "check", "scripts"] in commands
    assert capsys.readouterr().out == "\nWszystko OK.\n"


def test_main_reports_every_failure(run_main, capsys):
    code, names, _ = run_main(failing=("ruff check", "terraform fmt"))
    assert code == 1
    assert "ruff format" in names
    assert capsys.readouterr().out == "\nNiepowodzenia: ruff check, terraform fmt\n"


def test_main_fix_and_skip(run_main):
    _, names, commands = run_main("--fix", "--skip", "terraform")
    assert names == ["ruff check", "ruff format"]
    assert ["ruff", "check", "scripts", "--fix"] in commands
    assert run_main("--skip", "ruff", "--skip", "terraform")[1] == []


def test_main_rejects_unknown_group(run_main):
    with pytest.raises(SystemExit) as error:
        run_main("--skip", "nieznana")
    assert error.value.code == 2
