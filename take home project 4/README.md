# Time Capsule – Letters to Your Future Self

A menu-driven Python console application built solely with Python's standard library (`datetime`, `json`, `os`, `re`) that lets you seal letters to your future self with an unlock date and enforces lock persistence inside the CLI until the unlock date arrives.

---

## Project Structure

```text
take home project 4/
├── capsule.py     # Capsule class (is_ready, days_remaining, to_dict, from_dict)
├── storage.py     # JSON persistence with graceful missing/empty/corrupted handling
├── main.py        # Interactive CLI menu loop and strict input validation
├── capsules.json  # Sample capsule store (1 Ready capsule + 3 Locked future capsules)
└── README.md      # Project documentation, limitation note, and screenshot placeholders
```

---

## How to Run

1. **Ensure Python 3 is installed** (no external packages required).
2. **Navigate to the project folder and run `main.py`**:
   ```bash
   cd "take home project 4"
   python main.py
   ```
3. **Use the interactive menu (`1`–`5`)**:
   ```text
   ===== TIME CAPSULE =====
   1. Create a capsule
   2. View all capsules
   3. Open a capsule
   4. Next capsule to unlock
   5. Exit
   ```

### Features & Validation Rules
- **Create a capsule (`1`)**: Rejects empty or duplicate titles (case-insensitive), rejects empty messages, enforces strict `DD-MM-YYYY` date format, and rejects past dates (today's date is allowed so a `Ready` capsule can be tested immediately). Immediately persists to `capsules.json` and prints `Capsule sealed.`
- **View all capsules (`2`)**: Displays `Title`, `Unlock Date`, and `Status` (`Locked` or `Ready`) without ever exposing locked messages.
- **Open a capsule (`3`)**: Searches case-insensitively by title; prints the message if `Ready`, or `This capsule is locked. Come back in <days> day(s).` if `Locked`.
- **Next capsule to unlock (`4`)**: Finds the locked capsule with the earliest upcoming unlock date and shows its title, unlock date, and days remaining.
- **Exit (`5`)**: Saves all capsules to `capsules.json` and exits cleanly.

---

## Limitation

> **Important Limitation**: The time-lock mechanism is enforced **only inside the Python CLI application** by comparing `datetime.date.today()` against each capsule's `unlock_date`. Because `capsules.json` stores capsule data in plain-text JSON without encryption, anyone opening `capsules.json` directly in a text editor can read locked messages before their unlock date.

---

## Screenshots

> Replace the placeholder paths below with your captured terminal screenshots before pushing to GitHub.

### 1. Main Menu, Create Capsule & Input Validation
`![Create Capsule and Validation](screenshots/create_and_validation.png)`

### 2. View All Capsules & Open Ready / Locked Capsules
`![View and Open Capsules](screenshots/view_and_open.png)`

### 3. Next Capsule to Unlock & Restart Persistence
`![Next Unlock and Persistence](screenshots/next_unlock_persistence.png)`
