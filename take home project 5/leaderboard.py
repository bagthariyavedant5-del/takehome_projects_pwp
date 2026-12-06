"""Leaderboard persistence, sorting, and top-5 display for LogicVault."""

from __future__ import annotations

import datetime
import json
import os
from typing import Any

LEADERBOARD_FILE = "leaderboard.json"


def load_leaderboard(file_path: str = LEADERBOARD_FILE) -> list[dict[str, Any]]:
    """Load leaderboard entries from JSON, returning [] if missing, empty, or corrupted."""
    if not os.path.exists(file_path):
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as fh:
            raw_text = fh.read().strip()
        if not raw_text:
            return []
        data: Any = json.loads(raw_text)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    valid_entries: list[dict[str, Any]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            valid_entries.append(
                {
                    "name": str(item["name"]),
                    "escape_time": float(item["escape_time"]),
                    "penalties": int(item["penalties"]),
                    "date": str(item["date"]),
                }
            )
        except (KeyError, TypeError, ValueError):
            continue
    return valid_entries


def save_score(
    name: str,
    escape_time: float,
    penalties: int,
    file_path: str = LEADERBOARD_FILE,
    score_date: datetime.date | None = None,
) -> dict[str, Any]:
    """Append a completed run record and persist sorted leaderboard to JSON."""
    entries = load_leaderboard(file_path)
    date_str = (score_date or datetime.date.today()).strftime("%d-%m-%Y")
    record: dict[str, Any] = {
        "name": name,
        "escape_time": round(float(escape_time), 2),
        "penalties": int(penalties),
        "date": date_str,
    }
    entries.append(record)
    entries.sort(key=lambda entry: (entry["escape_time"], entry["penalties"], entry["name"]))

    parent_dir = os.path.dirname(file_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as fh:
        json.dump(entries, fh, indent=2, ensure_ascii=False)
    return record


def get_top_players(
    file_path: str = LEADERBOARD_FILE, top_n: int = 5
) -> list[dict[str, Any]]:
    """Return top N fastest players sorted by lowest escape_time."""
    entries = load_leaderboard(file_path)
    entries.sort(key=lambda entry: (entry["escape_time"], entry["penalties"], entry["name"]))
    return entries[:top_n]


def display_leaderboard(file_path: str = LEADERBOARD_FILE, top_n: int = 5) -> None:
    """Print formatted top 5 fastest players table."""
    top_players = get_top_players(file_path=file_path, top_n=top_n)
    if not top_players:
        print("\nLeaderboard is currently empty. Complete a run to set a record!")
        return

    print(f"\n--- Top {top_n} Fastest Players ---")
    print(f"{'Rank':<6} {'Player':<18} {'Escape Time':>13} {'Penalties':>11}  {'Date'}")
    print("-" * 64)
    for rank, entry in enumerate(top_players, start=1):
        print(
            f"{rank:<6} {entry['name']:<18} {entry['escape_time']:>11.2f} s "
            f"{entry['penalties']:>9} s  {entry['date']}"
        )
