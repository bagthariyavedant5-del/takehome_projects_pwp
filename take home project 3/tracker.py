"""ExpenseTracker class managing budget, categories, CSV persistence, and summaries."""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Any

import pandas as pd

import piggy_utils

VALID_CATEGORIES: tuple[str, ...] = ("Food", "Travel", "Study", "Fun", "Other")
CSV_COLUMNS: tuple[str, ...] = ("date", "amount", "category", "note")


class ExpenseTracker:
    """Tracks personal monthly expenses and calculates budget/game summaries."""

    CATEGORIES: tuple[str, ...] = VALID_CATEGORIES

    def __init__(
        self,
        csv_path: str | Path = "expenses.csv",
        budget: float = 0.0,
    ) -> None:
        self.csv_path: Path = Path(csv_path)
        self.budget: float = float(budget)
        self.expenses: list[dict[str, Any]] = []
        self.loaded_from_csv: bool = self._load_expenses()

    def _load_expenses(self) -> bool:
        """Load existing expenses from CSV; return True if loaded, False if starting fresh."""
        try:
            df = pd.read_csv(self.csv_path)
        except FileNotFoundError:
            self.expenses = []
            return False
        except pd.errors.EmptyDataError:
            self.expenses = []
            return False

        if df.empty:
            self.expenses = []
            return True

        if "note" in df.columns:
            df["note"] = df["note"].fillna("").astype(str)
        else:
            df["note"] = ""

        records: list[dict[str, Any]] = []
        for row in df.to_dict(orient="records"):
            try:
                amount = float(row["amount"])
            except (KeyError, TypeError, ValueError):
                continue
            category = self.normalize_category(str(row.get("category", "Other"))) or "Other"
            records.append(
                {
                    "date": str(row.get("date", datetime.date.today().isoformat())),
                    "amount": round(amount, 2),
                    "category": category,
                    "note": str(row.get("note", "")),
                }
            )
        self.expenses = records
        return True

    def set_budget(self, budget: float) -> None:
        """Set monthly budget, ensuring it is strictly greater than 0."""
        if budget <= 0:
            raise ValueError("Monthly budget must be greater than 0.")
        self.budget = float(budget)

    @classmethod
    def normalize_category(cls, raw_category: str) -> str | None:
        """Match category case-insensitively against CATEGORIES, else return None."""
        cleaned = raw_category.strip().lower()
        for valid in cls.CATEGORIES:
            if valid.lower() == cleaned:
                return valid
        return None

    def add_expense(
        self,
        amount: float,
        category: str,
        note: str = "",
        expense_date: datetime.date | None = None,
    ) -> dict[str, Any]:
        """Validate and append an expense dictionary to the expenses list."""
        if amount <= 0:
            raise ValueError("Expense amount must be greater than 0.")

        matched_category = self.normalize_category(category)
        if matched_category is None:
            raise ValueError(
                f"Invalid category. Choose from: {', '.join(self.CATEGORIES)}."
            )

        date_str = (expense_date or datetime.date.today()).strftime("%Y-%m-%d")
        entry: dict[str, Any] = {
            "date": date_str,
            "amount": round(float(amount), 2),
            "category": matched_category,
            "note": note.strip(),
        }
        self.expenses.append(entry)
        return entry

    def get_total_spent(self) -> float:
        """Return sum of all recorded expense amounts."""
        return round(sum(float(item["amount"]) for item in self.expenses), 2)

    def get_summary(self) -> dict[str, float]:
        """Return total spent, money left, and percentage of budget used."""
        total_spent = self.get_total_spent()
        money_left = round(self.budget - total_spent, 2)
        budget_used_pct = piggy_utils.calculate_budget_used_pct(
            total_spent, self.budget
        )
        return {
            "total_spent": total_spent,
            "money_left": money_left,
            "budget_used_pct": round(budget_used_pct, 2),
        }

    def get_mood_message(self) -> str:
        """Return formatted Piggy mood message."""
        return piggy_utils.format_piggy_mood(self.get_total_spent(), self.budget)

    def get_badges_message(self) -> str:
        """Return formatted earned badges message."""
        pct = piggy_utils.calculate_budget_used_pct(
            self.get_total_spent(), self.budget
        )
        return piggy_utils.format_badges(len(self.expenses), pct)

    def save_pie_chart(
        self,
        output_path: str | Path = "spending_pie_chart.png",
        show: bool = True,
    ) -> Path | None:
        """Generate and save the spending-by-category pie chart."""
        return piggy_utils.generate_spending_pie_chart(
            self.expenses, output_path=output_path, show=show
        )

    def save_expenses(self) -> Path:
        """Save expenses list to CSV using pandas."""
        if self.expenses:
            df = pd.DataFrame(self.expenses, columns=list(CSV_COLUMNS))
        else:
            df = pd.DataFrame(columns=list(CSV_COLUMNS))
        df.to_csv(self.csv_path, index=False)
        return self.csv_path
