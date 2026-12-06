"""Capsule model representing a time-locked letter to your future self."""

from __future__ import annotations

import datetime
from typing import Any

DATE_FORMAT = "%d-%m-%Y"


class Capsule:
    """Represents a sealed time capsule with a title, message, and unlock date."""

    def __init__(
        self,
        title: str,
        message: str,
        unlock_date: datetime.date,
    ) -> None:
        self.title: str = title
        self.message: str = message
        self.unlock_date: datetime.date = unlock_date

    def is_ready(self) -> bool:
        """Return True when today's date has reached or passed the unlock date."""
        return datetime.date.today() >= self.unlock_date

    def days_remaining(self) -> int:
        """Return number of days remaining until unlock (0 if already ready)."""
        delta = (self.unlock_date - datetime.date.today()).days
        return max(0, delta)

    def formatted_unlock_date(self) -> str:
        """Return unlock date formatted as DD-MM-YYYY."""
        return self.unlock_date.strftime(DATE_FORMAT)

    def status_label(self) -> str:
        """Return 'Ready' if unlocked, otherwise 'Locked'."""
        return "Ready" if self.is_ready() else "Locked"

    def to_dict(self) -> dict[str, str]:
        """Serialize capsule to a JSON-compatible dictionary."""
        return {
            "title": self.title,
            "message": self.message,
            "unlock_date": self.formatted_unlock_date(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Capsule:
        """Reconstruct a Capsule instance from a dictionary."""
        title = str(data["title"])
        message = str(data["message"])
        unlock_date = datetime.datetime.strptime(
            str(data["unlock_date"]), DATE_FORMAT
        ).date()
        return cls(title=title, message=message, unlock_date=unlock_date)
