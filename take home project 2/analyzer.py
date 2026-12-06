"""File loading, backup management, analysis coordination, and report generation."""

from __future__ import annotations

from datetime import datetime
import os
from pathlib import Path
import shutil
from typing import Any

import text_utils


class EmptyFileError(ValueError):
    """Raised when an input text file is empty or contains only whitespace."""


class TextFileAnalyzer:
    """Analyzes a text file safely without ever modifying the original file."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path: Path = Path(file_path)
        self.content: str = self._load_file()
        self.words: list[str] = text_utils.clean_and_tokenize(self.content)
        self.emails: list[str] = text_utils.extract_emails(self.content)

    def _load_file(self) -> str:
        """Read input file and validate it exists and is non-empty."""
        if not self.file_path.is_file():
            raise FileNotFoundError(
                f"File '{self.file_path}' does not exist."
            )

        with self.file_path.open("r", encoding="utf-8") as fh:
            content = fh.read()

        if len(content) == 0 or content.strip() == "":
            raise EmptyFileError(
                f"File '{self.file_path}' is empty or contains only whitespace."
            )
        return content

    def is_same_as_original(self, target_path: str | Path) -> bool:
        """Return True if target_path resolves to the original input file."""
        target = Path(target_path)
        try:
            if target.exists() and self.file_path.exists():
                return os.path.samefile(target, self.file_path)
        except OSError:
            pass
        return target.resolve() == self.file_path.resolve()

    def get_statistics(self) -> dict[str, int]:
        """Return line, word, and character counts."""
        return {
            "lines": text_utils.count_lines(self.content),
            "words": len(self.words),
            "characters": text_utils.count_characters(self.content),
        }

    def get_unique_words(self) -> list[str]:
        """Return sorted unique words."""
        return text_utils.get_unique_words(self.words)

    def get_word_frequencies(self) -> dict[str, int]:
        """Return full word frequency dictionary."""
        return text_utils.get_word_frequencies(self.words)

    def get_top_words(self, top_n: int = 5) -> list[tuple[str, int]]:
        """Return top N most frequent words."""
        frequencies = self.get_word_frequencies()
        return text_utils.get_top_words(frequencies, top_n=top_n)

    def search_word(self, query: str) -> tuple[str, int]:
        """Search case-insensitively for a word and return (word_lower, count)."""
        cleaned = query.strip(text_utils.STRIP_CHARS + " \t\r\n").lower()
        frequencies = self.get_word_frequencies()
        return cleaned, frequencies.get(cleaned, 0)

    def get_emails(self) -> list[str]:
        """Return extracted email IDs."""
        return list(self.emails)

    def backup_file(self, backup_path: str | Path) -> Path:
        """Copy original file contents to backup_path without overwriting original."""
        target = Path(backup_path)
        if self.is_same_as_original(target):
            raise ValueError(
                "Safety error: Backup filename cannot be the same as the original file."
            )
        if target.parent != Path("."):
            target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.file_path, target)
        return target

    def save_report(self, report_path: str | Path) -> Path:
        """Save full analysis report with timestamp without overwriting original."""
        target = Path(report_path)
        if self.is_same_as_original(target):
            raise ValueError(
                "Safety error: Report filename cannot be the same as the original file."
            )

        stats = self.get_statistics()
        unique_words = self.get_unique_words()
        frequencies = self.get_word_frequencies()
        top_words = self.get_top_words(top_n=5)
        emails = self.get_emails()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lines: list[str] = [
            "============================================================",
            "                  TEXT FILE ANALYZER REPORT                 ",
            "============================================================",
            f"Source File : {self.file_path}",
            f"Generated   : {timestamp}",
            "",
            "1. FILE STATISTICS",
            f"Lines      : {stats['lines']}",
            f"Words      : {stats['words']}",
            f"Characters : {stats['characters']}",
            "",
            f"2. UNIQUE WORDS ({len(unique_words)})",
            ", ".join(unique_words),
            "",
            "3. TOP 5 MOST FREQUENT WORDS",
        ]

        for rank, (word, count) in enumerate(top_words, start=1):
            lines.append(f"  {rank}. {word:<20} {count}")

        lines.extend(["", "4. FULL WORD FREQUENCY"])
        for word, count in frequencies.items():
            lines.append(f"  {word:<20} : {count}")

        lines.extend(["", f"5. EXTRACTED EMAIL IDs ({len(emails)})"])
        if emails:
            for email in emails:
                lines.append(f"  - {email}")
        else:
            lines.append("  No email IDs found.")

        if target.parent != Path("."):
            target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return target

    def build_summary(self) -> dict[str, Any]:
        """Return structured dictionary of all analysis results."""
        return {
            "statistics": self.get_statistics(),
            "unique_words": self.get_unique_words(),
            "frequencies": self.get_word_frequencies(),
            "top_words": self.get_top_words(top_n=5),
            "emails": self.get_emails(),
        }
