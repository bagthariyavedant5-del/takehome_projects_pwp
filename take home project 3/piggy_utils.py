"""Mood, badge, and pie-chart helpers for Save the Penny (Save the Piggy)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd


def calculate_budget_used_pct(total_spent: float, budget: float) -> float:
    """Return percentage of monthly budget used."""
    if budget <= 0:
        return 0.0
    return (total_spent / budget) * 100.0


def get_piggy_mood(total_spent: float, budget: float) -> tuple[str, str]:
    """Return (mood, message) based on percentage of budget used."""
    pct = calculate_budget_used_pct(total_spent, budget)
    if pct < 50.0:
        return "Happy", "Great going!"
    if pct < 80.0:
        return "Okay", "Keep an eye on it."
    if pct <= 100.0:
        return "Worried", "Slow down!"
    return "Broke", "Piggy is empty!"


def format_piggy_mood(total_spent: float, budget: float) -> str:
    """Return formatted Piggy mood output string."""
    mood, message = get_piggy_mood(total_spent, budget)
    return f"Piggy is {mood}: {message}"


def get_earned_badges(expense_count: int, budget_used_pct: float) -> list[str]:
    """Return list of earned badges based on expense count and budget usage."""
    badges: list[str] = []
    if expense_count >= 1:
        badges.append("First Step")
    if expense_count >= 10:
        badges.append("Record Keeper")
    if expense_count >= 10 and budget_used_pct < 80.0:
        badges.append("Smart Saver")
    return badges


def format_badges(expense_count: int, budget_used_pct: float) -> str:
    """Return formatted badges output string."""
    badges = get_earned_badges(expense_count, budget_used_pct)
    if not badges:
        return "Badges: None yet."
    return "Badges: " + ", ".join(badges)


def generate_spending_pie_chart(
    expenses: list[dict[str, Any]],
    output_path: str | Path = "spending_pie_chart.png",
    show: bool = True,
) -> Path | None:
    """Group expenses by category using pandas and plot/save a matplotlib pie chart."""
    if not expenses:
        return None

    df = pd.DataFrame(expenses)
    grouped = df.groupby("category")["amount"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(7.5, 6))
    colors = ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f"]

    labels = [f"{cat} ({val:.2f})" for cat, val in grouped.items()]
    ax.pie(
        grouped.values,
        labels=labels,
        autopct="%1.1f%%",
        startangle=140,
        colors=colors[: len(grouped)],
        wedgeprops={"edgecolor": "white", "linewidth": 1.2},
        textprops={"fontsize": 10},
    )
    ax.set_title(
        "Spending by Category",
        fontsize=14,
        fontweight="bold",
        pad=14,
    )
    ax.axis("equal")
    fig.tight_layout()

    save_path = Path(output_path)
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    if show and matplotlib.get_backend().lower() != "agg":
        plt.show()
    plt.close(fig)
    return save_path
