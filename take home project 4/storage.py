"""JSON persistence helpers for loading and saving time capsules."""

from __future__ import annotations

import json
import os
from typing import Any

from capsule import Capsule

DEFAULT_STORAGE_FILE = "capsules.json"


def load_capsules(file_path: str = DEFAULT_STORAGE_FILE) -> list[Capsule]:
    """Load capsules from JSON, returning an empty list if missing, empty, or corrupted."""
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

    capsules: list[Capsule] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            capsules.append(Capsule.from_dict(item))
        except (KeyError, TypeError, ValueError):
            continue
    return capsules


def save_capsules(
    capsules: list[Capsule], file_path: str = DEFAULT_STORAGE_FILE
) -> None:
    """Save list of Capsule objects as dictionaries to JSON."""
    payload = [capsule.to_dict() for capsule in capsules]
    parent_dir = os.path.dirname(file_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
