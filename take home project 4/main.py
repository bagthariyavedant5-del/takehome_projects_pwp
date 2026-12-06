"""Interactive CLI entry point for Time Capsule - Letters to Your Future Self."""

from __future__ import annotations

import datetime
import re

from capsule import Capsule, DATE_FORMAT
from storage import DEFAULT_STORAGE_FILE, load_capsules, save_capsules

STRICT_DATE_PATTERN = re.compile(r"^\d{2}-\d{2}-\d{4}$")


def print_menu() -> None:
    """Display the Time Capsule main menu."""
    print("\n===== TIME CAPSULE =====")
    print("1. Create a capsule")
    print("2. View all capsules")
    print("3. Open a capsule")
    print("4. Next capsule to unlock")
    print("5. Exit")


def title_exists(capsules: list[Capsule], candidate_title: str) -> bool:
    """Check case-insensitively whether a capsule title already exists."""
    target = candidate_title.strip().lower()
    for capsule in capsules:
        if capsule.title.strip().lower() == target:
            return True
    return False


def prompt_title(capsules: list[Capsule]) -> str | None:
    """Prompt until a non-empty, non-duplicate capsule title is entered."""
    while True:
        try:
            title = input("Enter title: ").strip()
        except (EOFError, KeyboardInterrupt):
            return None

        if not title:
            print("Title cannot be empty. Please try again.")
            continue
        if title_exists(capsules, title):
            print("A capsule with this title already exists. Please choose another title.")
            continue
        return title


def prompt_message() -> str | None:
    """Prompt until a non-empty capsule message is entered."""
    while True:
        try:
            message = input("Enter message: ").strip()
        except (EOFError, KeyboardInterrupt):
            return None

        if not message:
            print("Message cannot be empty. Please try again.")
            continue
        return message


def prompt_unlock_date() -> datetime.date | None:
    """Prompt until a valid DD-MM-YYYY date (today or future) is entered."""
    while True:
        try:
            raw_date = input("Enter unlock date (DD-MM-YYYY): ").strip()
        except (EOFError, KeyboardInterrupt):
            return None

        if not STRICT_DATE_PATTERN.match(raw_date):
            print("Invalid date format. Please use DD-MM-YYYY (e.g., 15-01-2027).")
            continue

        try:
            parsed_date = datetime.datetime.strptime(raw_date, DATE_FORMAT).date()
        except ValueError:
            print("Invalid calendar date. Please enter a valid date in DD-MM-YYYY format.")
            continue

        if parsed_date < datetime.date.today():
            print("Unlock date cannot be in the past. Please enter today's date or a future date.")
            continue

        return parsed_date


def handle_create_capsule(capsules: list[Capsule]) -> None:
    """Option 1: Create, seal, and immediately persist a new capsule."""
    title = prompt_title(capsules)
    if title is None:
        return

    message = prompt_message()
    if message is None:
        return

    unlock_date = prompt_unlock_date()
    if unlock_date is None:
        return

    capsule = Capsule(title=title, message=message, unlock_date=unlock_date)
    capsules.append(capsule)
    save_capsules(capsules, DEFAULT_STORAGE_FILE)
    print("Capsule sealed.")


def handle_view_all(capsules: list[Capsule]) -> None:
    """Option 2: List all capsules with Title, Unlock Date, and Status (never messages)."""
    if not capsules:
        print("\nNo capsules found. Create your first time capsule!")
        return

    print("\n--- All Time Capsules ---")
    print(f"{'Title':<30} {'Unlock Date':<14} {'Status'}")
    print("-" * 54)
    for capsule in capsules:
        print(
            f"{capsule.title:<30} {capsule.formatted_unlock_date():<14} "
            f"{capsule.status_label()}"
        )


def handle_open_capsule(capsules: list[Capsule]) -> None:
    """Option 3: Search for a capsule by title and display message only if Ready."""
    if not capsules:
        print("\nNo capsules found.")
        return

    try:
        query = input("Enter title: ").strip()
    except (EOFError, KeyboardInterrupt):
        return

    if not query:
        print("Title cannot be empty.")
        return

    matched: Capsule | None = None
    for capsule in capsules:
        if capsule.title.strip().lower() == query.lower():
            matched = capsule
            break

    if matched is None:
        print(f"Capsule '{query}' not found.")
        return

    if matched.is_ready():
        print("\n--- Unlocked Time Capsule ---")
        print(f"Title       : {matched.title}")
        print(f"Unlock Date : {matched.formatted_unlock_date()}")
        print(f"Message     : {matched.message}")
    else:
        days = matched.days_remaining()
        unit = "day" if days == 1 else "days"
        print(f"This capsule is locked. Come back in {days} {unit}.")


def handle_next_to_unlock(capsules: list[Capsule]) -> None:
    """Option 4: Display the locked capsule with the earliest upcoming unlock date."""
    locked = [capsule for capsule in capsules if not capsule.is_ready()]
    if not locked:
        print("\nThere are no locked capsules waiting to unlock.")
        return

    next_capsule = min(locked, key=lambda c: c.unlock_date)
    days = next_capsule.days_remaining()
    unit = "day" if days == 1 else "days"
    print("\n--- Next Capsule to Unlock ---")
    print(f"Title          : {next_capsule.title}")
    print(f"Unlock Date    : {next_capsule.formatted_unlock_date()}")
    print(f"Days Remaining : {days} {unit}")


def main() -> None:
    """Run the Time Capsule interactive CLI loop."""
    capsules = load_capsules(DEFAULT_STORAGE_FILE)
    if capsules:
        print(f"Loaded {len(capsules)} capsule(s) from {DEFAULT_STORAGE_FILE}.")
    else:
        print("No existing capsules found. Starting with an empty Time Capsule collection.")

    while True:
        print_menu()
        try:
            raw_choice = input("Enter your choice (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            save_capsules(capsules, DEFAULT_STORAGE_FILE)
            print("\nCapsules saved. Goodbye!")
            break

        try:
            choice = int(raw_choice)
        except ValueError:
            print("Invalid choice. Please enter a number from 1 to 5.")
            continue

        if choice == 1:
            handle_create_capsule(capsules)
        elif choice == 2:
            handle_view_all(capsules)
        elif choice == 3:
            handle_open_capsule(capsules)
        elif choice == 4:
            handle_next_to_unlock(capsules)
        elif choice == 5:
            save_capsules(capsules, DEFAULT_STORAGE_FILE)
            print("Capsules saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
