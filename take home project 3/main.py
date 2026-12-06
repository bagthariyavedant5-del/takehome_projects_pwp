"""Interactive CLI entry point for Save the Penny (Save the Piggy)."""

from __future__ import annotations

from tracker import ExpenseTracker


def print_menu() -> None:
    """Display the Save the Piggy menu."""
    print("\n===== SAVE THE PIGGY =====")
    print("1. Add expense")
    print("2. Show expenses")
    print("3. Summary")
    print("4. Piggy's mood")
    print("5. My badges")
    print("6. Pie chart")
    print("0. Save and exit")


def prompt_positive_float(prompt_text: str, field_name: str) -> float | None:
    """Prompt until a valid numeric value strictly greater than 0 is entered."""
    while True:
        try:
            raw = input(prompt_text).strip()
        except (EOFError, KeyboardInterrupt):
            return None

        try:
            value = float(raw)
        except ValueError:
            print(f"Invalid {field_name}. Please enter a numeric value greater than 0.")
            continue

        if value <= 0:
            print(f"Invalid {field_name}. Value must be greater than 0.")
            continue

        return value


def prompt_category(tracker: ExpenseTracker) -> str | None:
    """Prompt until a valid category from tracker.CATEGORIES is entered."""
    valid_list = ", ".join(tracker.CATEGORIES)
    while True:
        try:
            raw = input(f"Enter category ({valid_list}): ").strip()
        except (EOFError, KeyboardInterrupt):
            return None

        matched = tracker.normalize_category(raw)
        if matched is None:
            print(f"Invalid category. Valid options are: {valid_list}.")
            continue
        return matched


def handle_add_expense(tracker: ExpenseTracker) -> None:
    """Option 1: Prompt for expense details and add to tracker."""
    amount = prompt_positive_float("Enter amount: ", "amount")
    if amount is None:
        return

    category = prompt_category(tracker)
    if category is None:
        return

    try:
        note = input("Enter note: ").strip()
    except (EOFError, KeyboardInterrupt):
        return

    tracker.add_expense(amount=amount, category=category, note=note)
    print("Expense added.")


def handle_show_expenses(tracker: ExpenseTracker) -> None:
    """Option 2: Display all recorded expenses in a formatted table."""
    if not tracker.expenses:
        print("\nNo expenses recorded yet.")
        return

    print("\n--- Recorded Expenses ---")
    print(f"{'Date':<12} {'Category':<10} {'Amount':>10}  {'Note'}")
    print("-" * 55)
    for item in tracker.expenses:
        print(
            f"{item['date']:<12} {item['category']:<10} "
            f"{item['amount']:>10.2f}  {item['note']}"
        )


def handle_summary(tracker: ExpenseTracker) -> None:
    """Option 3: Display total spent, money left, and budget used percentage."""
    summary = tracker.get_summary()
    print("\n--- Monthly Summary ---")
    print(f"Total spent : {summary['total_spent']:.2f}")
    print(f"Money left  : {summary['money_left']:.2f}")
    print(f"Budget used : {summary['budget_used_pct']:.2f}%")


def handle_mood(tracker: ExpenseTracker) -> None:
    """Option 4: Display Piggy's current mood and message."""
    print(f"\n{tracker.get_mood_message()}")


def handle_badges(tracker: ExpenseTracker) -> None:
    """Option 5: Display all earned badges."""
    print(f"\n{tracker.get_badges_message()}")


def handle_pie_chart(tracker: ExpenseTracker) -> None:
    """Option 6: Generate, display, and save the spending pie chart."""
    chart_path = tracker.save_pie_chart("spending_pie_chart.png", show=True)
    if chart_path is None:
        print("\nNo expenses recorded yet. Add an expense before generating the pie chart.")
        return
    print(f"\nPie chart saved to {chart_path}")


def main() -> None:
    """Run the Save the Piggy expense tracker CLI."""
    tracker = ExpenseTracker("expenses.csv")
    if tracker.loaded_from_csv and tracker.expenses:
        print(
            f"Loaded {len(tracker.expenses)} existing expense(s) from {tracker.csv_path}."
        )
    else:
        print("No existing expenses found. Starting with an empty expense list.")

    budget = prompt_positive_float("Enter monthly budget: ", "budget")
    if budget is None:
        print("\nExiting Save the Piggy.")
        return
    tracker.set_budget(budget)

    while True:
        print_menu()
        try:
            choice = input("Enter your choice (0-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            saved_path = tracker.save_expenses()
            print(f"\nExpenses saved to {saved_path}. Goodbye!")
            break

        if choice == "1":
            handle_add_expense(tracker)
        elif choice == "2":
            handle_show_expenses(tracker)
        elif choice == "3":
            handle_summary(tracker)
        elif choice == "4":
            handle_mood(tracker)
        elif choice == "5":
            handle_badges(tracker)
        elif choice == "6":
            handle_pie_chart(tracker)
        elif choice == "0":
            saved_path = tracker.save_expenses()
            print(f"Expenses saved to {saved_path}. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 6.")


if __name__ == "__main__":
    main()
