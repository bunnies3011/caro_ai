from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable


# Per-state qualitative observations for the Level 3 report.
# Keys match TestState.name values in test_states.py.
OBSERVATIONS: dict[str, str] = {
    "early_center": "Opening — few candidates; both agents should agree on center extension.",
    "mid_board": "Mid-game — moderate branching; AB pruning advantage starts to show.",
    "ai_wins_now": "AI has open-3; correct play is to complete the 4-in-a-row immediately.",
    "must_block": "Opponent has open-3; AI must block or lose next turn.",
    "both_attack": "Dual threats — AI must balance attack and defence; depth matters.",
    "dense_local": "Dense cluster — high branching factor; stress test for pruning efficiency.",
}


def print_table(results: list[dict[str, object]]) -> None:
    if not results:
        print("No benchmark results.")
        return

    columns = ["state", "depth", "agent", "move", "score", "states", "time_ms", "observation"]
    # Attach observation to each row before computing widths
    for row in results:
        row.setdefault("observation", OBSERVATIONS.get(str(row.get("state", "")), "—"))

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

