"""Text cleaning, regex email extraction, and word analysis helpers."""

from __future__ import annotations

import re
import string

EMAIL_PATTERN: re.Pattern[str] = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)

# Standard ASCII punctuation plus common curly quotes and dashes
STRIP_CHARS: str = string.punctuation + "“”‘’—–"


def extract_emails(text: str) -> list[str]:
    """Extract all email addresses from text in order of appearance."""
    return EMAIL_PATTERN.findall(text)


def remove_emails(text: str) -> str:
    """Remove all email addresses from text before word splitting."""
    return EMAIL_PATTERN.sub(" ", text)


def clean_and_tokenize(text: str) -> list[str]:
    """Remove emails, split into words, strip surrounding punctuation, and lowercase."""
    text_without_emails = remove_emails(text)
    tokens: list[str] = []
    for raw_token in text_without_emails.split():
        cleaned = raw_token.strip(STRIP_CHARS).lower()
        if cleaned:
            tokens.append(cleaned)
    return tokens


def count_lines(text: str) -> int:
    """Return total number of lines in the text."""
    return len(text.splitlines())


def count_characters(text: str) -> int:
    """Return total character count including spaces and newlines."""
    return len(text)


def count_words(text: str) -> int:
    """Return total cleaned word count excluding email IDs."""
    return len(clean_and_tokenize(text))


def get_unique_words(words: list[str]) -> list[str]:
    """Return sorted list of unique lowercase words."""
    return sorted(set(words))


def get_word_frequencies(words: list[str]) -> dict[str, int]:
    """Build a word frequency dictionary sorted by count desc, then word asc."""
    counts: dict[str, int] = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1

    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return dict(sorted_items)


def get_top_words(
    frequencies: dict[str, int], top_n: int = 5
) -> list[tuple[str, int]]:
    """Return the top N most frequent (word, count) pairs."""
    sorted_items = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    return sorted_items[:top_n]
