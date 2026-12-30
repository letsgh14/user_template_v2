#!/usr/bin/env python3
"""Liczy mutation score z raportu mutmut i pilnuje minimalnego progu.

    mutmut run && mutmut export-cicd-stats
    python3 scripts/mutation_score.py mutants/mutmut-cicd-stats.json --min 60

Wynik = (zabite + timeout) / (wszystkie - pominięte). Mutanty bez testów obniżają wynik.
Kod wyjścia: 0 = próg osiągnięty, 1 = wynik poniżej progu, 2 = nie da się odczytać raportu.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def mutation_score(stats: dict) -> float:
    tested = stats["total"] - stats["skipped"]
    if tested <= 0:
        raise ValueError("raport nie zawiera żadnych mutantów")
    return 100 * (stats["killed"] + stats["timeout"]) / tested


def render(stats: dict, score: float, minimum: float) -> str:
    status = "OK" if score >= minimum else "FAIL"
    return "\n".join(
        [
            f"## {status}: mutation score {score:.1f}% (minimum {minimum:g}%)",
            "",
            "| Mutanty | Liczba |",
            "|---|---|",
            f"| Wszystkie | {stats['total']} |",
            f"| Zabite | {stats['killed']} |",
            f"| Timeout | {stats['timeout']} |",
            f"| Przeżyły | {stats['survived']} |",
            f"| Bez testów | {stats['no_tests']} |",
        ]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stats", type=Path, help="plik mutmut-cicd-stats.json")
    parser.add_argument("--min", type=float, default=60, help="minimalny wynik w procentach")
    args = parser.parse_args(argv)

    try:
        stats = json.loads(args.stats.read_text("utf-8"))
        score = mutation_score(stats)
        report = render(stats, score, args.min)
    except (OSError, ValueError, KeyError) as error:
        print(f"Nie mogę odczytać raportu mutmut: {error!r}", file=sys.stderr)
        return 2

    print(report)
    return 0 if score >= args.min else 1


if __name__ == "__main__":
    sys.exit(main())
