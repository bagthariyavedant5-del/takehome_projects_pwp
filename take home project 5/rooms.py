"""Randomized room puzzle generators and interactive room challenges for LogicVault."""

from __future__ import annotations

import os
import random

from player import Player

BASE_PYTHAGOREAN_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (3, 4, 5),
    (5, 12, 13),
    (8, 15, 17),
    (7, 24, 25),
)

WORD_POOL: tuple[str, ...] = (
    "vault",
    "cipher",
    "beacon",
    "oracle",
    "matrix",
    "signal",
    "prism",
    "ember",
    "nexus",
    "vector",
    "quartz",
    "echo",
)

CLUE_FILE = "clue.txt"


def is_prime(num: int) -> bool:
    """Return True if num is a prime integer greater than 1."""
    if num < 2:
        return False
    if num == 2:
        return True
    if num % 2 == 0:
        return False
    divisor = 3
    while divisor * divisor <= num:
        if num % divisor == 0:
            return False
        divisor += 2
    return True


def next_prime_after(start: int) -> int:
    """Return the smallest prime strictly greater than start."""
    candidate = start + 1
    while not is_prime(candidate):
        candidate += 1
    return candidate


def generate_fibonacci(length: int) -> list[int]:
    """Generate a Fibonacci sequence of the given length (starting 1, 1, ...)."""
    if length <= 0:
        return []
    if length == 1:
        return [1]
    sequence = [1, 1]
    while len(sequence) < length:
        sequence.append(sequence[-1] + sequence[-2])
    return sequence


def is_right_triangle(sides: tuple[int, int, int]) -> bool:
    """Return True if the 3 side lengths form a valid right-angled triangle."""
    a, b, c = sorted(sides)
    return a > 0 and (a + b > c) and (a * a + b * b == c * c)


def generate_triangle_options() -> tuple[dict[str, tuple[int, int, int]], str]:
    """Return shuffled A/B/C triangle options with exactly one right-angled triangle."""
    base = random.choice(BASE_PYTHAGOREAN_TRIPLES)
    scale = random.randint(1, 3)
    right_triangle = (base[0] * scale, base[1] * scale, base[2] * scale)

    non_right_options: list[tuple[int, int, int]] = []
    seen: set[tuple[int, int, int]] = {tuple(sorted(right_triangle))}

    while len(non_right_options) < 2:
        a = random.randint(3, 18)
        b = random.randint(a + 1, 24)
        c = random.randint(b + 1, a + b - 1)
        candidate = (a, b, c)
        key = tuple(sorted(candidate))
        if not is_right_triangle(candidate) and key not in seen:
            seen.add(key)
            non_right_options.append(candidate)

    all_triangles = [right_triangle, non_right_options[0], non_right_options[1]]
    random.shuffle(all_triangles)

    labels = ("A", "B", "C")
    options = {label: tri for label, tri in zip(labels, all_triangles)}
    correct_label = next(
        label for label, tri in options.items() if is_right_triangle(tri)
    )
    return options, correct_label


def generate_clue_words() -> tuple[list[str], str]:
    """Generate randomized words where exactly one word appears 3 times."""
    chosen = random.sample(WORD_POOL, k=random.randint(4, 6))
    target_word = chosen[0]
    other_words = chosen[1:]

    words: list[str] = [target_word] * 3
    allowed_other_counts = (1, 2, 4)
    for word in other_words:
        words.extend([word] * random.choice(allowed_other_counts))

    random.shuffle(words)
    return words, target_word


def write_clue_file(words: list[str], file_path: str = CLUE_FILE) -> None:
    """Write shuffled clue words to file_path."""
    parent_dir = os.path.dirname(file_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as fh:
        fh.write(" ".join(words))


def read_clue_file(file_path: str = CLUE_FILE) -> str:
    """Read clue text from file_path, raising FileNotFoundError with clear context if missing."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Clue file '{file_path}' was not found.")
    with open(file_path, "r", encoding="utf-8") as fh:
        return fh.read().strip()


def count_word_frequencies(text: str) -> dict[str, int]:
    """Count word occurrences from space-separated text using a dictionary."""
    counts: dict[str, int] = {}
    for word in text.split():
        lowered = word.strip().lower()
        if lowered:
            counts[lowered] = counts.get(lowered, 0) + 1
    return counts


def play_room_1(player: Player) -> bool:
    """Room 1 - Prime Door. Returns True if solved, False if player quits."""
    start_num = random.randint(10, 100)
    expected = next_prime_after(start_num)
    print(f"\nROOM 1: Enter the next prime number after {start_num}.")

    while True:
        try:
            raw = input("Your answer (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            return False

        if raw.lower() == "quit":
            return False

        try:
            guess = int(raw)
        except ValueError:
            player.add_penalty(10)
            print("Wrong. 10-second penalty.")
            continue

        if guess == expected:
            print("Door opened!")
            return True

        player.add_penalty(10)
        print("Wrong. 10-second penalty.")


def play_room_2(player: Player) -> bool:
    """Room 2 - Fibonacci Lock. Returns True if solved, False if player quits."""
    seq_len = random.randint(5, 9)
    sequence = generate_fibonacci(seq_len)
    expected = sequence[-1] + sequence[-2]
    display_seq = ", ".join(str(num) for num in sequence)
    print(f"\nROOM 2: {display_seq}, ?")

    while True:
        try:
            raw = input("Enter the next number (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            return False

        if raw.lower() == "quit":
            return False

        try:
            guess = int(raw)
        except ValueError:
            player.add_penalty(10)
            print("Wrong. 10-second penalty.")
            continue

        if guess == expected:
            print("Door opened!")
            return True

        player.add_penalty(10)
        print("Wrong. 10-second penalty.")


def play_room_3(player: Player) -> bool:
    """Room 3 - Triangle Gate. Returns True if solved, False if player quits."""
    options, correct_label = generate_triangle_options()
    print("\nROOM 3: Which tuple forms a right-angled triangle?")
    for label, sides in options.items():
        print(f"{label}: {sides}")

    while True:
        try:
            raw = input("Enter A, B, or C (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            return False

        if raw.lower() == "quit":
            return False

        choice = raw.upper()
        if choice == correct_label:
            print("Door opened!")
            return True

        player.add_penalty(10)
        print("Wrong. 10-second penalty.")


def play_room_4(player: Player, clue_path: str = CLUE_FILE) -> bool:
    """Room 4 - Secret File. Returns True if solved, False if player quits."""
    words, _ = generate_clue_words()
    write_clue_file(words, clue_path)

    try:
        text = read_clue_file(clue_path)
    except FileNotFoundError as err:
        print(f"Error: {err}")
        return False

    frequencies = count_word_frequencies(text)
    expected_word = next(
        (word for word, count in frequencies.items() if count == 3),
        "",
    )

    print(f"\nROOM 4: The file contains: {text}")
    print("Which word appears exactly three times?")

    while True:
        try:
            raw = input("Your answer (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            return False

        if raw.lower() == "quit":
            return False

        if raw.lower() == expected_word and expected_word != "":
            print("Door opened!")
            return True

        player.add_penalty(10)
        print("Wrong. 10-second penalty.")
