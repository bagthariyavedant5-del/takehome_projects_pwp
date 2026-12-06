"""Player model tracking name, penalties, elapsed time, and final escape time."""

from __future__ import annotations


class Player:
    """Represents a LogicVault player and tracks timing and penalty totals."""

    def __init__(self, name: str) -> None:
        self.name: str = name
        self.penalties: int = 0
        self.time_taken: float = 0.0
        self.escape_time: float = 0.0

    def add_penalty(self, seconds: int = 10) -> None:
        """Add penalty seconds (default 10) to the player's total penalties."""
        self.penalties += seconds

    def compute_escape_time(self, elapsed_seconds: float) -> float:
        """Store elapsed time and compute total escape_time = time_taken + penalties."""
        self.time_taken = round(elapsed_seconds, 2)
        self.escape_time = round(self.time_taken + self.penalties, 2)
        return self.escape_time
