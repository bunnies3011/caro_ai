from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable


def print_table(results: list[dict[str, object]]) -> None:
    if not results:
        print("No benchmark results.")
        return

    columns = ["state", "depth", "agent", "move", "score", "states", "time_ms"]
    widths = {
        column: max(len(column), *(len(str(row[column])) for row in results))
        for column in columns
    }
    header = " | ".join(column.ljust(widths[column]) for column in columns)
    separator = "-+-".join("-" * widths[column] for column in columns)
    print(header)
    print(separator)
    for row in results:
        print(" | ".join(str(row[column]).ljust(widths[column]) for column in columns))


def export_csv(results: Iterable[dict[str, object]], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(results)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

