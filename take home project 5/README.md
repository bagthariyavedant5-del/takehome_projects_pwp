# LogicVault: A Text-Based Challenge System

A fast-paced, menu-driven Python console escape game built exclusively with Python's standard library (`random`, `time`, `datetime`, `json`, `os`). Players race through four randomized logic rooms while avoiding 10-second wrong-answer penalties to earn a spot on the Top 5 fastest leaderboard.

---

## Project Structure

```text
take home project 5/
├── player.py         # Player class tracking name, penalties, elapsed time, and escape time
├── rooms.py          # Randomized puzzle generators and Room 1–4 challenges
├── leaderboard.py    # JSON persistence, sorting, and top-5 fastest players display
├── main.py           # Interactive CLI menu loop, timer, and game flow
├── clue.txt          # Sample generated clue file for Room 4
├── leaderboard.json  # Sample leaderboard containing 5 player records
└── README.md         # Rules, run instructions, and screenshot placeholders
```

---

## How to Run

1. **Ensure Python 3 is installed** (no third-party libraries required).
2. **Navigate to the project folder and start the game**:
   ```bash
   cd "take home project 5"
   python main.py
   ```
3. **Select from the main menu**:
   ```text
   ===== LOGICVAULT =====
   1. Start game
   2. View leaderboard
   3. Exit
   ```

---

## Game Rules

- **Timer & Escape Time**: Starts via `time.time()` as soon as you enter your name and stops when Room 4 is solved (`escape_time = elapsed_time + penalties`).
- **Penalty System**: Any wrong answer or invalid/non-numeric input adds **10 seconds** to your penalty total (`Wrong. 10-second penalty.`).
- **Quit Anytime**: Typing `quit` (case-insensitive) at any room prompt exits the run immediately without saving a score.
- **Leaderboard**: Stores `(name, escape_time, penalties, date)` in `leaderboard.json` (`DD-MM-YYYY`) and displays only the **Top 5 fastest players**.

### The Four Rooms (Randomized Every Game)
1. **Room 1 – Prime Door**: Find the next prime number strictly greater than a randomly selected starting integer (`10`–`100`).
2. **Room 2 – Fibonacci Lock**: Deduce the next term in a randomly sized (`5`–`9` terms) Fibonacci sequence.
3. **Room 3 – Triangle Gate**: Identify which shuffled tuple (`A`, `B`, or `C`) forms a valid right-angled triangle (`a² + b² = c²`).
4. **Room 4 – Secret File**: Reads dynamically generated words from `clue.txt`, counts frequencies using a dictionary, and challenges you to identify the single word appearing **exactly three times**.

---

## Screenshots

> Replace the placeholder paths below with your captured terminal screenshots before pushing to GitHub.

### 1. Main Menu & Room 1 (Prime Door)
`![Room 1 Prime Door](screenshots/room1_prime_door.png)`

### 2. Room 2 (Fibonacci Lock)
`![Room 2 Fibonacci Lock](screenshots/room2_fibonacci_lock.png)`

### 3. Room 3 (Triangle Gate)
`![Room 3 Triangle Gate](screenshots/room3_triangle_gate.png)`

### 4. Room 4 (Secret File) & Escape Summary
`![Room 4 Secret File](screenshots/room4_secret_file.png)`

### 5. Top 5 Leaderboard
`![Leaderboard](screenshots/leaderboard.png)`
