"""Interactive CLI entry point for LogicVault: A Text-Based Challenge System."""

from __future__ import annotations

import time

from leaderboard import LEADERBOARD_FILE, display_leaderboard, save_score
from player import Player
from rooms import CLUE_FILE, play_room_1, play_room_2, play_room_3, play_room_4


def print_menu() -> None:
    """Display the LogicVault main menu."""
    print("\n===== LOGICVAULT =====")
    print("1. Start game")
    print("2. View leaderboard")
    print("3. Exit")


def prompt_player_name() -> str | None:
    """Prompt until a non-empty player name is entered."""
    while True:
        try:
            name = input("Enter your name: ").strip()
        except (EOFError, KeyboardInterrupt):
            return None

        if not name:
            print("Name cannot be empty. Please try again.")
            continue
        return name


def start_game() -> None:
    """Run a 4-room LogicVault challenge session for a player."""
    name = prompt_player_name()
    if name is None:
        return

    player = Player(name)
    start_time = time.time()

    rooms_sequence = (
        lambda p: play_room_1(p),
        lambda p: play_room_2(p),
        lambda p: play_room_3(p),
        lambda p: play_room_4(p, CLUE_FILE),
    )

    for room_fn in rooms_sequence:
        if not room_fn(player):
            print("Game abandoned. Your score was not saved.")
            return

    elapsed = time.time() - start_time
    escape_time = player.compute_escape_time(elapsed)
    save_score(
        name=player.name,
        escape_time=escape_time,
        penalties=player.penalties,
        file_path=LEADERBOARD_FILE,
    )

    print("\nYou escaped!")
    print(
        f"Time: {player.time_taken:.2f} s  "
        f"Penalty: {player.penalties} s  "
        f"Escape time: {player.escape_time:.2f} s"
    )


def main() -> None:
    """Run the LogicVault interactive menu loop."""
    while True:
        print_menu()
        try:
            raw_choice = input("Enter your choice (1-3): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting LogicVault. Goodbye!")
            break

        try:
            choice = int(raw_choice)
        except ValueError:
            print("Invalid choice. Please enter 1, 2, or 3.")
            continue

        if choice == 1:
            start_game()
        elif choice == 2:
            display_leaderboard(LEADERBOARD_FILE, top_n=5)
        elif choice == 3:
            print("Thank you for playing LogicVault. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
