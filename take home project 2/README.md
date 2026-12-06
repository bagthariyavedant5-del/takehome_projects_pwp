# Text File Analyzer

A menu-driven Python console application built exclusively with Python's standard library (`re`, `datetime`, `os`, `shutil`, `string`, `pathlib`) for inspecting, cleaning, analyzing, backing up, and reporting on plain-text files.

---

## Problem

Analyzing raw text files manually—counting lines, words, and characters, normalizing mixed-case vocabulary, extracting embedded email addresses without polluting word counts, and safely generating backups and summary reports—is error-prone and repetitive. Furthermore, naive word splitters treat punctuation-wrapped tokens (such as `"Python"` vs `python`) and email addresses as distinct words, and unsafe file tools risk accidentally overwriting the original input file.

The objective is to build a safe, modular, standard-library-only CLI tool (`Text File Analyzer`) that cleanly handles normal text files as well as edge cases such as missing files, empty/whitespace-only files, and invalid menu inputs.

---

## Method

### Modular Architecture

```text
take home project 2/
├── text_utils.py   # Regex email extraction, text cleaning, tokenization, sorting, frequencies
├── analyzer.py     # TextFileAnalyzer class: file I/O, safety checks, backups, timestamped reports
├── main.py         # Interactive CLI loop, menu rendering, input & exception handling
├── sample.txt      # 4-paragraph test document containing 3 email addresses
├── empty.txt       # 0-byte file for empty-file edge-case testing
├── backup.txt      # Generated backup copy of sample.txt
├── report.txt      # Generated timestamped analysis report
└── README.md       # Project report documentation
```

### Regex, Cleaning, and Counting Rules

1. **Email Extraction & Pre-Removal (`re`)**:
   - Uses compiled pattern `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}` in `text_utils.extract_emails()`.
   - Removes all email IDs from the text (`EMAIL_PATTERN.sub(" ", text)`) *before* word splitting so email tokens do not skew word counts or vocabulary lists.
2. **Case-Insensitive Normalization & Punctuation Stripping**:
   - Splits text on whitespace, strips surrounding punctuation (`string.punctuation + "“”‘’—–"`), and converts tokens to lowercase (`"Python"` and `python` are counted together).
3. **Statistics**:
   - **Lines**: `len(text.splitlines())`
   - **Words**: total cleaned tokens after email removal
   - **Characters**: `len(text)` including spaces and newline characters
4. **Safety & Exception Handling**:
   - **Non-overwrite guard**: `TextFileAnalyzer.is_same_as_original()` uses `os.path.samefile()` / resolved `Path` comparison to reject any backup or report filename that points to the original input file and re-prompts the user.
   - **File validation**: Catches `FileNotFoundError` for missing files and raises/handles `EmptyFileError` for 0-byte or whitespace-only files.
   - **Menu validation**: Catches `ValueError` and out-of-range integers, printing `Invalid choice. Please enter a number from 0 to 8.`

### Running the Application

```bash
python main.py
```

---

## Results

Automated terminal tests were executed against `sample.txt`, `empty.txt`, and a non-existent file `missing.txt`:

1. **Sample File Analysis (`sample.txt`, options `1`–`8`)**:
   - **File Statistics**:
     ```text
     Lines      : 7
     Words      : 149
     Characters : 1127
     ```
   - **Unique Words**: `120` alphabetically sorted lowercase words.
   - **Top 5 Most Frequent Words**:
     1. `and` (`10` occurrences)
     2. `python` (`6` occurrences)
     3. `to` (`4` occurrences)
     4. `for` (`3` occurrences)
     5. `clean` (`2` occurrences)
   - **Case-Insensitive Word Search (`Python`)**: `'python' occurs 6 times.`
   - **Extracted Email IDs (3)**:
     - `alex.mercer@devstudio.org`
     - `qa.team@northstar-labs.com`
     - `support@cloudbridge.io`
   - **Safety Rule Verification**: Entering `sample.txt` during Backup (`2`) or Save Report (`8`) was rejected with a safety error and re-prompted cleanly.
   - **Generated Artifacts**:
     - `backup.txt` (`1,127` bytes — exact copy of `sample.txt`)
     - `report.txt` (complete timestamped summary generated with `datetime.now()`)

2. **Edge-Case Verification**:
   - **`empty.txt` (0 bytes)**: Detected cleanly (`Error: File 'empty.txt' is empty or contains only whitespace. Please provide a non-empty file.`).
   - **`missing.txt`**: Caught `FileNotFoundError` (`Error: File 'missing.txt' was not found. Please try again.`).
   - **Invalid Menu Choices (`9`, `abc`)**: Handled gracefully (`Invalid choice. Please enter a number from 0 to 8.`).

---

## Conclusion

The **Text File Analyzer** satisfies all functional, modular, and safety requirements using only Python's standard library. Removing email IDs prior to tokenization and stripping surrounding punctuation ensures accurate word frequencies and search counts, while strict path-comparison checks guarantee the original input file is never overwritten.

---

## Screenshots

> Replace the placeholder paths below with your captured terminal screenshots before pushing to GitHub.

### 1. Menu, File Statistics & Unique Words
`![Menu and Statistics](screenshots/menu_and_stats.png)`

### 2. Word Frequency, Search & Email Extraction
`![Frequency and Emails](screenshots/frequency_and_emails.png)`

### 3. Safety Guard, Backup, Report & Edge Cases
`![Safety and Edge Cases](screenshots/safety_and_edge_cases.png)`
