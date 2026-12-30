"""Testy dla scripts/mutation_score.py."""

import json

import pytest

from scripts import mutation_score


def stats(**overrides):
    base = {"total": 10, "skipped": 0, "killed": 0, "timeout": 0, "survived": 0, "no_tests": 0}
    return base | overrides


@pytest.mark.parametrize(
    ("report", "expected"),
    [
        (stats(killed=6, survived=4), 60),
        (stats(killed=5, timeout=1, survived=4), 60),
        (stats(killed=6, survived=2, skipped=2), 75),
        (stats(killed=5, no_tests=5), 50),
    ],
)
def test_score(report, expected):
    assert mutation_score.mutation_score(report) == expected


@pytest.mark.parametrize(("killed", "code", "status"), [(6, 0, "OK"), (5, 1, "FAIL")])
def test_threshold_decides_exit_code(tmp_path, capsys, killed, code, status):
    path = tmp_path / "stats.json"
    path.write_text(json.dumps(stats(killed=killed, survived=10 - killed)), "utf-8")
    assert mutation_score.main([str(path)]) == code
    out = capsys.readouterr().out
    assert f"## {status}: mutation score {killed}0.0% (minimum 60%)" in out
    assert f"| Przeżyły | {10 - killed} |" in out


def test_min_option_overrides_default(tmp_path):
    path = tmp_path / "stats.json"
    path.write_text(json.dumps(stats(killed=6)), "utf-8")
    assert mutation_score.main([str(path), "--min", "60.1"]) == 1


@pytest.mark.parametrize("content", [None, "to nie json", "{}", json.dumps(stats(total=0))])
def test_unreadable_report_exits_two(tmp_path, capsys, content):
    path = tmp_path / "stats.json"
    if content is not None:
        path.write_text(content, "utf-8")
    assert mutation_score.main([str(path)]) == 2
    assert "Nie mogę odczytać raportu" in capsys.readouterr().err
