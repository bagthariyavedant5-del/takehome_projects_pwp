"""Interactive CLI entry point for Text File Analyzer."""

from __future__ import annotations

from analyzer import EmptyFileError, TextFileAnalyzer
import text_utils

MENU_ITEMS: tuple[tuple[int, str], ...] = (
    (1, "Display file"),
    (2, "Backup file"),
    (3, "File statistics"),
    (4, "Unique words"),
    (5, "Word frequency"),
    (6, "Search a word"),
    (7, "Extract email IDs"),
    (8, "Save report"),
    (0, "Exit"),
)


def print_menu() -> None:
    """Display the Text File Analyzer menu."""
    print("\n===== TEXT FILE ANALYZER =====")
    for number, label in MENU_ITEMS:
        print(f"{number}. {label}")


def prompt_input_file() -> TextFileAnalyzer | None:
    """Prompt for a valid, non-empty input file and return TextFileAnalyzer."""
    while True:
        try:
            filename = input("Enter file name: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Text File Analyzer.")
            return None

        if not filename:
            print("File name cannot be empty. Please try again.")
            continue

        try:
            return TextFileAnalyzer(filename)
        except FileNotFoundError:
            print(f"Error: File '{filename}' was not found. Please try again.")
        except EmptyFileError as err:
            print(f"Error: {err} Please provide a non-empty file.")
        except OSError as err:
            print(f"Error reading file '{filename}': {err}")


def prompt_safe_output_filename(analyzer: TextFileAnalyzer, prompt_text: str) -> str | None:
    """Prompt for a target file name while preventing overwrite of original file."""
    while True:
        try:
            target = input(prompt_text).strip()
        except (EOFError, KeyboardInterrupt):
            return None

        if not target:
            print("File name cannot be empty. Please try again.")
            continue

        if analyzer.is_same_as_original(target):
            print(
                "Safety error: Cannot overwrite the original input file. "
                "Please enter a different file name."
            )
            continue

        return target


def handle_display_file(analyzer: TextFileAnalyzer) -> None:
    """Option 1: Print the full contents of the loaded text file."""
    print("\n--- File Contents ---")
    print(analyzer.content, end="" if analyzer.content.endswith("\n") else "\n")


def handle_backup_file(analyzer: TextFileAnalyzer) -> None:
    """Option 2: Copy original file contents to a safe backup filename."""
    backup_name = prompt_safe_output_filename(analyzer, "Enter backup file name: ")
    if backup_name is None:
        return
    try:
        saved_path = analyzer.backup_file(backup_name)
        print(f"Backup created successfully: {saved_path}")
    except (ValueError, OSError) as err:
        print(f"Backup failed: {err}")


def handle_file_statistics(analyzer: TextFileAnalyzer) -> None:
    """Option 3: Display line, word, and character counts."""
    stats = analyzer.get_statistics()
    print("\n--- File Statistics ---")
    print(f"Lines      : {stats['lines']}")
    print(f"Words      : {stats['words']}")
    print(f"Characters : {stats['characters']}")


def handle_unique_words(analyzer: TextFileAnalyzer) -> None:
    """Option 4: Display unique words in alphabetical order, comma-separated."""
    unique_words = analyzer.get_unique_words()
    print(f"\n--- Unique Words ({len(unique_words)}) ---")
    print(", ".join(unique_words))


def handle_word_frequency(analyzer: TextFileAnalyzer) -> None:
    """Option 5: Display full word frequency table and highlight top 5 words."""
    frequencies = analyzer.get_word_frequencies()
    top_words = analyzer.get_top_words(top_n=5)

    print("\n--- Word Frequency ---")
    print(f"{'Word':<22} {'Count':>6}")
    print("-" * 30)
    for word, count in frequencies.items():
        print(f"{word:<22} {count:>6}")

    print("\n*** Top 5 Most Frequent Words ***")
    for rank, (word, count) in enumerate(top_words, start=1):
        print(f"{rank}. {word:<20} ({count} occurrences)")


def handle_search_word(analyzer: TextFileAnalyzer) -> None:
    """Option 6: Search for a word case-insensitively and report occurrences."""
    try:
        query = input("Enter word: ").strip()
    except (EOFError, KeyboardInterrupt):
        return

    cleaned = query.strip(text_utils.STRIP_CHARS + " \t\r\n").lower()
    if not cleaned:
        print("Please enter a valid word.")
        return

    word_lower, count = analyzer.search_word(cleaned)
    print(f"'{word_lower}' occurs {count} times.")


def handle_extract_emails(analyzer: TextFileAnalyzer) -> None:
    """Option 7: Extract and display all email IDs found using regex."""
    emails = analyzer.get_emails()
    print("\n--- Extracted Email IDs ---")
    if not emails:
        print("No email IDs found in the file.")
        return
    for idx, email in enumerate(emails, start=1):
        print(f"{idx}. {email}")


def handle_save_report(analyzer: TextFileAnalyzer) -> None:
    """Option 8: Save full analysis report with timestamp to a safe filename."""
    report_name = prompt_safe_output_filename(analyzer, "Enter report file name: ")
    if report_name is None:
        return
    try:
        saved_path = analyzer.save_report(report_name)
        print(f"Report saved successfully to {saved_path}")
    except (ValueError, OSError) as err:
        print(f"Failed to save report: {err}")


def main() -> None:
    """Run the Text File Analyzer CLI loop."""
    analyzer = prompt_input_file()
    if analyzer is None:
        return

    handlers = {
        1: handle_display_file,
        2: handle_backup_file,
        3: handle_file_statistics,
        4: handle_unique_words,
        5: handle_word_frequency,
        6: handle_search_word,
        7: handle_extract_emails,
        8: handle_save_report,
    }

    while True:
        print_menu()
        try:
            raw_choice = input("Enter your choice (0-8): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nThank you for using Text File Analyzer. Goodbye!")
            break

        try:
            choice = int(raw_choice)
        except ValueError:
            print("Invalid choice. Please enter a number from 0 to 8.")
            continue

        if choice == 0:
            print("Thank you for using Text File Analyzer. Goodbye!")
            break

        handler = handlers.get(choice)
        if handler is None:
            print("Invalid choice. Please enter a number from 0 to 8.")
            continue

        handler(analyzer)


if __name__ == "__main__":
    main()
